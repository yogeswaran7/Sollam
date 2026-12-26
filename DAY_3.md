# Sollam · Day 3 report
27 December 2026 · Yogeswaran Vasu · Sarvam Year-End Hackathon · Beta Testers

## Checkpoint answers

### What problem are you solving, and for whom?

People who communicate by typing may need extra time to answer. People who are deaf or hard of hearing may miss a spoken question. In both cases, explaining how to communicate can take up the first part of every conversation.

### What are you building to solve it?

Sollam lets people type and speak in an Indian language, choose a tone, or show a personal introduction. Day 3 adds a card prepared at sign-up, so a person can introduce themselves without typing the same explanation each time.

### Which Sarvam product or model are you using?

Sarvam’s latest TTS model.

### What does it do in your project?

Bulbul v4-Pro speaks a typed message using the selected language and an emotion tag when appropriate. A user can save the generated clip and replay that particular delivery later.

### How have you connected it?

The browser sends text, language and tone to FastAPI. The backend chooses the speaker, adds the supported tag and calls the Sarvam Python SDK. The browser plays the resulting WAV through an authenticated URL.

### What changed today?

- Simplified the emotion picker and restored Calm after successful speech generation or a call request.
- Removed Daily Care. Kept Pain Map, Live Conversation and the redesigned Communication Card.
- Moved About Sollam to a collapsible footer in Settings and corrected the dark page background.
- Recorded a narrated product walkthrough with ten app screenshots and a fictional profile.

### Evidence and remaining checks

Seven backend tests passed. A mobile Chrome test checked onboarding, the saved card, the pain map and the Calm reset with simulated audio. The example conversation was typed. No real call was placed during filming.

The local Bulbul request for “ஆம்” returned HTTP 403. Check key access before recording a real speech sample. Do not describe the walkthrough narration as Bulbul, or the typed dialogue as live transcription. No patient usability study or ten-language listening test has been completed.

### Recording link

[Watch the Day 3 walkthrough](demo/Sollam-Day3.mp4) · [English subtitles](demo/Sollam-Day3.srt)

For the separate 15-second checkpoint, upload a real screen recording with audible Bulbul output, verify signed-out access and paste the public link into the form. The walkthrough is longer and serves a different purpose.

## LinkedIn post

“Please give me time to type my reply.”

That’s the first thing I wanted someone to be able to say with Sollam, even before turning on the speaker.

On Day 3 of the Sarvam Year-End Hackathon, I made the Communication Card part of sign-up. Write your introduction once, then show it when you meet someone. Your age and emergency contact stay off the card.

I also simplified the Care screen to three tools people can reach quickly — a communication card, live conversation and a pain map.

If you use AAC or support someone who does, what would you want a stranger to understand in those first few seconds?

#SarvamAI #BuildInPublic #Accessibility #AAC
