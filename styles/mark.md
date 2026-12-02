# Mark style: the narrated explainer

Story-led product films (30-70 s) that feel like the ones Mark Vassilevskiy's agency Skale makes: a voice (or one object) tells a short story, the product is revealed on an action, and the music is built in layers around the voice. It packages a study of 16 of his films (`references/mark/study.md`, breakdowns in `references/mark/breakdowns/`) and five rounds of real feedback on the first voice-over film made with this method. Every rule below came from a real correction. The house rules in `SKILL.md` apply; the voice tools here are `$S/tts_takes.py` and `$S/vo_fit.py`.

The voice rule above all: **ONE direct, energetic, flowing take, like a presentation.** Never add, stretch or cut a pause in it, never speed it up. The picture and the music follow the voice.

A music-only Mark film is possible too (`references/mark/study.md`, "The formula, music-only film"); everything below assumes the usual voice-over film, which is also delivered as a music-only mix on the same picture.

## The voice-over arc (adapt the beats to the owner's brief)

1. **Hook (3-4 s):** the buyer's real frustration in a real-looking app.
2. **Old way (3-4 s):** the painful workaround, escalating ("...and repeat, every single week"). Drums are light or absent.
3. **Handoff (~1.2 s):** the old-way pile morphs into the product's first UI element.
4. **Reveal:** a click RELEASES on the spoken product name: the music drops there. The drums left two beats earlier, on "Introducing", with a 0.25 s near-silent hole before the drop.
5. **The system (~2.4 s):** three pillars landing, one per spoken word.
6. **Features (3-6 s each):** each dives out of its pillar and shows the real UI doing it.
7. **Turn ("Now just ask", ~1 s):** one beat of stop, then everything back on a bar line (the re-drop).
8. **Montage (8-10 s):** use cases, one per spoken clause; ONE persistent card swaps its contents.
9. **Callback (~4 s):** the hook's situation again, solved.
10. **Claim (~2 s):** "Your X. Your Y." with the drums thinned to -14 dB.
11. **End card (~3.5 s):** the drums leave 0.65 s before it; one low hit; the name rises ON the spoken name; a fade.

About 2.5 words a second: a 45 s film holds about 110 words.

## Workflow

Paths: `S=<this skill's folder>/scripts`, `A=<this skill's folder>/assets` (usually `~/.claude/skills/sein-is-goated-videos/...`). Python with `skia-python numpy scipy opencv-python`, a second venv with `openai-whisper` and `demucs==4.0.1` (torch 2.5.1; CPU only) named by `WHISPER_PY` / `DEMUCS_PY`, and `ffmpeg` (see `README.md` for the one-time setup). Work in one folder per film.

1. **Learn the feature** (code, UI copy, limits, what it can NOT do, font file, colour tokens). Write the claims table.
2. **Write the script** (`references/mark/process.md` section 4): one paragraph, no "...", lists as ONE comma sentence, short pillar lines with commas, every picture beat gets words (if the picture needs more time, add a spoken phrase, never a pause), end on the product name alone. Save it as `SCRIPT.txt`.
3. **In parallel now** (none depends on the picture):
   - **Voice takes:** `python $S/tts_takes.py SCRIPT.txt vo/candidates --engine fish --voice <id> --n 5 --name <voice>`. ElevenLabs with the owner's key: `ELEVEN_KEY_FILE=<private file> ... --engine eleven --voice <id> --n 8` (eleven_v3, stability 0.5). Public voices that worked: Fish "SleepyCat" `0d472141c45549ff993bb70198a3a89e` (warm, confident), ElevenLabs "Courtney" `xd8j2LFPw16XKmJ5qeBK` (friendly, conversational). Fish needs `FISH_API_KEY` (or the treg CLI); ElevenLabs needs the owner's key in a private file.
   - **Music:** 3 takes of the `house` prompt (`$A/prompts.json`; `tresillo` for music-only, `lofi` under a voice product), `BPM=120 python $S/gen_music.py <one-entry prompt file> 3 gen` (Lyria 3 Clip, ~$0.04 a take, `GEMINI_API_KEY` or treg); pick the steadiest with `takesheet.py`; then stems: `bash $S/stems.sh gen/<take>.wav stems`. Copy `$A/styles/house.json` and fill `take`, `bar1`, `root`, `stems`.
4. **Pick the take and time the film to it.** Copy `$A/film_vo_example.py` to `film_vo.py` and fill it (lines, drop word, music, events, scenes, keys). Then:
   ```bash
   WHISPER_PY=... python $S/vo_fit.py film_vo.py --report vo/candidates/*.wav     # words, fillers, stray "?", pauses, fit, ranked
   WHISPER_PY=... python $S/vo_fit.py film_vo.py vo/candidates/<pick>.wav --tag <name>
   ```
   Reject a take with a filler ("mmm"), a "?" the script lacks, a silence over ~0.5 s, a pause inside a sentence, or no fit (cost >= 99). Never patch a take. Let the owner pick between the best two by ear when they are around. The second command lays the take as ONE piece, varispeeds the music (at most +-2.5 %) so bar lines fall in the narrator's breaths, and writes `vo/<name>/timing.json`, `vo_<name>.wav` and the scorer styles.
5. **Build the picture** as a film module that reads `timing.json` (scene starts + the spoken words things land on). Read `references/mark/process.md` section 7 and `references/engine-picture.md`. Scene lengths come from the voice, so scale animation constants with the scene (`sc = clamp(d/1.5, .6, 1)`).
6. **Frames first:** `python $S/render.py film.py still <t> ...` and look at every frame; show the owner if around.
7. **Render, score, master:** `python $S/render.py film.py pic.mp4`; `FXG=2 python $S/score.py film.py st_<name>.json mix.wav` and the same with `st_<name>_vo.json` for the voice-over mix; `bash $S/master.sh mix.wav pic.mp4 final/<film>.mp4` for each. The film module scripts its layer moves in `LAYERS` (`references/mark/layers.md`).
8. **Measure** (`references/mark/process.md` section 11): `python $S/analysis/pops.py film.mp4 <scene starts>` (pops, flickers, blanks, empty frames after each cut), `python $S/analysis/frozen.py film.mp4` (no still stretch over 0.25 s), silences inside the voice, Whisper on the FINAL mix (every word, in order), -14.0 LUFS and <= -1 dBTP after AAC.
9. **Thumbnail + Discord copy:** a designed thumbnail (1920x1080 + 1280x720); `bash $S/discord.sh film.mp4 thumb.jpg film-discord.mp4` (opens on the thumbnail, under 10 MB).
10. **Deliver:** both versions (voice-over first), the README (what changed and why, claims map, take and settings, money spent, measurements, rebuild commands), and the report: what changed, what caused each problem, where the files are, that nothing is posted and that only automated checks have "heard" it.

## Rules that matter most

**Voice**
- ONE request for the whole script; never line by line. No delivery tags. Fish: temperature 0.6, speed 1.0. ElevenLabs: `eleven_v3`, stability 0.5 (`eleven_multilingual_v2` pauses at nearly every comma). v3 varies take to take, so make 5-10.
- The voice is the clock: its first sound at ~0.45 s, then nothing moved. Scenes start ~0.3 s before their line (0.6 s if they open with a dive); things that land start moving ~0.2 s before their word. On-screen text may lead the voice by up to 0.6 s, never trail it.
- When the narrator leaves almost no breath, `vo_fit.py` lets a cut land up to 80 ms into the line's first word (it reads as on the word). Then time that scene's title to the spoken word, not to the cut.

**Picture**
- A transition belongs to ONE scene; the next opens on its last frame. First content on every scene's first frame.
- Fly-throughs: a linear clock with an ease-in zoom, the object fading only in its last 25 %, the next content the moment it ends.
- Counters and typed text use the frame's own time (quantised to 60 fps) and their final width, or motion blur garbles digits.
- Montage: one persistent card, contents swapped with a 0.12 s fade.
- The camera pushes 2-9 % in every scene; landed objects float. A named cursor ("You") glides, rests, and presses 85 ms before the release.

**Sound**
- Layers, not ducking: bass and chords from frame 1 (light drums at -6 dB in the voice-over version), drums out two beats before the drop, a 0.25 s hole, full drums on the release, one beat of stop at the turn, drums -14 dB on the claim, out 0.65 s before the end card, one low hit, a fade.
- The bed sits 9 dB under the voice's active level, set once. Effects 3-8 % of the energy (`FXG=2`), front-loaded; one synthesized sound per picture event.
- Click tuning follows the varispeed (`root / speed`, done by `vo_fit.py`).

## Reference files (read when you get there)

- `references/mark/process.md`: the full step-by-step method with every number: script, voice (Fish and ElevenLabs), word timing and the music fit, picture, music, sound-design table, mastering, checks, deliverables, the table of mistakes already made, and a final checklist. Read it before starting a film and again before delivering.
- `references/mark/study.md`: Mark's films measured: when to use his form, both formulas (music-only and voice-over), the picture system (morphs, light grounds, one accent, giant cropped type, named cursors, scribbles), short cuts and reels, what not to copy. Film-by-film breakdowns in `references/mark/breakdowns/`.
- `references/mark/layers.md`: driving `score.py` in layer mode (style keys, `LAYERS`, `AUTO_CUES`, voice bed, `STEMS=1` checks) and the history of the first voice-over film's five takes.
- `references/engine-picture.md`: the drawing kit, camera, timeline and render API. `assets/example_film.py` shows the kit in a (Leo-form) film.
- `references/engine-audio.md`: the scorer's sound recipes, music generation and take choice, mastering.
- `references/analysis.md`: the measurement kit (timeline pages, drop and freeze checks, sound tagging) and how to calibrate any "ear".
- `assets/film_vo_example.py`: a complete `vo_fit.py` config for a 45 s voice-over film.
