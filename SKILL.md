---
name: sein-is-goated-videos
description: Make polished product launch and feature announcement videos in one of two studied agency styles - LEO (a 15-25 s music-only hype cut, FOMO / Polymarket / Axiom style - the product's own button on black, a drumless intro that DROPS on the reveal, the real UI on a tilting 3D camera, cuts on the beat) or MARK (a 30-70 s narrated explainer, Skale / Replit / Baseten style - one untouched voice-over take that the picture and the music follow, music arranged in layers, a stop on "Introducing"). Skia-rendered UI, synthesized sound design, -14 LUFS master, thumbnail and a Discord copy. Run /sein-is-goated-videos [leo|mark]; without a style it asks which one. Use it whenever someone wants a promo video, launch film, product video, feature announcement, explainer, voice-over video, or a video for X/Discord/socials about a feature, or wants to remake, re-time, re-voice or re-score one.
argument-hint: "[leo|mark] [what the video is about]"
---

# Sein Is Goated Videos

Two ways to make a product film, each packaged from a frame-by-frame and sound-by-sound study of a real agency's films plus many rounds of feedback on films made with this method. One engine (`scripts/`) serves both: a film is a Python module of scene functions rendered with Skia at 1080p60; the scorer arranges a generated music take and synthesizes every sound effect; the master lands at -14 LUFS.

## Step 1: pick the style (always first)

Arguments given with the command, if any: `$ARGUMENTS`

- If they name a style, use it: `leo` (also "fomo", "hype", "short") or `mark` (also "skale", "voice", "voice-over", "narrated", "explainer").
- Otherwise ASK before doing anything else, with the question tool if there is one (AskUserQuestion in Claude Code), as one question with two options:
  - **Leo: short hype cut** - 15-25 s (or a ~40 s reading cut), music only, dark and loud. The beat DROPS on the reveal. Best for a launch teaser on X or Discord.
  - **Mark: narrated explainer** - 30-70 s, a voice-over tells the story and the music is built around it. Best when a buyer has to understand what the feature does. Needs a TTS voice (ElevenLabs or Fish Audio key).
- Then read the style's guide in full and follow it: `styles/leo.md` or `styles/mark.md` (relative to this file). Read the reference files it points to when you reach that step.

If the user has not said what the video is about yet, ask for the feature (and where its code or UI lives) right after the style.

## House rules for both styles (each came from a real correction)

- **Never post, publish or send** a video anywhere without the user's explicit yes. Deliver files and say nothing was posted.
- **Frames before the full render** when the user is around: a contact sheet of 8-16 key frames with their times, and a go. If they say they are away ("don't ask me anything"), decide yourself, finish everything and report at the end.
- **Speed with quality:** run independent work in parallel (music takes, voice takes, stems, renders, checks) as background jobs or subagents and keep working. State any money spent (music ~$0.04 a take, a 45 s voice take ~$0.01 on Fish).
- **Every claim comes from the shipped product.** Read the feature's real code and UI copy first; quote button labels, steps and consent text verbatim; map each on-screen claim to its source in a README. Never say "live now" unless it is.
- **Invented numbers only, tagged "Sample data"** on every shot that shows them, under a demo customer name.
- **Speak as the buyer.** Example questions and copy come from the persona who uses the feature (a store owner asks "Which products sold best last week?"), never from the wrong seat.
- **The product's own colours and font**, from its theme tokens and earlier videos, never a reference agency's palette.
- **Third-party apps** (an AI chat, a browser, a store) are drawn from scratch to read as themselves: no screenshots or copied assets, except logos the product itself ships.
- **No bells or "ding" sounds.** Clicks are still highlighted, with a tuned synthesized "thock".
- **Never freeze, slow-mo or hold the picture to make reading time.** The camera always moves.
- **A "style" request means a new story and structure**, not a reskin of the last film.
- **Zero glitches, measured:** no double zooms, garbled numbers, blinking cards or empty frames at cuts (`scripts/analysis/pops.py`, `frozen.py`).
- **Music prompts describe sound, never name artists.**
- **API keys** (ElevenLabs, Fish, Gemini) are the user's own. Keep each in a private file (mode 600) or an environment variable, read it only into a request header, and never write it into the project, a log or a message. If a key was pasted into chat, tell the user to rotate it afterwards.

## Setup (once per machine; see README.md)

Python 3 with `skia-python numpy scipy opencv-python`; a second venv with `openai-whisper` and `demucs==4.0.1` (torch 2.5.1, CPU) for the Mark style, named by `WHISPER_PY` / `DEMUCS_PY`; `ffmpeg`. Keys: `GEMINI_API_KEY` for music (Lyria 3 Clip), and for a voice either `ELEVEN_KEY_FILE` (ElevenLabs) or `FISH_API_KEY` (Fish Audio). If a piece is missing, say exactly which and how to install it, then continue with what works.

## Deliverables (both styles)

`final/<name>.mp4` (and `<name>-vo.mp4` for Mark), 1080p60, -14 LUFS, true peak <= -1 dBTP after AAC; a designed thumbnail (1920x1080 + 1280x720); a Discord copy under 10 MB that opens on the thumbnail (`scripts/discord.sh`); a README with the claims map, what changed and why, the measurements and the rebuild commands. Tell the user what you measured, what nobody has listened to yet, and that nothing was posted.
