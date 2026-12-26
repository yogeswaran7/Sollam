# Sollam · சொல்லம்

**An augmentative and alternative communication (AAC) web app for Indian languages.** Type a message and choose how it should sound, show a communication card in silence, or read captions and reply aloud.

Built by Yogeswaran Vasu for the Sarvam Year-End Hackathon 2026 · Beta Testers · Day 3

[Hosted app](https://bulbul-durbar.onrender.com) · [Day 3 walkthrough](demo/Sollam-Day3.mp4) · [English captions](demo/Sollam-Day3.srt) · [Progress report](DAY_3.md)

The hosted version may lag this branch. The walkthrough uses a fictional profile and local narration over screenshots. It does not demonstrate live Bulbul audio.

## A first conversation

A visitor asks Ravi a question. He opens **Care → Communication Card** and shows the introduction he wrote at sign-up. It asks the visitor to speak directly to him and give him time to type. He can then follow the conversation in captions or show a typed reply. His age, phone number and contacts stay off the card.

## Day 3 changes

- **Speak** starts on Calm. Choose a feeling, type in your preferred language and play the message. A successful synthesis resets the choice to Calm. Save a clip to replay it from the same browser. The quick reply board also works as large text and can be printed.
- **Call** lets you choose from four locally saved contacts or enter a number. Sollam requests an outbound voice-agent call. A submitted request does not confirm the person answered.
- **Care** includes the Pain Map, Communication Card and Live Conversation. The pain map turns selections into an editable message. The card opens ready to show and can be edited later. Conversations support browser captions, short recordings, typed messages and spoken replies.
- **Settings** holds language, persona, text size, contacts and account controls. About Sollam is at the bottom. One optional SOS contact receives a call request after a five-second countdown. Cancel before it completes to prevent the request.

## Sarvam integrations

| Feature | Implementation |
|---|---|
| Expressive speech | FastAPI sends text and an optional emotion tag to Bulbul v4-Pro via the Sarvam SDK. Calm is untagged. Warm, Happy and Playful share the happy tag. Sad uses sad and Urgent uses fear. |
| Pain descriptions | Sarvam Translate converts the English description before synthesis. |
| Captions | Browser speech recognition first. Sarvam speech-to-text handles short recordings and fallback audio segments. Availability and delay vary by device and connection. |
| Calling | Samvaad Voice Agents receives the name, message, emotion and language. Agent configuration determines the actual call delivery. |

Language options include Tamil, Hindi, Telugu, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi and Odia. The persona is a saved preference. The speech backend currently picks a speaker by language. Native-language and emotion quality still need listener evaluation.

## Run locally

Use Python 3.11 or newer. The frontend is a single Jinja template served by FastAPI.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [localhost](http://127.0.0.1:8000/), choose **Create account** and enter a unique passphrase of at least 15 characters. Set your name, age, language, persona, optional contact and introduction. Returning users sign in directly.

Set secrets in a local ignored `.env` or your hosting environment. Never commit credentials.

| Variable | Purpose |
|---|---|
| SARVAM_API_KEY | Speech, transcription and translation |
| SAMVAAD_API_KEY | Outbound calling. Check the organization, workspace, agent and connection in app.py before using your own credentials. |
| SOLLAM_DATA_DIR | Optional directory for the SQLite database and generated audio. Use persistent storage on Render. |

Run `python -m unittest test_accounts` for isolated tests with provider calls mocked. Use the Procfile command for deployment. Microphone access requires localhost or HTTPS and permission.

## Privacy and limitations

- Prototype only. Use fictional data for demos. Email ownership verification and self-service password recovery are unavailable. Sessions expire after 24 hours.
- Profile details and the card are stored on the server. Generated audio and caregiver logs may persist there. Contacts, SOS preferences and saved clips remain in the browser after sign-out. Use a private device.
- Ask permission before captioning. Audio may be processed by the browser provider or Sarvam. Check important captions with the speaker.
- Saved audio can replay during a connection loss while the app remains open. Offline startup is not supported.
- Calls can contact real people. Only test with their consent. SOS is not an emergency dispatch or guaranteed delivery service. The pain map does not diagnose conditions.
