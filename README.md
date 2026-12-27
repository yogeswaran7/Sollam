# Sollam (சொல்லம்)

### Emotion-aware voice for people who communicate differently

**Sarvam Year-End Hackathon 2026 — Beta Testers Track**

Built by **Yogeswaran Vasu**

[![Python](https://img.shields.io/badge/Python-FastAPI-3776AB?logo=python&logoColor=white)](#stack)
[![Sarvam](https://img.shields.io/badge/Sarvam-Bulbul%20%7C%20105B%20%7C%20Saaras%20%7C%20Samvaad-FF6B35)](#built-with-sarvam)
[![Languages](https://img.shields.io/badge/Languages-10%20Indian-blue)](#language-support)
[![License](https://img.shields.io/badge/Status-Beta-orange)](#project-status)

> **A voice does more than say words. It says how those words feel.**

Sollam is an augmentative and alternative communication (AAC) web app that gives people who find speech difficult more control over **what they say, how it sounds, and who hears it**.

An ALS patient can say “I love you” with warmth. A stroke survivor can make an urgent request unmistakable. A nonspeaking autistic person can show the exact words, in the right language, before a conversation moves on.

**The same sentence. A different feeling. A different delivery.**

---

## Why Sollam

Most communication apps solve for **words**.

They do not solve for:

- a calm sentence becoming robotic
- an urgent sentence losing urgency
- a loving message sounding identical to a warning
- having to explain emotion on top of an already difficult conversation

Sollam puts emotion inside the voice, not outside it.

1. Type or select a message.
2. Choose Warm, Joyful, Calm, Urgent, Sad, or Playful.
3. Compare deliveries of the same words.
4. Speak, show, save, or call.

The person chooses the emotion. Prediction assists; the person decides.

---

## The Experience

### 1. Compose in the language that feels natural

Type directly in English or one of nine supported Indian languages, translate an English draft, or start with a familiar quick reply.

The concept walkthrough is available in [`demo/Sollam-Day3.srt`](demo/Sollam-Day3.srt).

### 2. Choose the feeling

Sollam uses the `<happy>`, `<sad>`, and `<fear>` emotion tags supported by **Bulbul v4-Pro**.

| Sollam choice | Bulbul delivery |
|---|---|
| Warm / Joyful / Playful | `<happy>` |
| Sad / Vulnerable | `<sad>` |
| Urgent / Help | `<fear>` |
| Calm | Untagged neutral delivery |

The voice does not change the words. It changes how the words arrive.

### 3. Hear it, compare it, then share it

**Voice Comparison** creates two distinct deliveries while keeping the text, language, and speaker fixed. The person can:

- play a voice before sharing it
- show the words silently
- save the recording for reuse
- replay a saved phrase without generating it again
- rank frequently replayed phrases by how useful they are

### 4. Carry the conversation across languages

**Live Conversation** lets two people use different languages in the same conversation.

- browser captions provide immediate recognition
- Saaras handles short recordings and fallback audio
- Sarvam Translate preserves the incoming original alongside its translation
- replies can be shown full screen or spoken aloud

### 5. Call when a person is not beside you

**Call for Me** sends a name, message, emotion, and language to a Samvaad Voice Agent. The recipient can hear the message on a phone call instead of seeing only text.

**SOS** provides a one-tap preset call flow with a five-second cancellation countdown.

> Call status does not prove that someone answered or heard the message. SOS requests a call; it does not dispatch emergency services.

---

## Built with Sarvam

Sollam is designed around six meaningful integration paths across five Sarvam product families.

| Sarvam product | Role in Sollam | API |
|---|---|---|
| **Bulbul v4-Pro** | Expressive neural speech with emotion tags | `/speak` |
| **Sarvam 105B** | Suggests a likely emotion from a draft | `/suggest-emotion` |
| **Saaras STT** | Transcribes short recordings and fallback audio | `/transcribe` |
| **Sarvam Translate** | Translates drafts and Pain Map messages before speech | `/translate-speak` |
| **Sarvam Translate** | Translates both sides of Live Conversation | `/conversation/translate` |
| **Samvaad Voice Agents** | Calls a saved contact or SOS recipient | `/call` |

### Emotion is assisted, never imposed

The Sarvam 105B model can suggest a likely emotion while a person writes. Suggestions are brief and optional:

```text
happy   -> Warm
sad     -> Sad
fear    -> Urgent
angry   -> Urgent
confused -> Calm
calm    -> Calm
```

The model never changes the selected emotion or starts playback. It only illuminates a possible choice.

### Long text stays understandable

Bulbul's expressive tag can weaken as a long sentence gets longer. Sollam keeps messages reviewable and short before synthesis, while the UI supports large text and sentence-by-sentence communication.

### Language-specific voices

The backend maintains a language-to-speaker mapping for Bulbul v4-Pro. The Odia integration uses `od-IN`, not `or-IN`.

---

## Language Support

| Language | Code |
|---|---|
| Tamil | `ta-IN` |
| Hindi | `hi-IN` |
| Telugu | `te-IN` |
| Kannada | `kn-IN` |
| Malayalam | `ml-IN` |
| Marathi | `mr-IN` |
| Bengali | `bn-IN` |
| Gujarati | `gu-IN` |
| Punjabi | `pa-IN` |
| Odia | `od-IN` |

---

## Key Features

| Feature | What it enables |
|---|---|
| **Speak for Me** | Translate and synthesize text with a chosen emotion |
| **Voice Comparison** | Compare calm, warm, urgent, and other deliveries |
| **Voice Feedback** | Record whether a delivery matched the user's intention |
| **Communication History** | Revisit recent messages, emotion, language, and time |
| **Call for Me** | Ask a Samvaad voice agent to call a loved one |
| **SOS** | Send a preset help request after a cancellable countdown |
| **Communication Cards** | Show personal, hospital, or custom information |
| **Pain Map** | Turn a body-area selection into reviewable text |
| **Live Conversation** | Combine captions, transcripts, translations, and replies |
| **Offline Essentials** | Prepare and download six spoken quick replies |

---

## Beta Testing with Bulbul

Sollam's beta work focuses on a practical question:

> **Did the listener hear the emotion that the speaker intended?**

Voice Feedback captures the user's `match` or `no_match` judgment after playback. Ratings include the spoken text, selected emotion, language, Bulbul speaker, and timestamp. They are stored in the signed-in user's local log and are not automatically sent to Sarvam.

Prototype listening areas include:

- whether `<happy>` is clear and consistent across languages
- whether `<sad>` communicates vulnerability without over-slowing speech
- whether `<fear>` communicates urgency without making routine help feel frightening
- whether emotion remains distinguishable in short and long sentences
- whether an Odia speaker mapping works in direct and translated speech

These are deliberately framed as **tests to run**, not scores already claimed. Automatic tests validate tagging and routing; they cannot establish that a generated voice sounds natural to a listener.

---

## Privacy and User Control

- User accounts are required for speech and communication logs.
- The user chooses whether to show or speak a message.
- Personal cards open full screen and show only the selected card.
- Age is optional.
- Phone numbers and contacts are not added automatically.
- Saved phrases, history, and feedback are account-scoped.
- Local secrets stay outside Git.
- SOS is never presented as emergency-service dispatch.

---

## Stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | Jinja, HTML, CSS, JavaScript |
| Accounts | SQLite, session cookies |
| Speech | Sarvam SDK / Bulbul v4-Pro |
| Language model | Sarvam 105B |
| Speech-to-text | Saaras and browser recognition |
| Translation | Sarvam Translate |
| Calling | Samvaad Voice Agents |
| Deployment | Render-compatible ASGI app |

---

## Run Locally

Python 3.11 or newer is recommended.

```bash
git clone https://github.com/yogeswaran7/Sollam
cd Sollam

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

touch .env
# Set SARVAM_API_KEY and, if testing calls, SAMVAAD_API_KEY

uvicorn app:app --reload
```

Open `http://127.0.0.1:8000`.

Create an account with a passphrase of at least 15 characters, then configure your name, language, voice preference, and optional contacts.

### Environment Variables

| Variable | Purpose |
|---|---|
| `SARVAM_API_KEY` | Bulbul, 105B, Saaras, and Sarvam Translate |
| `SAMVAAD_API_KEY` | Outbound call requests |
| `SOLLAM_DATA_DIR` | Optional persistent SQLite and audio directory |

Never commit API keys or generated voice samples.

---

## Main API Routes

| Route | Purpose |
|---|---|
| `POST /speak` | Emotion-aware speech generation |
| `POST /translate-speak` | Translation followed by speech |
| `POST /conversation/translate` | Two-language conversation translation |
| `POST /transcribe` | Recorded speech transcription |
| `POST /suggest-emotion` | Optional 105B emotion suggestion |
| `POST /call` | Voice-agent call request |
| `POST /feedback` | Voice match or no-match feedback |
| `GET /feedback` | Retrieve recent feedback |
| `POST /history` | Save a communication event |
| `GET /history` | Retrieve recent history |

---

## Project Status

Sollam is a working beta with a FastAPI backend, browser interface, account system, voice comparison, call flow, live conversation tools, communication cards, history, and feedback collection.

It is also a research product. Native-speaker listening, lived-experience testing, accessibility evaluation, and broader device testing are still necessary before it can be described as clinically validated.

---

## Repository

- **GitHub:** [yogeswaran7/Sollam](https://github.com/yogeswaran7/Sollam)
- **Demo:** `demo/Sollam-Day3.srt`
- **Implementation:** [`app.py`](app.py), [`accounts.py`](accounts.py), [`templates/index.html`](templates/index.html)
- **Tests:** [`test_accounts.py`](test_accounts.py)

---

**Sollam is not only about making text talk.**

**It is about giving the person behind the text control over how they feel—and how the world hears them.**
