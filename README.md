# sein-is-goated-videos

A Claude Code skill that makes polished product launch videos in one of two styles:

- **Leo** - a 15-25 s music-only hype cut (FOMO / Polymarket / Axiom style): the product's own button on black, a drumless intro that drops on the reveal, the real UI on a tilting 3D camera, cuts on the beat.
- **Mark** - a 30-70 s narrated explainer (Skale / Replit / Baseten style): one untouched voice-over take that the picture and the music follow, music arranged in layers, a stop on "Introducing".

Both render the product's UI with Skia at 1080p60, synthesize every sound effect, master to -14 LUFS, and deliver a thumbnail and a Discord-sized copy. Each style is packaged from a frame-by-frame and sound-by-sound study of a real agency's films plus many rounds of feedback on films made with it.

## Install

```bash
git clone https://github.com/g4lileo1/sein-is-goated-videos.git ~/.claude/skills/sein-is-goated-videos
```

Then in Claude Code:

```
/sein-is-goated-videos            # asks Leo or Mark, then what the video is about
/sein-is-goated-videos mark       # straight to the narrated style
/sein-is-goated-videos leo our new replay feature
```

Update later with `git -C ~/.claude/skills/sein-is-goated-videos pull`.

## One-time setup

```bash
brew install ffmpeg
python3 -m venv ~/.venvs/video && ~/.venvs/video/bin/pip install skia-python numpy scipy opencv-python
python3 -m venv ~/.venvs/demucs && ~/.venvs/demucs/bin/pip install demucs==4.0.1 torch==2.5.1 torchaudio==2.5.1 soundfile openai-whisper
```

Tell Claude where they are (or export them in your shell): `WHISPER_PY=~/.venvs/demucs/bin/python`, `DEMUCS_PY=~/.venvs/demucs/bin/python`, and use `~/.venvs/video/bin/python` for the scripts. Whisper and Demucs are only needed for the Mark style. Demucs runs on the CPU (Apple's mps backend fails on it).

## Keys (your own; never paste them into chat)

| What | Variable | Cost |
|---|---|---|
| Music (Google Lyria 3 Clip, Gemini API) | `GEMINI_API_KEY` or `GEMINI_KEY_FILE` | about $0.04 per 30 s take |
| Voice, ElevenLabs (Mark style) | `ELEVEN_KEY_FILE` = a private file holding the key | your plan's characters |
| Voice, Fish Audio S2.1 Pro (Mark style) | `FISH_API_KEY` or `FISH_KEY_FILE` | about $0.01 per 45 s take |

Keep key files outside any project folder, `chmod 600`. The scripts read a key only into a request header and never print or save it.

## What's inside

- `SKILL.md` - picks the style, the house rules for both.
- `styles/leo.md`, `styles/mark.md` - each style's formula and step-by-step workflow.
- `references/` - the studies (`leo/`, `mark/`, with film-by-film breakdowns), the full narrated-film process, and the engine docs.
- `scripts/` - the engine: `kit.py` / `timeline.py` / `render.py` (picture), `score.py` (music arrangement + synthesized sound), `master.sh`, `discord.sh`, `gen_music.py`, `stems.sh`, `tts_takes.py` (voice takes), `vo_fit.py` (word timing, take ranking, music fitted to the voice), `analysis/` (glitch, freeze, loudness and drop checks).
- `assets/` - an example film, music prompts and styles, a `vo_fit.py` example config, the Inter font.

## Status

The engine, the voice-timing tool and the ElevenLabs voice path were used on finished films. The direct Gemini (music) and Fish (voice) API paths were added for this shared version and have not been run yet; if one fails, the error message says why.
