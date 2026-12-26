# Sollam · சொல்லம்

**Sollam is an augmentative and alternative communication (AAC) web app for people who find speech difficult.** In ten Indian languages, people can choose how a message sounds, make a phone call, follow a conversation or show someone what they need.

Built by Yogeswaran Vasu for the Sarvam Year-End Hackathon 2026 · Beta Testers

## What you can do with Sollam

| When you want to… | Open | How it works |
|---|---|---|
| Say something with feeling | **Speak · Voice Comparison** | Hear the same words in two tones, choose the one that feels right and save that recording. |
| Write in English and speak in another language | **Speak · Translate** | Read the translation first, then play it aloud or show it in large text. |
| Reach someone by phone | **Call · Call for Me** | Choose a contact or enter a number. A Sarvam voice agent calls on your behalf and reads your message if the person answers. |
| Ask for help without typing | **SOS** | Send a preset call request to one trusted contact. A five-second countdown gives you time to cancel. |
| Follow a conversation across languages | **Care · Live Conversation** | Read captions or transcribe a short recording. See the original alongside the translation, then type a reply to show or speak. |
| Explain where it hurts | **Care · Pain Map** | Select the painful area, describe the pain and review the message before sharing it. |
| Introduce yourself on your own terms | **Care · Communication Cards** | Show a personal introduction, a hospital card for a visit or a custom card for another situation. |
| Say a familiar phrase quickly | **Speak · My phrases & quick replies** | Replay frequently used recordings, show a silent answer or print a reply board. |
| Prepare for a connection loss | **Speak · Offline Essentials** | Download six spoken replies while online and open the saved board independently. |
| Set up the app once | **Settings** | Choose a language, adjust text size, save up to four contacts and designate one for SOS. |

## Speak · Choosing how “I’m proud of you” sounds

Imagine Ravi, a Tamil-speaking father who finds speech difficult after a stroke. His daughter walks in with news. She got the job. Before Ravi finishes typing, someone else tells her, “Appa is very happy.”

Here’s what Ravi wanted to say himself.

> **உன்னை நினைத்து எனக்குப் பெருமையாக இருக்கிறது.**<br>
> I’m proud of you.

With **Voice Comparison**, Ravi can hear the sentence in Calm and Warm, pick the delivery he likes and play it for his daughter. If he saves that version, he can say it again with one tap.

## Call for Me · When a text might go unread

Imagine you need help at home. You can type, but speaking on the phone is difficult. Your sister hasn’t seen your text. A ringing phone gives you another chance to get her attention.

> “Anu, I’m by the front door. I can’t get up. Please come here.”

With **Call for Me**, you write exactly what you want Anu to hear. If she answers, the voice agent identifies who the call is for and reads your words. If typing takes too long, **SOS** uses the preset message “I need immediate help. Please check on me now.”

**A call request doesn’t confirm an answer or delivery.** SOS calls the contact you selected. It does not dispatch emergency services.

## Does it work?

### Try one message from start to finish

Use a signed-in profile with Tamil selected in **Settings** and a configured `SARVAM_API_KEY`. For a fresh installation, follow [Local setup](#run-locally). This walkthrough needs no microphone, phone number or outbound call.

| Step | What to do | What to look or listen for |
|---|---|---|
| 1. Compose | Open **Speak**, select **Calm** and tap **I need water**. | The English phrase appears in the editable message box. |
| 2. Translate | Tap **Translate English to Tamil**. | Tamil text and an audio player appear. Playback waits for you. |
| 3. Choose how to communicate | Tap **Show translation**, close the large-text view, then tap **Play translation**. | The same translated request can be read silently or heard aloud. |
| 4. Compare | Open **Compare how this sounds**, select **Urgent / Help** and tap **Hear this version**. | Alternate between the two players. Listen for a change in urgency while the words, language and speaker stay the same. |
| 5. Reuse | Tap **Use this version**, then **Save this voice message**. Open **My phrases & quick replies** and tap the saved request. | The chosen recording plays from this browser without another synthesis request. |

**If translation fails**, the original draft stays available. Tap **Show large text** to continue communicating. If the message is already in Tamil, use **Speak for Me** directly.

### Try Call for Me with a consenting listener

With `SAMVAAD_API_KEY` and the agent configured, agree on a test call with a friend. Use **Call** and type “This is a Sollam demo. I’ll meet you at the blue gate at five.” Ask your friend what time and place they heard. That checks whether the message reached a listener beyond the app’s request status. Leave SOS out of the demo.

### One phone, two languages

In **Care → Live Conversation**, set **My language** to Tamil and **Their language** to Hindi. With permission, capture a visitor’s question or type “क्या आपको पानी चाहिए?” and tap **Add their Hindi message**. The Hindi original stays visible alongside the Tamil translation. Type “ஆம், எனக்கு தண்ணீர் வேண்டும்.” and tap **Speak reply** for Hindi speech or **Show big** for a silent translation.

## Sarvam depth

The main flow uses Sarvam twice before the first playback. Translate produces the Tamil words, then Bulbul generates their audio. When the user compares feelings, Sollam sends those same Tamil words back to Bulbul with a different delivery tag. It skips a second translation so the wording stays fixed.

| User action | Sarvam integration | What comes back |
|---|---|---|
| Speak a typed message | `/speak` calls Bulbul v4-Pro through the Sarvam Python SDK with a language-specific speaker. | A WAV recording served to the signed-in user. |
| Translate an English draft or Pain Map description | `/translate-speak` chains Sarvam Translate and Bulbul v4-Pro. | Translated text and audio. Pain Map uses Calm. |
| Capture a visitor’s words | `/transcribe` sends short recordings and fallback audio segments to Sarvam speech-to-text. Live captions first try browser recognition. | A transcript the user can read. |
| Answer across languages | `/conversation/translate` uses `sarvam-translate:v1` in both directions. Indian-language spoken replies use `/speak`. | The incoming original and translation, or a translated reply to show or speak. English playback uses the device voice. |
| Call someone | `/call` sends the name, message, emotion and language to Samvaad Voice Agents. | A call request result. Delivery depends on the configured agent and whether the recipient answers. |

**Languages** — Tamil, Hindi, Telugu, Kannada, Malayalam, Marathi, Bengali, Gujarati, Punjabi and Odia. The backend selects a speaker by language. Persona is currently a saved preference.

### What we’re evaluating as beta testers

Six emotion buttons map to four Bulbul delivery settings. Calm sends plain text, Warm, Happy and Playful share `<happy>`, Sad sends `<sad>`, and Urgent sends `<fear>`. Voice Comparison groups choices that use the same tag.

A useful listening test is to play Calm and Urgent in a different order for each listener, without showing the labels. Ask which request sounds more urgent, whether the words are clear, and whether either version sounds unnatural. Repeat with native speakers of another supported language. In particular, does the fear tag convey urgency without making a routine request sound frightening?

**Implementation evidence** — [FastAPI routes](app.py) · [Voice comparison and conversation interface](templates/index.html) · [Account and integration tests](test_accounts.py). Mocked tests cover Tamil emotion tags, the Odia speaker mapping, missing translations and isolation of generated audio between accounts. They cannot establish how natural a voice sounds.

## Usefulness

**The primary user is the person communicating.** We’re designing for people who can type or select on-screen controls and who sometimes or always need another way to speak. This can include people living with ALS or Parkinson’s, stroke survivors, and nonspeaking or intermittently speaking autistic people. Each person decides which tools fit them.

**The other person matters too.** A family member, clinician, colleague or stranger can read a card, ask a question, and wait for an answer. A Deaf or hard-of-hearing participant can follow captions or take turns typing on the same phone.

### Where we hope it helps

| Everyday moment | What the person can do in Sollam | Why it matters |
|---|---|---|
| A clinician asks a family member what brought the patient in | Show a **Hospital Card** with the reason for the visit and a request to ask one question at a time. Use **Pain Map** to describe discomfort. | The patient can start the conversation in their own words. |
| A neighbour speaks Hindi and the person answering prefers Tamil | Read the translated question in **Live Conversation**, then type a Tamil reply for the neighbour to hear in Hindi. | Both people can take a turn in the language they know best. |
| Typing the same request repeatedly gets tiring | Save a spoken phrase in **My phrases**. Frequently replayed messages move to the top when the board reopens. | A familiar request can take one tap instead of a full sentence. |
| A busy counter makes a private conversation difficult | Show a **Personal Card** or create a card just for the pharmacy. | The person can choose what to share in that setting and keep hospital details separate. |
| The connection drops during a journey | Open a previously downloaded **Offline Essentials** board and play “Please wait” or “I need help.” | Six prepared replies remain available without a new speech request. |

## Originality

**The design choice is to let someone audition a sentence before sharing it.** A phrase board can store “I need water.” Sollam lets the person keep a calm version for dinner and an urgent version for when they need help. Both can sit side by side in the same language. The saved phrase includes the chosen recording, so replay preserves the delivery.

That choice extends to silence. At a pharmacy, the person can show just the translated request. At a hospital, they can show a separate card explaining how they answer questions. The person holding the phone decides what the other person sees or hears.

## Polish

### Preferences and privacy

Speak and Call start on Calm and remember your selected feeling in this browser until you change it. Settings keeps language, persona, text size, contacts and account controls together. Larger text and high contrast are available from the header.

Communication cards open full screen so the reader sees the selected card. Age is optional on each card. Phone numbers and contacts are never added automatically.

### Keep a voice ready

- **Personal Voice Memory** ranks explicitly saved phrases by successful replay starts, then recency. Reopen the board to see the new order. Counts stay in this browser for the signed-in profile. This feature does not clone a voice.
- **Offline essentials** is under **Speak → My phrases & quick replies**. Prepare six Calm replies while connected. Each missing clip uses one Bulbul request. Stop and resume without regenerating completed clips.
- **Download offline board** creates a standalone HTML file with those six voice clips and their text. Open it in a browser that supports local HTML audio. The file works separately from the signed-in app. It contains no account details or personal saved phrases. Anyone with the file can hear it. Delete exported files separately.
- **Voice comparison** requests one additional synthesis for each new delivery. Replays reuse the generated audio for that draft. Warm, Happy and Playful share one tag, so the comparison offers a single representative of that group.

### What success would look like

We want to learn whether people can get a turn in the conversation before someone answers for them. In user sessions, we’d ask people to choose a real phrase they often need, try it in Sollam, and tell us what they would change.

- **Effort** — How many taps and how much time does it take to say the phrase again?
- **Expression** — Does the speaker like the delivery? Can a listener recognise the intended feeling without seeing the emotion label?
- **Independence** — Can the person complete a two-language exchange or show the right card without someone else operating the phone?

These are questions for user testing. We haven’t measured those outcomes yet.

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
