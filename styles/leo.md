# Leo style: the short hype cut

Short product films (15-25 s, or a ~40 s reading cut) that feel like the ones Leo's agency makes for FOMO, Polymarket, EthenaPay, Axiom and others: the product's own control on black, a hook made of its data, a drumless intro that DROPS on the reveal, the real UI on a tilting 3D camera, cuts on the beat grid, a hard stop before the claim. It packages a frame-by-frame and sound-by-sound study of ten of their films (`references/leo/study.md`) plus many rounds of real feedback. The house rules in `SKILL.md` apply. One more for this style: **readable beats fast**. When in doubt make a fast cut (~22-25 s) and a reading cut (~40 s); reading time comes from pauses that keep the camera moving, never from slowing whole scenes ("so weird with frozen frames").

## The formula (what 9 of Leo's 10 films do)

1. **Feature card (1.5-5 s):** the app's own control on black (a button, a sidebar card), often clicked; its icon can become the hook's object. Frame 1 carries a **sub boom**.
2. **Hook (2-6 s):** an abstract object made of the product's own data (a trade line drawing itself, customers flocking into a ranked list, a question typing itself). One object carries through the cuts.
3. **Introducing + name (2-3 s): THE DROP lands on this cut.** Before it the music has **no drums and no sub** (pad/filtered, risers, UI ticks synced to animated text); half a beat of silence; then the full beat: level +3...+12 dB (median +7), **sub +12...+29 dB**.
4. **Showcase (5-12 s):** the real UI on a slowly tilting 3D camera, cursor clicks, numbers rolling (never just appearing), text cards cut on beats. Effects sit mostly in the sparse intro; in the groove they are few and land on the beat.
5. **Break:** a 0.1-0.6 s hard stop (or sub-out) before the claim; big word slams land on silence.
6. **Claim card** (one or two big lines from the product's real copy) and **end card**: drums cut on the tagline, one chord rings out under the logo (~1.5 s fade), or a hard stop.

Levels: master -14 LUFS (theirs -8.5...-17.8, median -12.4), true peak <= -1 dBTP after AAC, effects 10-20 % of the energy (theirs 4-27 %), loudness range >= 3-4 LU.

## Workflow

Paths: `S=<this skill's folder>/scripts`, `A=<this skill's folder>/assets` (usually `~/.claude/skills/sein-is-goated-videos/...`). Python needs `skia-python numpy scipy opencv-python` (use the project's venv if one exists) and `ffmpeg`. Work in a folder per film.

1. **Learn the feature** from the code and UI (labels, steps, permissions, what it can and cannot do). Write the claims table first.
2. **Storyboard** with the formula: list scenes with designed lengths (seconds), mark which is the DROP (the reveal), the BREAK (claim card) and the END card. For a reading cut, list where the viewer must read (panel just opened, consent text, each answer).
3. **Music, in parallel now** (it does not depend on the picture): `BPM=120 python $S/gen_music.py <prompts.json> 3 gen` makes 3 Lyria 3 Clip takes of each prompt in the file (~$0.04 each; needs `GEMINI_API_KEY`, or the treg CLI). The Leo prompts in `$A/prompts.json` are glow 75 / night 120 / pulse 100 BPM: put one style in its own file and run it with its BPM. Pick with `BPM=.. python $S/takesheet.py takes.jpg gen/night_*.wav` (read the image: steady grid, no fade, the feel). A take with its own pad intro + hard drop is gold: set `own_drop`. Copy `$A/styles/<style>.json`, fill `take`, `bar1`, `root` (strongest bass note, Hz).
4. **Build the picture:** copy `$A/example_film.py`, replace its scenes. Redraw the product's UI in its own pixel sizes and font (`FONT=` the app's woff2). Read `references/picture.md` for the kit, camera, timeline and pause API.
5. **Check frames:** `BPM=120 python $S/render.py film.py still 1 3 5 ...` -> `still/<film>/sheet.jpg`. Look at every frame (text overlaps, things under the caption fade, cut-offs). Show the owner if they are around.
6. **Render:** `BPM=120 python $S/render.py film.py picture.mp4` (~2 s per second of film on 12 cores). Render once per soundtrack tempo: cuts snap to that tempo's grid.
7. **Score + master:** `python $S/score.py film.py style.json mix.wav && bash $S/master.sh mix.wav picture.mp4 film.mp4`. Put one sound on every thing that happens in the film module's `cues(c, at)` (see `references/audio.md`).
8. **Measure (you cannot hear - measure):** `python $S/analysis/measure.py film.mp4 <drop_s> <gap_s>` (targets above), `python $S/analysis/frozen.py film.mp4 .03` (no still stretches > 0.3 s outside title cards), and `python $S/analysis/av_analyze.py film.mp4 qa name` to draw timeline pages (frames over spectrogram, cuts, beats, hits) and read them: intro dark/filtered, a gap, the drop on the reveal cut, clicks landing on clicks.
9. **Thumbnail + Discord copy:** thumbnail = big name + one-line promise on the left, the tilted product on the right, marks/logo, "Sample data" (render with the kit at 2x, 1920x1080 + 1280x720). `bash $S/discord.sh film.mp4 thumb.jpg film-discord.mp4` (opens on the thumbnail 0.5 s, < 10 MB).
10. **Deliver:** list the files, the measured numbers, what was not verified (nobody listened), and that nothing was posted. Keep a README with the claims table and rebuild commands.

## Picture rules that matter most

- Hide cuts: zoom-through exits (`rush`), match moves, one object carried across (a copied URL flying from one app into the next).
- The cursor **arrives, then holds still through the press** (a click that happens mid-move does not read).
- Numbers count up with tabular figures (`num`); bars grow; rows land one by one.
- Lower captions sit over a fade: keep important UI above y = 650 while one shows.
- Camera: every UI shot slowly tilts/drifts on a 3D plane (`film_rect`), scale ~1.2-2.0, never perfectly flat.
- Reading pauses: `Film(..., holds={scene: [(designed_second, extra_seconds)]})` - put each pause where the cursor rests on its next button or an answer has fully landed; inside the scene use `LIVE.RT` for camera drift, `push(m, LIVE.RT - u)` and `idle()` for the cursor. Title/claim/end cards get longer designed lengths instead of pauses.

## Sound rules that matter most

- Arrange, never loop: the scorer builds intro (drumless, no sub, filter opening) -> riser into a half-beat gap -> drop -> groove -> half-beat stop -> claim -> chord ring-out, all from ONE take so key and tone match.
- One synthesized sound per event: `click` (real clicks, highlighted), `softclick` (tool done, paste), `typing`, `stream` (something working), `counter` (numbers rolling), `knock` (rows/cards landing), `whoosh` (every camera move, peaking on the cut), `thud`, `swell_to`, `boom`. No samples, no bells.
- If the drop measures weak: the intro is too loud or too full (trim `intro_db`, check the hook's own effects are not stacking right before the drop); if effects exceed 20 %: lower `FXG`.

## Reference files (read when you get there)

- `references/leo/study.md` - the ten agency films: section maps, the drop table, tempo/loudness/pump/harmony numbers, picture lessons. Film-by-film breakdowns in `references/leo/breakdowns/`. Read when designing structure or justifying a choice.
- `references/engine-audio.md` - the arranger, the effect recipes and levels, music generation and take choice, mastering, why AI "listeners" are not trusted. Read before writing a cue sheet or touching the score.
- `references/engine-picture.md` - kit and timeline API, camera, pauses with a live camera, redrawing UIs (fonts, third-party apps, SVG icons), thumbnails, traps. Read before writing scenes.
- `references/analysis.md` - the measurement kit (timeline pages, separation, YAMNet tagging, music profile, drop/freeze checks) and how to calibrate any "ear" on a film whose truth you know.
