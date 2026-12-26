import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

import accounts
import app


class AccountTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.enterContext(patch.object(accounts, "DATA", folder.name))
        self.enterContext(patch.object(app, "DATA", folder.name))
        accounts.init_database()
        self.client = TestClient(app.app)

    def register(self, label="first"):
        login = dict(identifier=label+"@example.org", credential="a long test passphrase")
        response = self.client.post("/register", json=dict(login,language="ta-IN",name="Test"))
        self.assertEqual(response.status_code, 200, response.text)
        return login

    def test_previous_email_account(self):
        uid = "a" * 32
        hashed = accounts.hashlib.scrypt(b"older-pass", salt=uid.encode(), n=2**14, r=8, p=1)
        with accounts.database() as db:
            db.execute("INSERT INTO users(id,account,password) VALUES(?,?,?)",
                       (uid,"email:old@example.org",hashed))
        result = self.client.post("/login",json=dict(identifier="old@example.org",credential="older-pass"))
        self.assertEqual(result.status_code,200)
        with accounts.database() as db:
            self.assertNotEqual(db.execute("SELECT token FROM sessions").fetchone()[0],
                                self.client.cookies["session"])

    def test_throttle(self):
        c = self.client
        wrong = dict(identifier="missing@example.org",credential="wrong")
        self.assertEqual(c.post("/register",json=dict(wrong,language="ta-IN")).status_code,400)
        for _ in range(10):
            self.assertEqual(c.post("/login",json=wrong).status_code,401)
        self.assertEqual(c.post("/login",json=wrong).status_code,429)

    def test_security(self):
        c = self.client
        self.assertEqual(c.post("/login",json={"method":"aadhaar"}).status_code,400)
        self.assertEqual(c.post("/login",json={"method":"phone","credential":"000","identifier":"9000000000"}).status_code,400)
        login = self.register()
        other = TestClient(app.app)
        self.assertEqual(other.post("/login",json=login).status_code,200)
        self.assertEqual(c.post("/logout",headers={"origin":"https://other.example"}).status_code,403)
        new = "a different password"
        self.assertEqual(c.post("/password",json=dict(current=login["credential"],replacement=new)).status_code,200)
        self.assertEqual(other.get("/caregiver-log").status_code,401)
        self.assertEqual(other.post("/login",json=login).status_code,401)
        self.assertEqual(other.post("/login",json=dict(login,credential=new)).status_code,200)
        self.assertEqual(c.post("/logout-all").status_code,200)
        self.assertEqual(other.get("/caregiver-log").status_code,401)

    def test_passport(self):
        c = self.client
        card = {"message": "Please wait for my reply."}
        self.assertEqual(c.put("/passport", json=card).status_code, 401)
        login = self.register()
        self.assertEqual(c.put("/passport", json=card).status_code, 200)
        self.register("second")
        self.assertNotIn(card["message"], c.get("/").text)
        c.post("/login", json=login)
        self.assertIn(card["message"], c.get("/").text)
        c.put("/passport", json={"message": ""})
        self.assertNotIn(card["message"], c.get("/").text)

    @patch.dict("os.environ", SAMVAAD_API_KEY="mock")
    @patch("app.requests.post")
    def test_emergency_call(self, post):
        self.register()
        payload = dict(emergency=True, patient_name="Demo", phone_number="+919000000000",
                       emotion="urgent", text="Please check on me now.")
        post.return_value.ok = False
        self.assertEqual(self.client.post("/call", json=payload).status_code, 502)
        post.return_value.ok = True
        post.return_value.json.return_value = {"status": "queued"}
        self.assertEqual(self.client.post("/call", json=payload).json(), {"status": "queued"})
        sent = post.call_args.kwargs["json"]
        self.assertEqual(sent["user_config"]["user_phone_number"], payload["phone_number"])
        intro = sent["app_config"]["app_overrides"]["initial_bot_message"]
        self.assertIn("Demo", intro)
        self.assertIn(payload["text"], intro)
        self.assertNotIn("cannot speak", intro)

    def test_flow(self):
        c = self.client
        for route in ("call", "transcribe", "translate-speak", "speak", "caregiver-log"):
            self.assertEqual(c.post("/" + route).status_code, 401)
        login = self.register()
        profile = dict(name="Demo Person", language="od-IN", persona="elder")
        self.assertEqual(c.put("/profile", json=profile).status_code, 200)
        c.post("/caregiver-log", json={"text":"demo"})
        old = c.cookies.get("session")
        c.post("/logout")
        self.assertEqual(c.get("/caregiver-log", headers={"Cookie":f"session={old}"}).status_code, 401)
        self.register("second")
        self.assertEqual(c.get("/caregiver-log").json(), [])
        c.post("/login", json=login)
        self.assertIn("Demo Person", c.get("/").text)
        self.assertEqual(c.get("/caregiver-log").json()[0]["text"], "demo")
        self.assertEqual(c.post("/login", json=dict(login, credential="incorrect")).status_code, 401)

    @patch.dict("os.environ", SARVAM_API_KEY="mock")
    @patch("app.requests.post")
    @patch("sarvamai.SarvamAI")
    @patch("sarvamai.play.save", side_effect=lambda result, path: Path(path).write_bytes(b"demo"))
    def test_odia(self, save, sdk, post):
        c = self.client
        self.register()
        post.return_value.json.return_value = {"translated_text":"demo"}
        for route in ("/speak", "/translate-speak"):
            r = c.post(route, json=dict(language="Odia", language_code="od-IN", text="demo", emotion="happy"))
            sdk.return_value.text_to_speech.convert.assert_called_with(
                text="<happy>demo", language_code="od-IN", speaker="arnab_bn_conversation", model="bulbul:v4-pro")
            url = r.json()["audio_url"]
            self.assertEqual(c.get(url).content, b"demo")
            self.register(route[1:])
            self.assertEqual(c.get(url).status_code, 404)

    @patch.dict("os.environ", SARVAM_API_KEY="mock")
    @patch("app.requests.post")
    @patch("sarvamai.SarvamAI")
    @patch("sarvamai.play.save", side_effect=lambda result, path: Path(path).write_bytes(b"demo"))
    def test_tamil_translation_and_delivery(self, save, sdk, post):
        self.register()
        post.return_value.json.return_value = {"translated_text": "தண்ணீர் வேண்டும்"}
        for emotion, tag in [("calm", ""), ("urgent", "<fear>"), ("warm", "<happy>"),
                             ("joyful", "<happy>"), ("sad", "<sad>"), ("playful", "<happy>")]:
            with self.subTest(emotion=emotion):
                payload = dict(text="I need water", source_language_code="en-IN",
                               language_code="ta-IN", emotion=emotion)
                response = self.client.post("/translate-speak", json=payload)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(post.call_args.kwargs["json"]["input"], payload["text"])
                self.assertEqual(response.json()["translated_text"], "தண்ணீர் வேண்டும்")
                sdk.return_value.text_to_speech.convert.assert_called_with(
                    text=tag+"தண்ணீர் வேண்டும்", language_code="ta-IN",
                    speaker="gokul_ta_narration", model="bulbul:v4-pro")
                self.assertEqual(self.client.get(response.json()["audio_url"]).content, b"demo")

    @patch.dict("os.environ", SARVAM_API_KEY="mock")
    @patch("app.requests.post")
    @patch("sarvamai.SarvamAI")
    def test_missing_translation_skips_speech(self, sdk, post):
        self.register()
        post.return_value.json.return_value = {"translated_text": " "}
        result = self.client.post("/translate-speak", json={"text": "I need water"})
        self.assertEqual(result.status_code, 502)
        sdk.assert_not_called()
