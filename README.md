# Sollam · சொல்லம்

**An augmentative and alternative communication (AAC) web app for Indian languages.** Type a message and choose how it should sound, show a communication card in silence, or read captions and reply aloud.

Built by Yogeswaran Vasu for the Sarvam Year-End Hackathon 2026 · Beta Testers

## Try it in 45 seconds

Imagine you can type in English and the person beside you speaks Tamil. Set Tamil as your language during setup. With a configured Sarvam key, try this on **Speak**.

1. Choose **I need water** and tap **Translate English to Tamil**. Sarvam translates the request and generates audio. You see the Tamil words before anyone hears them.
2. Tap **Show translation** to let the other person read the request silently. Close the card and tap **Play translation** to hear the same words.
3. Open **Compare how this sounds**, choose **Urgent / Help** and tap **Hear this version**. Compare it with Calm using the two players. Both versions use exactly the same translated words.
4. Tap **Use this version** and **Save this voice message**. Replay it from **My phrases** without another synthesis request.

Already writing in Tamil? Choose **Speak for Me** for direct speech. If the connection drops before translation, **Show large text** still displays your original draft while the page is open.

## One phone, two languages

In **Care → Live Conversation**, set **My language** to Tamil and **Their language** to Hindi. With permission, capture a visitor’s question or type “क्या आपको पानी चाहिए?” and tap **Add their Hindi message**. The Hindi original stays visible alongside the Tamil translation. Type “ஆம், எனக்கு தண்ணீர் வேண்டும்.” and tap **Speak reply** for Hindi speech or **Show big** for a silent translation.

## Keep a voice ready

- **Personal Voice Memory** ranks explicitly saved phrases by successful replay starts, then recency. Reopen the board to see the new order. Counts stay in this browser for the signed-in profile. This feature does not clone a voice.
- **Offline essentials** is under **Speak → My phrases & quick replies**. Prepare six Calm replies while connected. Each missing clip uses one Bulbul request. Stop and resume without regenerating completed clips.
- **Download offline board** creates a standalone HTML file with those six voice clips and their text. Open it in a browser that supports local HTML audio. The file works separately from the signed-in app. It contains no account details or personal saved phrases. Anyone with the file can hear it. Delete exported files separately.
- **Voice comparison** requests one additional synthesis for each new delivery. Replays reuse the generated audio for that draft. Warm, Happy and Playful share one tag, so the comparison offers a single representative of that group.

## A first conversation

A visitor asks Ravi a question. He opens **Care → Communication Card** and shows the introduction he wrote at sign-up. It asks the visitor to speak directly to him and give him time to type. He can then follow the conversation in captions or show a typed reply. Age is opt-in per card. Phone numbers and contacts are never added automatically. A separate hospital card lets him describe the reason for a visit and how to ask him questions. He can create named cards for other situations and show just one full screen.

## Features

- **Speak** starts on Calm. Choose a feeling, type in your preferred language and play the message. Speak and Call keep the selected feeling on this browser until you change it. Save a clip to replay it from the same browser. The quick reply board also works as large text and can be printed.
- **Call** lets you choose from four locally saved contacts or enter a number. Sollam requests an outbound voice-agent call. A submitted request does not confirm the person answered.
- **Care** includes the Pain Map, Communication Card and Live Conversation. The pain map turns selections into an editable message. The card opens ready to show and can be edited later. Conversations support browser captions, short recordings, typed messages and spoken replies.
- **Settings** holds language, persona, text size, contacts and account controls. About Sollam is at the bottom. One optional SOS contact receives a call request after a five-second countdown. Cancel before it completes to prevent the request.

## Sarvam integrations

| Feature | Implementation |
|---|---|
| Expressive speech | FastAPI sends text and an optional emotion tag to Bulbul v4-Pro via the Sarvam SDK. Calm is untagged. Warm, Happy and Playful share the happy tag. Sad uses sad and Urgent uses fear. |
| English drafts and Pain Map | FastAPI sends English to Sarvam Translate, then passes the translated words and selected tone to Bulbul v4-Pro. Pain Map uses Calm. |
| Captions | Browser speech recognition first. Sarvam speech-to-text handles short recordings and fallback audio segments. Availability and delay vary by device and connection. |
| Two-way conversation | Sarvam Translate converts final captions and typed turns between the selected languages. Bulbul speaks translated Indian-language replies. English audio uses the device voice. |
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
- Profile details and saved cards are stored on the server. Use fictional hospital examples for this prototype. Generated audio and caregiver logs may persist there. Contacts, SOS preferences and saved clips remain in the browser after sign-out. Use a private device.
- Ask permission before captioning. Audio may be processed by the browser provider or Sarvam. Check important captions with the speaker.
- Saved audio can replay during a connection loss while the app remains open. The full app requires a connection at startup. The downloaded essentials board can open independently.
- Calls can contact real people. Only test with their consent. SOS is not an emergency dispatch or guaranteed delivery service. The pain map does not diagnose conditions.
