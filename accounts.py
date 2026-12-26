"""Email accounts, backend profiles and revocable sessions."""
import hashlib
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager
from urllib.parse import urlsplit

from fastapi import HTTPException, Request, Response
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel, Field

DATA = os.getenv("SOLLAM_DATA_DIR") or os.path.join(os.path.dirname(__file__), "data")
TTL = 86400


@contextmanager
def database():
    db = sqlite3.connect(os.path.join(DATA, "accounts.sqlite"))
    db.row_factory = sqlite3.Row
    try:
        with db:
            yield db
    finally:
        db.close()


class Login(BaseModel):
    method: str = "email"
    identifier: str = Field(default="", max_length=254)
    credential: str = Field(default="", max_length=256)


class CommunicationCard(BaseModel):
    title: str = Field(max_length=60)
    message: str = Field(max_length=500)
    details: str = Field(default="", max_length=300)
    request: str = Field(default="", max_length=300)
    show_age: bool = False


class Passport(BaseModel):
    message: str = Field(max_length=500)


PERSONAS = ("warm_father", "gentle_mother", "young_adult", "elder")


class Profile(BaseModel):
    age: int | None = Field(default=None, ge=1, le=120)
    name: str = Field(max_length=100)
    language: str
    persona: str


class Registration(Login):
    card: str = Field(default="", max_length=500)
    age: int | None = Field(default=None, ge=1, le=120)
    persona: str = "warm_father"
    name: str = Field(default="", max_length=100)
    language: str


class PasswordChange(BaseModel):
    current: str = Field(max_length=256)
    replacement: str = Field(max_length=256)


def account_name(payload):
    email = payload.identifier.strip().lower()
    if payload.method != "email" or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise HTTPException(400, "Enter a valid email address.")
    return "email:" + email


def password_hash(password):
    if len(password.strip()) < 15:
        raise HTTPException(400, "Use a passphrase of at least 15 characters.")
    salt = secrets.token_bytes(16)
    return b"v2:" + salt + hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)


def matches(password, stored, uid):
    if len(stored) == 64:  # Previous email accounts used scrypt.
        return secrets.compare_digest(stored, hashlib.scrypt(
            password.encode(), salt=uid.encode(), n=2**14, r=8, p=1))
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), stored[3:19], 600000)
    return secrets.compare_digest(digest, stored[19:])


def limit(key, maximum, seconds=300):
    bucket = hashlib.sha256(key.encode()).hexdigest()
    now = int(time.time())
    with database() as db:
        db.execute("DELETE FROM attempts WHERE expires<=?", (now,))
        db.execute("""INSERT INTO attempts VALUES(?,1,?)
            ON CONFLICT(bucket) DO UPDATE SET hits=hits+1""",(bucket,now+seconds))
        hits = db.execute("SELECT hits FROM attempts WHERE bucket=?", (bucket,)).fetchone()[0]
    if hits > maximum:
        raise HTTPException(429, "Too many attempts. Please try again in a few minutes.")


def issue_session(db, request, response, uid):
    token = secrets.token_hex(32)
    db.execute("DELETE FROM sessions WHERE expires<=? OR token=?",
               (time.time(), request.state.token))
    db.execute("INSERT INTO sessions VALUES(?,?,?)",
               (hashlib.sha256(token.encode()).hexdigest(), uid, int(time.time())+TTL))
    response.set_cookie("session", token, httponly=True, samesite="lax",
                        secure=request.url.scheme == "https" or bool(os.getenv("RENDER")), max_age=TTL)


def init_database():
    os.makedirs(DATA, exist_ok=True)
    with database() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS attempts (bucket TEXT PRIMARY KEY, hits INTEGER, expires INTEGER);
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY, account TEXT UNIQUE, password BLOB,
                name TEXT DEFAULT '', language TEXT DEFAULT 'ta-IN',
                persona TEXT DEFAULT 'warm_father');
            CREATE TABLE IF NOT EXISTS communication_cards (
                owner TEXT, card_id TEXT, title TEXT, message TEXT, details TEXT,
                request TEXT, show_age INTEGER, PRIMARY KEY(owner, card_id));
            CREATE TABLE IF NOT EXISTS passports (owner TEXT PRIMARY KEY, message TEXT);
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY, user_id TEXT, expires INTEGER);
        """)
        if "age" not in {row["name"] for row in db.execute("PRAGMA table_info(users)")}:
            db.execute("ALTER TABLE users ADD COLUMN age INTEGER")


def install_accounts(app, languages):
    init_database()

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        # Never echo submitted credentials in validation errors.
        return JSONResponse({"detail":"Please check the submitted fields."}, 422)

    @app.middleware("http")
    async def gate(request: Request, call_next):
        path = request.url.path
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            origin = request.headers.get("origin")
            if (request.headers.get("sec-fetch-site") == "cross-site" or
                    (origin and urlsplit(origin).netloc != request.headers.get("host"))):
                return JSONResponse({"detail":"Request blocked."}, 403)
        token = request.cookies.get("session", "")
        request.state.token = hashlib.sha256(token.encode()).hexdigest() if re.fullmatch("[a-f0-9]{64}", token) else ""
        user = None
        if request.state.token:
            with database() as db:
                user = db.execute("""SELECT id,name,age,language,persona,message AS passport FROM users
                    LEFT JOIN passports ON owner=id
                    JOIN sessions ON id=user_id WHERE token=? AND expires>? AND account LIKE 'email:%'""",
                    (request.state.token, time.time())).fetchone()
        request.state.user = dict(user) if user else None
        if not user and path not in ("/", "/login", "/register", "/logout"):
            return JSONResponse({"detail": "Please sign in."}, 401)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(self), geolocation=()"
        return response

    @app.post("/register")
    def register(payload: Registration, request: Request, response: Response):
        account = account_name(payload)
        limit("register:" + request.client.host, 10)
        if payload.language not in languages:
            raise HTTPException(400, "Choose a supported language.")
        if payload.persona not in PERSONAS:
            raise HTTPException(400, "Choose a voice persona.")
        digest = password_hash(payload.credential)
        uid = secrets.token_hex(16)
        with database() as db:
            created = db.execute("""INSERT OR IGNORE INTO users(id,account,password,name,language,age,persona)
                VALUES(?,?,?,?,?,?,?)""", (uid,account,digest,payload.name.strip(),payload.language,
                                           payload.age,payload.persona))
            if not created.rowcount:
                raise HTTPException(409, "Could not create account. Try signing in.")
            if payload.card.strip():
                db.execute("INSERT INTO passports(owner,message) VALUES(?,?)", (uid,payload.card.strip()))
            issue_session(db, request, response, uid)
        return {"ok": True, "id": uid}

    @app.post("/login")
    def login(payload: Login, request: Request, response: Response):
        account = account_name(payload)
        limit("login:" + request.client.host, 40)
        limit("login:" + account, 10)
        with database() as db:
            row = db.execute("SELECT id,password FROM users WHERE account=?", (account,)).fetchone()
            uid, stored = tuple(row) if row else ("", bytes(51))
            if not matches(payload.credential, stored, uid) or not row:
                raise HTTPException(401, "Check your email and password.")
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT 1 FROM users WHERE id=? AND password=?", (uid,stored)).fetchone():
                raise HTTPException(401, "Please sign in again.")
            db.execute("DELETE FROM attempts WHERE bucket=?",
                       (hashlib.sha256(("login:" + account).encode()).hexdigest(),))
            issue_session(db, request, response, uid)
        return {"ok": True}

    @app.post("/password")
    def change_password(payload: PasswordChange, request: Request, response: Response):
        uid = request.state.user["id"]
        limit("password:" + uid, 6)
        with database() as db:
            old = db.execute("SELECT password FROM users WHERE id=?", (uid,)).fetchone()[0]
            if not matches(payload.current, old, uid):
                raise HTTPException(400, "Check your current password.")
            if payload.current == payload.replacement:
                raise HTTPException(400, "Choose a different password.")
            updated = db.execute("UPDATE users SET password=? WHERE id=? AND password=?",
                                 (password_hash(payload.replacement),uid,old))
            if not updated.rowcount:
                raise HTTPException(409, "Please sign in again.")
            db.execute("DELETE FROM sessions WHERE user_id=?", (uid,))
            issue_session(db, request, response, uid)
        return {"ok": True}

    @app.post("/logout-all")
    def logout_all(request: Request, response: Response):
        with database() as db:
            db.execute("DELETE FROM sessions WHERE user_id=?", (request.state.user["id"],))
        response.delete_cookie("session")
        return {"ok": True}

    @app.post("/logout")
    def logout(request: Request, response: Response):
        with database() as db:
            db.execute("DELETE FROM sessions WHERE token=?", (request.state.token,))
        response.delete_cookie("session")
        return {"ok": True}

    @app.put("/profile")
    def update(profile: Profile, request: Request):
        if profile.language not in languages or profile.persona not in PERSONAS:
            raise HTTPException(400, "Invalid language or persona.")
        with database() as db:
            db.execute("UPDATE users SET name=?,language=?,persona=?,age=? WHERE id=?",
                       (profile.name.strip(), profile.language, profile.persona, profile.age, request.state.user["id"]))
        return {"ok": True}

    @app.put("/passport")
    def save_passport(payload: Passport, request: Request):
        with database() as db:
            db.execute("INSERT OR REPLACE INTO passports VALUES(?,?)",
                       (request.state.user["id"], payload.message.strip()))
        return {"ok": True}

    @app.get("/cards")
    def read_cards(request: Request):
        with database() as db:
            rows = db.execute("""SELECT card_id,title,message,details,request,show_age
                FROM communication_cards WHERE owner=? ORDER BY rowid""",
                (request.state.user["id"],)).fetchall()
        return [dict(row) for row in rows]

    @app.put("/cards/{card_id}")
    def save_card(card_id: str, payload: CommunicationCard, request: Request):
        if card_id == "new":
            card_id = secrets.token_hex(16)
        if card_id not in ("personal", "hospital") and not re.fullmatch("[0-9a-f]{32}", card_id):
            raise HTTPException(400, "Invalid card.")
        if not payload.title.strip() or not payload.message.strip():
            raise HTTPException(400, "Enter a title and message.")
        owner = request.state.user["id"]
        with database() as db:
            db.execute("""INSERT OR REPLACE INTO communication_cards
                (owner,card_id,title,message,details,request,show_age) VALUES(?,?,?,?,?,?,?)""",
                (owner, card_id, payload.title.strip(), payload.message.strip(),
                 payload.details.strip(), payload.request.strip(), int(payload.show_age)))
            if card_id == "personal":
                db.execute("INSERT OR REPLACE INTO passports VALUES(?,?)",
                           (owner, payload.message.strip()))
        return {"card_id": card_id}

    @app.delete("/cards/{card_id}")
    def delete_card(card_id: str, request: Request):
        with database() as db:
            db.execute("DELETE FROM communication_cards WHERE owner=? AND card_id=?",
                       (request.state.user["id"], card_id))
        return {"ok": True}
