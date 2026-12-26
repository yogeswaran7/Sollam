"""Demo identities, backend profiles and revocable sessions."""
import hashlib
import os
import re
import secrets
import sqlite3
import time
from contextlib import contextmanager

from fastapi import HTTPException, Request, Response
from fastapi.responses import JSONResponse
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
    method: str
    identifier: str = Field(default="", max_length=254)
    credential: str = Field(default="", max_length=256)


class Passport(BaseModel):
    message: str = Field(max_length=500)


class Profile(BaseModel):
    name: str = Field(max_length=100)
    language: str
    persona: str


def identity(login):
    value = login.identifier.strip().lower()
    if login.method == "aadhaar":
        return "guest:" + secrets.token_hex(16), ""
    if login.method == "phone":
        match = re.fullmatch(r"(?:\+91)?([0-9]{10})", value)
        if not match or login.credential != "000":
            raise HTTPException(400, "Check your phone number and demo code.")
        return "phone:" + hashlib.sha256(match[1].encode()).hexdigest(), ""
    if login.method == "email" and re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
        if len(login.credential) < 8:
            raise HTTPException(400, "Use at least 8 characters for your password.")
        return "email:" + value, login.credential
    raise HTTPException(400, "Check your login details.")


def init_database():
    os.makedirs(DATA, exist_ok=True)
    with database() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY, account TEXT UNIQUE, password BLOB,
                name TEXT DEFAULT '', language TEXT DEFAULT 'ta-IN',
                persona TEXT DEFAULT 'warm_father');
            CREATE TABLE IF NOT EXISTS passports (owner TEXT PRIMARY KEY, message TEXT);
            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY, user_id TEXT, expires INTEGER);
        """)


def install_accounts(app, languages):
    init_database()

    @app.middleware("http")
    async def gate(request: Request, call_next):
        path = request.url.path
        token = request.cookies.get("session", "")
        user = None
        if re.fullmatch("[a-f0-9]{64}", token):
            with database() as db:
                user = db.execute("""SELECT id,name,language,persona,message AS passport FROM users
                    LEFT JOIN passports ON owner=id
                    JOIN sessions ON id=user_id WHERE token=? AND expires>?""",
                    (token, time.time())).fetchone()
        request.state.user = dict(user) if user else None
        if not user and path not in ("/", "/login", "/logout"):
            return JSONResponse({"detail": "Please sign in."}, 401)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.post("/login")
    def login(payload: Login, request: Request, response: Response):
        account, password = identity(payload)
        with database() as db:
            row = db.execute("SELECT id,password FROM users WHERE account=?", (account,)).fetchone()
            uid = row["id"] if row else secrets.token_hex(16)
            digest = hashlib.scrypt(password.encode(), salt=uid.encode(), n=2**14, r=8, p=1) if password else b""
            if row and not secrets.compare_digest(row["password"], digest):
                raise HTTPException(401, "Incorrect password.")
            if not row:
                db.execute("INSERT OR IGNORE INTO users(id,account,password) VALUES(?,?,?)",
                           (uid, account, digest))
                if not db.execute("SELECT id FROM users WHERE id=?", (uid,)).fetchone():
                    raise HTTPException(409, "Please sign in again.")
            token = secrets.token_hex(32)
            db.execute("DELETE FROM sessions WHERE expires<=? OR token=?",
                       (time.time(), request.cookies.get("session", "")))
            db.execute("INSERT INTO sessions VALUES(?,?,?)", (token, uid, int(time.time()) + TTL))
        response.set_cookie("session", token, httponly=True, samesite="lax",
                            secure=request.url.scheme == "https" or bool(os.getenv("RENDER")), max_age=TTL)
        return {"verified": True}

    @app.post("/logout")
    def logout(request: Request, response: Response):
        with database() as db:
            db.execute("DELETE FROM sessions WHERE token=?", (request.cookies.get("session", ""),))
        response.delete_cookie("session")
        return {"ok": True}

    @app.put("/profile")
    def update(profile: Profile, request: Request):
        if profile.language not in languages or profile.persona not in (
            "warm_father", "gentle_mother", "young_adult", "elder"
        ):
            raise HTTPException(400, "Invalid language or persona.")
        with database() as db:
            db.execute("UPDATE users SET name=?,language=?,persona=? WHERE id=?",
                       (profile.name.strip(), profile.language, profile.persona, request.state.user["id"]))
        return {"ok": True}

    @app.put("/passport")
    def save_passport(payload: Passport, request: Request):
        with database() as db:
            db.execute("INSERT OR REPLACE INTO passports VALUES(?,?)",
                       (request.state.user["id"], payload.message.strip()))
        return {"ok": True}
