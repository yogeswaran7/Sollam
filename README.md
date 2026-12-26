# Sollam · சொல்லம்

**Sollam helps people who find speaking difficult choose their words, decide how they should sound, and take part in conversations in ten Indian languages.**

Built by Yogeswaran Vasu for the Sarvam Year-End Hackathon 2026 · Beta Testers

## A moment worth building for

Imagine Ravi, a Tamil-speaking father who finds speech difficult after a stroke. His daughter calls to say she got the job. He knows exactly what he wants to say.

> **உன்னை நினைத்து எனக்குப் பெருமையாக இருக்கிறது.**<br>
> I’m proud of you.

By the time Ravi finishes typing, someone else in the room has already told her, “Appa is very happy.”

What would it mean for her to hear those words from Ravi, in Tamil, with the warmth he chose?

In this imagined example, Ravi can write the message in Sollam, listen to two ways of saying it, and choose the one that feels right. He can play it when his daughter gets home or ask Sollam’s voice agent to call her and deliver his words.

## What we’re building

Sollam is an **augmentative and alternative communication (AAC) web app**. It runs in a browser on a phone or computer. A person can type a message, tap a familiar phrase, or point to where something hurts. They choose whether to show the words on screen, play them aloud, or send a message through a phone call.

A short sentence can carry a lot of meaning. “Come here” might be a quiet invitation to sit together or an urgent request for help. **Voice Comparison** lets the person hear the same words with different tones before deciding which version to use. Sarvam generates the voice. The person chooses the message and delivery.

## Who it’s for

**The primary user is the person communicating.** We’re designing for people who can type or select on-screen controls and who sometimes or always need another way to speak. This can include people living with ALS or Parkinson’s, stroke survivors, and nonspeaking or intermittently speaking autistic people. Each person decides which tools fit them.

**The other person matters too.** A family member, clinician, colleague or stranger can read a card, ask a question, and wait for an answer. A Deaf or hard-of-hearing participant can follow captions or take turns typing on the same phone.

## Where we hope it helps

| Everyday moment | What the person can do in Sollam | Why it matters |
|---|---|---|
| A clinician asks a family member what brought the patient in | Show a **Hospital Card** with the reason for the visit and a request to ask one question at a time. Use **Pain Map** to describe discomfort. | The patient can start the conversation in their own words. |
| A neighbour speaks Hindi and the person answering prefers Tamil | Read the translated question in **Live Conversation**, then type a Tamil reply for the neighbour to hear in Hindi. | Both people can take a turn in the language they know best. |
| Typing the same request repeatedly gets tiring | Save a spoken phrase in **My phrases**. Frequently replayed messages move to the top when the board reopens. | A familiar request can take one tap instead of a full sentence. |
| A busy counter makes a private conversation difficult | Show a **Personal Card** or create a card just for the pharmacy. | The person can choose what to share in that setting and keep hospital details separate. |
| The connection drops during a journey | Open a previously downloaded **Offline Essentials** board and play “Please wait” or “I need help.” | Six prepared replies remain available without a new speech request. |

## What success would look like

We want to learn whether people can get a turn in the conversation before someone answers for them. In user sessions, we’d ask people to choose a real phrase they often need, try it in Sollam, and tell us what they would change.

- **Effort** — How many taps and how much time does it take to say the phrase again?
- **Expression** — Does the speaker like the delivery? Can a listener recognise the intended feeling without seeing the emotion label?
- **Independence** — Can the person complete a two-language exchange or show the right card without someone else operating the phone?

These are questions for user testing. We haven’t measured those outcomes yet.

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

## Features

- **Speak** starts on Calm. Choose a feeling, type in your preferred language and play the message. Speak and Call keep the selected feeling on this browser until you change it. Save a clip to replay it from the same browser. The quick reply board also works as large text and can be printed.
- **Call** lets you choose from four locally saved contacts or enter a number. Sollam requests an outbound voice-agent call. A submitted request does not confirm the person answered.
- **Care** includes the Pain Map, Communication Card and Live Conversation. The pain map turns selections into an editable message. Personal, hospital and custom cards can be shown full screen. Age is optional on each card. Phone numbers and contacts are never added automatically. Conversations support browser captions, short recordings, typed messages and spoken replies.
- **Settings** holds language, persona, text size, contacts and account controls. About Sollam is at the bottom. One optional SOS contact receives a call request after a five-second countdown. Cancel before it completes to prevent the request.

## Sarvam integrations

| Feature | Implementation |
|---|---|
| Expressive speech | FastAPI sends text and an optional emotion tag to Bulbul v4-Pro via the Sarvam SDK. Calm is untagged. Warm, Happy and Playful share the happy tag. Sad uses sad and Urgent uses fear. |
| English drafts and Pain Map | FastAPI sends English to Sarvam Translate, then passes the translated words and selected tone to Bulbul v4-Pro. Pain Map uses Calm. |
| Captions | Browser speech recognition first. Sarvam Saaras speech-to-text handles short recordings and fallback audio segments. Availability and delay vary by device and connection. |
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
