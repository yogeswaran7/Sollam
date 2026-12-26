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

    def test_passport(self):
        c = self.client
        card = {"message": "Please wait for my reply."}
        self.assertEqual(c.put("/passport", json=card).status_code, 401)
        phone = dict(method="phone", identifier="9000000001", credential="000")
        c.post("/login", json=phone)
        self.assertEqual(c.put("/passport", json=card).status_code, 200)
        c.post("/login", json={"method":"aadhaar"})
        self.assertNotIn(card["message"], c.get("/").text)
        c.post("/login", json=phone)
        self.assertIn(card["message"], c.get("/").text)
        c.put("/passport", json={"message": ""})
        self.assertNotIn(card["message"], c.get("/").text)

    @patch.dict("os.environ", SAMVAAD_API_KEY="mock")
    @patch("app.requests.post")
    def test_emergency_call(self, post):
        self.client.post("/login", json={"method": "aadhaar"})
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
        phone = dict(method="phone", identifier="9000000000", credential="123")
        self.assertEqual(c.post("/login", json=phone).status_code, 400)
        phone["credential"] = "000"
        self.assertEqual(c.post("/login", json=phone).status_code, 200)
        profile = dict(name="Demo Person", language="od-IN", persona="elder")
        self.assertEqual(c.put("/profile", json=profile).status_code, 200)
        c.post("/caregiver-log", json={"text":"demo"})
        old = c.cookies.get("session")
        c.post("/logout")
        self.assertEqual(c.get("/caregiver-log", headers={"Cookie":f"session={old}"}).status_code, 401)
        c.post("/login", json={"method":"aadhaar"})
        self.assertEqual(c.get("/caregiver-log").json(), [])
        c.post("/login", json=phone)
        self.assertIn("Demo Person", c.get("/").text)
        self.assertEqual(c.get("/caregiver-log").json()[0]["text"], "demo")
        email = dict(method="email", identifier="test@example.org", credential="example123")
        self.assertEqual(c.post("/login", json=email).status_code, 200)
        c.post("/logout")
        self.assertEqual(c.post("/login", json=dict(email, credential="incorrect")).status_code, 401)
        self.assertEqual(c.post("/login", json=email).status_code, 200)

    @patch.dict("os.environ", SARVAM_API_KEY="mock")
    @patch("app.requests.post")
    @patch("sarvamai.SarvamAI")
    @patch("sarvamai.play.save", side_effect=lambda result, path: Path(path).write_bytes(b"demo"))
    def test_odia(self, save, sdk, post):
        c = self.client
        c.post("/login", json={"method":"aadhaar"})
        post.return_value.json.return_value = {"translated_text":"demo"}
        for route in ("/speak", "/translate-speak"):
            r = c.post(route, json=dict(language="Odia", language_code="od-IN", text="demo", emotion="happy"))
            sdk.return_value.text_to_speech.convert.assert_called_with(
                text="<happy>demo", language_code="od-IN", speaker="arnab_bn_conversation", model="bulbul:v4-pro")
            url = r.json()["audio_url"]
            self.assertEqual(c.get(url).content, b"demo")
            c.post("/login", json={"method":"aadhaar"})
            self.assertEqual(c.get(url).status_code, 404)
