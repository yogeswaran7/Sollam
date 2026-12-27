import json
import logging
import tempfile
from starlette.concurrency import run_in_threadpool
import os
import threading
import uuid
from datetime import datetime
from typing import Any, Optional

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse

from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
TRANSLATE_URL = "https://api.sarvam.ai/translate"
STT_URL = "https://api.sarvam.ai/speech-to-text"

VALID_EMOTIONS = (
    "happy",
    "sad",
    "angry",
    "fear",
    "confused",
    "whisper",
    "anxious",
    "frustrated",
    "tired",
    "neutral",
    "love",
    "joy",
    "calm",
    "urgent",
    "playful",
)
SPEAKER_MAP = {
    "ta-IN": "gokul_ta_narration",
    "hi-IN": "ritu_hi_conversation",
    "te-IN": "kavitha_te_narration",
    "kn-IN": "chaitra_kn_narration",
    "ml-IN": "anagha_ml_companion",
    "mr-IN": "ritu_mr_narration",
    "bn-IN": "roopa_bn_conversational",
    "gu-IN": "pooja_gu_conversational",
    "pa-IN": "harpreet_pa_narration",
    "od-IN": "arnab_bn_conversation",
}
DEFAULT_SPEAKER = "ritu_hi_conversation"

_log_lock = threading.Lock()

load_dotenv(os.path.join(BASE_DIR, ".env"))
from accounts import DATA, install_accounts

app = FastAPI(title="Sollam")


def activity_log(kind, owner, entry=None):
    """Serialize updates and replace the JSON array only after a complete write."""
    os.makedirs("logs", exist_ok=True)
    path = f"logs/{kind}_log.json"
    with _log_lock:
        try:
            with open(path, encoding="utf-8") as file:
                rows = json.load(file)
        except FileNotFoundError:
            rows = []
        if entry is None:
            limit = 50 if kind == "feedback" else 30
            own = [row for row in rows if row.get("owner") == owner]
            return [{k: v for k, v in row.items() if k != "owner"} for row in own[-limit:]]
        rows.append(dict(entry, owner=owner))
        with tempfile.NamedTemporaryFile("w", dir="logs", encoding="utf-8", delete=False) as tmp:
            try:
                json.dump(rows, tmp, ensure_ascii=False)
                tmp.close()
                os.replace(tmp.name, path)
            finally:
                if os.path.exists(tmp.name):
                    os.unlink(tmp.name)


@app.middleware("http")
async def record_successful_speech(request: Request, call_next):
    # The account middleware runs first. Only inspect the small JSON speech response.
    if request.method != "POST" or request.url.path != "/speak":
        return await call_next(request)
    raw = await request.body()
    response = await call_next(request)
    if response.status_code != 200:
        return response
    body = b"".join([chunk async for chunk in response.body_iterator])

    async def replay():
        yield body

    response.body_iterator = replay()
    try:
        data, result = json.loads(raw), json.loads(body)
        if result.get("audio_url"):
            entry = dict(text=data["text"].strip(), emotion=result["emotion"],
                         language=data.get("language", "Tamil").strip(),
                         tagged_text=result["tagged_text"], timestamp=datetime.now().isoformat())
            await run_in_threadpool(activity_log, "history", request.state.user["id"], entry)
    except Exception:
        logging.warning("Unable to save speech history")
    return response


install_accounts(app, SPEAKER_MAP)


def user_dir(request):
    path = os.path.join(DATA, request.state.user["id"])
    os.makedirs(path, exist_ok=True)
    return path


@app.get("/static/audio/{filename}")
def audio(request: Request, filename: str):
    path = os.path.join(user_dir(request), filename)
    if not filename.endswith(".wav") or not os.path.isfile(path):
        raise HTTPException(404)
    return FileResponse(path)



templates = Jinja2Templates(directory=TEMPLATES_DIR)
templates.env.globals["speech_speakers"] = SPEAKER_MAP


class SpeakRequest(BaseModel):
    text: str
    language_code: str = "ta-IN"
    speaker: Optional[str] = None
    emotion: str = "happy"


class TranslateSpeakRequest(BaseModel):
    text: str
    language_code: str = "ta-IN"
    emotion: str = "happy"
    speaker: Optional[str] = None
    source_language_code: str = "auto"


class CaregiverLogRequest(BaseModel):
    emotion: str = "neutral"
    text: Optional[str] = None
    note: Optional[str] = None
    category: Optional[str] = None
    timestamp: Optional[str] = None


def get_api_key() -> str:
    """Return the Sarvam API key from environment variables."""
    api_key = os.getenv("SARVAM_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="SARVAM_API_KEY is not set in .env",
        )
    return api_key


def normalize_emotion(emotion: str) -> str:
    """Validate and normalize an emotion name."""
    cleaned = (emotion or "").strip().lower()
    if cleaned not in VALID_EMOTIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported emotion '{emotion}'. Choose from: {', '.join(VALID_EMOTIONS)}",
        )
    return cleaned


def resolve_speaker(language_code: str, speaker: Optional[str] = None) -> str:
    """Look up the bulbul:v4-pro speaker for language_code, defaulting to ritu_hi_conversation."""
    return SPEAKER_MAP.get(language_code, DEFAULT_SPEAKER)


def synthesize_and_save(
    request: Request,
    api_key: str,
    text: str,
    emotion: str,
    language_code: str,
    speaker: str,
) -> str:
    """Call Bulbul TTS, save user audio, and return its URL."""
    emotion_map = {
        "happy": "<happy>",
        "joyful": "<happy>",
        "warm": "<happy>",
        "playful": "<happy>",
        "sad": "<sad>",
        "vulnerable": "<sad>",
        "fear": "<fear>",
        "urgent": "<fear>",
        "angry": "<angry>",
        "confused": "<confused>",
        "whisper": "<whisper>",
    }

    tag = emotion_map.get(emotion.lower(), "")
    tagged_text = f"{tag}{text}" if tag else text

    from sarvamai import SarvamAI
    from sarvamai.play import save

    filename = f"output_{uuid.uuid4().hex}.wav"
    path = os.path.join(user_dir(request), filename)
    try:
        client = SarvamAI(api_subscription_key=api_key, timeout=90)
        result = client.text_to_speech.convert(text=tagged_text, language_code=language_code,
                                               speaker=speaker, model="bulbul:v4-pro")
        save(result, path)
        if not os.path.getsize(path):
            raise ValueError("Empty audio")
    except Exception as exc:
        raise HTTPException(502, "Speech synthesis failed") from exc
    return f"/static/audio/{filename}"


def read_caregiver_entries(path) -> list[dict[str, str]]:
    """Read stored caregiver log entries safely from disk."""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as log_file:
            data = json.load(log_file)
            return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    """Serve the Sollam web interface."""
    return templates.TemplateResponse(request=request, name="index.html", context={"profile": request.state.user})


@app.post("/speak")
async def speak(request: Request):
    try:
        data = await request.json()
        text = data.get("text", "").strip()
        emotion = data.get("emotion", "").strip().lower()
        language = data.get("language", "Tamil").strip()

        if not text:
            return JSONResponse({"error": "text is required"}, status_code=400)

        api_key = os.environ.get("SARVAM_API_KEY", "")
        if not api_key:
            return JSONResponse({"error": "SARVAM_API_KEY not set"}, status_code=500)

        emotion_tag_map = {
            "warm / love": "<happy>",
            "joyful / proud": "<happy>",
            "calm / peaceful": "",
            "urgent / help": "<fear>",
            "sad / vulnerable": "<sad>",
            "playful / teasing": "<happy>",
            "happy": "<happy>",
            "sad": "<sad>",
            "fear": "<fear>",
            "angry": "<angry>",
            "confused": "<confused>",
            "whisper": "<whisper>",
            "calm": "",
            "peaceful": "",
        }

        tag = emotion_tag_map.get(emotion, "")
        tagged_text = tag + text if tag else text

        language_code_map = {
            "Tamil": "ta-IN",
            "Hindi": "hi-IN",
            "Telugu": "te-IN",
            "Kannada": "kn-IN",
            "Malayalam": "ml-IN",
            "Marathi": "mr-IN",
            "Bengali": "bn-IN",
            "Gujarati": "gu-IN",
            "Punjabi": "pa-IN",
            "Odia": "od-IN",
        }

        language_code = language_code_map.get(language, "hi-IN")
        speaker = resolve_speaker(language_code)

        from sarvamai import SarvamAI
        from sarvamai.play import save

        client = SarvamAI(api_subscription_key=api_key, timeout=90)

        filename = f"output_{uuid.uuid4().hex[:8]}.wav"
        audio_path = os.path.join(user_dir(request), filename)

        response = client.text_to_speech.convert(
            text=tagged_text,
            language_code=language_code,
            model="bulbul:v4-pro",
            speaker=speaker,
        )

        save(response, audio_path)

        if not os.path.exists(audio_path):
            return JSONResponse({"error": "Audio file was not saved. Check sarvamai SDK version."}, status_code=500)

        file_size = os.path.getsize(audio_path)
        if file_size == 0:
            return JSONResponse({"error": "Audio file is empty."}, status_code=500)

        return JSONResponse({
            "audio_url": f"/static/audio/{filename}",
            "emotion": emotion,
            "tagged_text": tagged_text
        })

    except Exception:
        return JSONResponse({"error": "Speech generation failed."}, status_code=502)


@app.post("/translate-speak")
def translate_speak(request: Request, payload: TranslateSpeakRequest) -> dict[str, Any]:
    """Translate text to target language and synthesize speech via Bulbul."""
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Text must not be empty")

    api_key = get_api_key()
    emotion = (payload.emotion or "").strip().lower()
    speaker = resolve_speaker(payload.language_code, payload.speaker)

    translate_resp = requests.post(
        TRANSLATE_URL,
        headers={"API-Subscription-Key": api_key},
        json={
            "input": text,
            "source_language_code": payload.source_language_code,
            "target_language_code": payload.language_code,
            "speaker_gender": "Male",
            "mode": "formal",
        },
        timeout=30,
    )
    if not translate_resp.ok:
        raise HTTPException(
            status_code=502,
            detail="Translation unavailable.",
        )

    translated_text = (translate_resp.json().get("translated_text") or "").strip()
    if not translated_text:
        raise HTTPException(
            status_code=502,
            detail="Translation response did not contain 'translated_text'",
        )

    audio_url = synthesize_and_save(
        request,
        api_key,
        translated_text,
        emotion,
        payload.language_code,
        speaker,
    )

    return {
        "audio_url": audio_url,
        "emotion": emotion or "calm",
        "translated_text": translated_text,
    }


class ConversationTranslation(BaseModel):
    text: str
    source: str
    target: str


@app.post("/conversation/translate")
def translate_turn(turn: ConversationTranslation):
    text = turn.text.strip()
    languages = set(SPEAKER_MAP) | {"en-IN"}
    if turn.source not in languages or turn.target not in languages or not 1 <= len(text) <= 2000:
        raise HTTPException(400, "Choose supported languages and enter up to 2000 characters.")
    if turn.source == turn.target:
        return {"translated_text": text}
    try:
        response = requests.post(
            TRANSLATE_URL,
            headers={"API-Subscription-Key": get_api_key()},
            json={"model": "sarvam-translate:v1", "input": text,
                  "source_language_code": turn.source, "target_language_code": turn.target},
            timeout=20,
        )
        if response.status_code in (401, 403):
            raise HTTPException(502, "Sarvam authentication failed.")
        response.raise_for_status()
        translated = response.json()["translated_text"]
        if not isinstance(translated, str) or not translated.strip():
            raise ValueError()
    except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
        raise HTTPException(502, "Conversation translation unavailable.") from exc
    return {"translated_text": translated.strip()}


@app.post("/transcribe")
def transcribe(
    file: UploadFile = File(...),
    language_code: str = Form("ta-IN"),
) -> dict[str, str]:
    """Forward uploaded audio bytes to Sarvam Saaras speech-to-text."""
    api_key = get_api_key()
    audio_bytes = file.file.read(8 * 1024 * 1024 + 1)
    if len(audio_bytes) > 8 * 1024 * 1024:
        raise HTTPException(413, "Recording too large")
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty")

    filename = file.filename or "recording.wav"
    content_type = file.content_type or "audio/wav"

    try:
        stt_resp = requests.post(
            STT_URL,
            headers={"API-Subscription-Key": api_key},
            data={"language_code": language_code, "mode": "transcribe"},
            files={"file": (filename, audio_bytes, content_type.split(";")[0])},
            timeout=30,
        )
        stt_resp.raise_for_status()
        transcript = stt_resp.json().get("transcript")
    except (requests.RequestException, ValueError) as exc:
        raise HTTPException(502, "Transcription unavailable") from exc
    if transcript is None:
        raise HTTPException(
            status_code=502,
            detail="Transcription response did not contain 'transcript'",
        )

    return {"transcript": transcript}


@app.post("/call")
async def call_for_me(request: Request):
    data = await request.json()
    text = data.get("text", "")
    emotion = data.get("emotion", "calm")
    language = data.get("language", "Tamil")
    phone_number = data.get("phone_number", "")
    patient_name = data.get("patient_name", "The patient")

    if not phone_number or not text:
        return JSONResponse({"error": "phone_number and text are required"}, status_code=400)

    samvaad_key = os.environ.get("SAMVAAD_API_KEY", "")
    if not samvaad_key:
        return JSONResponse({"error": "SAMVAAD_API_KEY not set"}, status_code=500)

    payload = {
        "app_config": {
            "app_id": "Sollam-Voic-f5e64bd3-4da1",
            "app_version": 3,
            "app_type": "agent",
            "connection_config": {
                "connection_id": "7256a630-c5-355f5356-0a8d",
                "agent_phone_number": "+918064277317"
            },
            "agent_variables": {
                "patient_name": patient_name,
                "message": text,
                "emotion": emotion,
                "language": language
            },
            "app_overrides": {
                "initial_bot_message": f"I am calling on behalf of {patient_name} who cannot speak. Their message is: {text}"
            }
        },
        "user_config": {
            "user_phone_number": phone_number
        }
    }

    if data.get("emergency") is True:
        payload["app_config"]["app_overrides"]["initial_bot_message"] = (
            f"This is an urgent request from {patient_name}. Their message is: {text}"
        )

    try:
        response = requests.post(
            "https://apps.sarvam.ai/api/outbounds/v1/orgs/019e90bc-4c7b-7035-abea-5744b69f795b/workspaces/019e90bc-4cbc-7f3b-94bf-2045d790326d/outbounds",
            headers={
                "Content-Type": "application/json",
                "X-API-Key": samvaad_key
            },
            json=payload,
            timeout=15
        )

        if not response.ok:
            return JSONResponse({"error": "Call request rejected"}, status_code=502)
        return response.json()
    except (requests.RequestException, ValueError):
        return JSONResponse({"error": "Call could not be confirmed"}, status_code=502)


@app.post("/caregiver-log")
def add_caregiver_log(request: Request, payload: CaregiverLogRequest) -> dict[str, str]:
    """Append an expression entry to logs/caregiver_log.json."""
    raw_text = payload.text if payload.text is not None else (payload.note or "")
    text = raw_text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Note or text must not be empty")

    emotion = normalize_emotion(payload.emotion)
    timestamp = (payload.timestamp or "").strip() or datetime.now().strftime("%Y-%m-%d %H:%M")

    entry: dict[str, str] = {
        "emotion": emotion,
        "text": text,
        "timestamp": timestamp,
    }
    if payload.category and payload.category.strip():
        entry["category"] = payload.category.strip()

    path = os.path.join(user_dir(request), "caregiver_log.json")
    with _log_lock:
        entries = read_caregiver_entries(path)
        entries.append(entry)
        with open(path, "w", encoding="utf-8") as log_file:
            json.dump(entries, log_file, indent=2, ensure_ascii=False)

    return {"status": "logged"}


@app.get("/caregiver-log")
def get_caregiver_log(request: Request) -> list[dict[str, str]]:
    """Return the last 20 caregiver log entries."""
    path = os.path.join(user_dir(request), "caregiver_log.json")
    with _log_lock:
        entries = read_caregiver_entries(path)
    return entries[-20:]


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 8000)),
    )

@app.post("/suggest-emotion")
def suggest_emotion(payload: dict) -> JSONResponse:
    try:
        os.makedirs("logs", exist_ok=True)
        text = payload.get("text")
        if not isinstance(text, str) or not text.strip() or len(text) > 8000:
            return JSONResponse({"error": "Enter a message of up to 8000 characters."}, 400)
        prompt = ("What is the emotion of this message? Reply with exactly one word from: "
                  "happy, sad, fear, angry, confused, calm. Message: " + text.strip())
        response = requests.post(
            "https://api.sarvam.ai/v1/chat/completions",
            headers={"API-Subscription-Key": get_api_key()},
            json={"model": "sarvam-105b", "messages": [{"role": "user", "content": prompt}]},
            timeout=12,
        )
        response.raise_for_status()
        emotion = response.json()["choices"][0]["message"]["content"].strip().lower()
        if emotion not in {"happy", "sad", "fear", "angry", "confused", "calm"}:
            raise ValueError()
        return JSONResponse({"suggested_emotion": emotion})
    except Exception:
        return JSONResponse({"error": "Emotion suggestion unavailable."}, 502)


def save_activity(request, kind, payload, extra_fields):
    os.makedirs("logs", exist_ok=True)
    fields = ("text", "emotion", "language", *extra_fields)
    if any(not isinstance(payload.get(k), str) or not payload[k].strip()
           or len(payload[k]) > 10000 for k in fields):
        return JSONResponse({"error": "Invalid or missing fields."}, 400)
    entry = {k: payload[k].strip() for k in fields}
    if kind == "feedback" and entry["verdict"] not in ("match", "no_match"):
        return JSONResponse({"error": "Invalid verdict."}, 400)
    if kind == "history":
        try:
            datetime.fromisoformat(entry["timestamp"])
        except ValueError:
            return JSONResponse({"error": "Invalid timestamp."}, 400)
    activity_log(kind, request.state.user["id"], entry)
    return JSONResponse({"status": "saved"})


@app.post("/feedback")
def save_feedback(request: Request, payload: dict) -> JSONResponse:
    try:
        return save_activity(request, "feedback", payload, ("speaker", "verdict"))
    except Exception:
        return JSONResponse({"error": "Could not save feedback."}, 500)


@app.get("/feedback")
def get_feedback(request: Request) -> JSONResponse:
    try:
        return JSONResponse(activity_log("feedback", request.state.user["id"]))
    except Exception:
        return JSONResponse({"error": "Could not load feedback."}, 500)


@app.post("/history")
def save_history(request: Request, payload: dict) -> JSONResponse:
    try:
        return save_activity(request, "history", payload, ("tagged_text", "timestamp"))
    except Exception:
        return JSONResponse({"error": "Could not save history."}, 500)


@app.get("/history")
def get_history(request: Request) -> JSONResponse:
    try:
        return JSONResponse(activity_log("history", request.state.user["id"]))
    except Exception:
        return JSONResponse({"error": "Could not load history."}, 500)
