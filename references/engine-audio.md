# Audio: the music, the effects, the master

You cannot hear. Everything here was set by measuring the agency's films and our own, and was checked again on the finished files.

## 1. The music

**Generate the takes.** Lyria 3 Clip through `scripts/gen_music.py` (about $0.04 per take, about 30 s each). It calls the Gemini API with your own key (`GEMINI_API_KEY`), or the treg CLI if you have it installed.
- **The answer is megabytes of base64 audio:** let the script decode it to a file, never print it into the context.
- **Run the three styles at the same time** (one command per style with its own `BPM`), three takes each.
- **Prompts** (`assets/prompts.json`):
  - Describe instruments, feel, tempo and key, and ask for "steady groove from the first bar, no intro, no fade-out, no breakdown". We do the arrangement ourselves, because Lyria can't know where the cuts are.
  - **Never name an artist.** Lyria refuses with RECITATION if a prompt is too close to existing music; reword it. Refusals are not charged.

**Choose a take.** Run `scripts/takesheet.py` and read the image. You want:
- **Steady level:** no fade, no breakdown in the first 20 s.
- **A steady beat grid.** Phase drift is a hint only; half-time feels can confuse it.
- **The right feel for the film.**
- **A take with its own quiet intro and a hard drop is the best case:** a dark band, then the full spectrum. Set `own_drop` to that moment so the take's real drop lands on your reveal cut.

Lyria hits the BPM you ask for (we have had one exception, so always measure). A take can come back short or fading out (house_1 was 22 s and faded at 18 s): `gen_music.py measure gen/*.wav` re-measures takes without generating new ones. Keys are unreliable, so take the bass root from the sheet's strongest notes.

**style.json fields:**
- `take`
- `bpm`
- `bar1`: from the sheet.
- `root`: Hz of the strongest bass note. It tunes the click body.
- `own_drop`: null, or the take's own drop time in seconds.
- `intro_db`: an intro trim. Pad-rich takes with long intros need −1.5 to −3 dB for the drop to read.

## 2. The arrangement (`scripts/score.py`)

| Part | Film time | What the music does |
|---|---|---|
| intro | 0 → drop − ½ beat | the same take with its drums removed: median-filter harmonic part (17 frames in time, 17 bins in frequency). High-passed at 120 Hz (4th-order shape), low-passed 700 Hz → 3 kHz rising over the intro, −7 → −4 dB |
| gap | ½ beat before the drop | silence, with the riser running into it |
| DROP | the reveal cut | the full take from one of its own bar lines (`bar1 + n bars`, or `own_drop`) |
| groove | until ½ beat before the claim | the take as it is; widened above 200 Hz (side +90%) because generated takes measure narrow |
| break | ½ beat | hard stop |
| claim | after the break | the groove resumes on the same take position |
| end | the end card | drums cut; the harmonic part plus a 3.4 s reverb of its first 0.7 s ring out; fade to the last frame |

- **Takes shorter than the film:** the take's 8-bar phrase from the drop is repeated with 15 ms equal-power crossfades on bar lines. It doesn't show on the spectrogram.
- **Night/own-drop takes:** the intro is the take's own intro, lightly filter-opened.

## 2b. Layer mode (the Mark variant; `"arrange": "layers"`)

Instead of one mixed take, the scorer uses the take's Demucs stems (`scripts/stems.sh take.wav stems` → drums / bass / other; the vocals stem is left out). It takes them from the take's **full groove** (the first moment drums and bass both play), with one of its bar lines on the drop.

| Part | Film time | What the music does |
|---|---|---|
| intro | 0 → drop | bass + other (harmony) at full level; drums off. Optional `pre_silence`: −30 dB for that many seconds before the drop |
| DROP | the drop scene's first frame (an action) | the drums arrive (3 ms fade) |
| body | → claim | all layers; the film's `LAYERS` events move any layer in dB with a fade (stops, breakdowns) |
| claim | the claim card | drums at `claim_drums_db` (−14) |
| end | end − 0.65 s | drums off; one low hit (`thud`) on the end card; everything fades over the last ≤ 1.5 s |

- Leo mode is unchanged: it gives the same output to 6e-8.
- **The voice-over works in both modes:**
  - `vo`, `vo_at`;
  - `vo_db`: the bed under the voice's active level, default −9;
  - it is set once and never ducked.
- `STEMS=1` writes the `_music`, `_sfx` and `_vo` stems.

## 3. Effects: all synthesized, one per event

Levels are dB of peak over the groove's RMS, before the effects bus trim `FXG` (default −4 dB).

| Call | Sound | When | Default |
|---|---|---|---|
| `click(t)` | **thock**: a 35 ms sine body at 2× the root with a fast pitch drop, a 2 ms band-passed noise transient (1.5–6.5 kHz) and a 92 Hz thump. Ducks the music 3 dB | every real click | +11.5 |
| `softclick(t)` | the thock at 3× the root, softer transient | a tool finishing, a paste, a toggle | +2 |
| `typing(t0, t1, n)` | 1–6 ms band-passed noise ticks, random pitch and level | text typing on screen | −5 |
| `stream(t0, t1)` | sparse random high ticks | something working (a spinner, a tool call) | −11 |
| `counter(t0, t1)` | ticks that speed up | numbers rolling | −10 |
| `knock(t)` | 112→162 Hz knock with low noise (never sub before the drop) | rows or cards landing | −2 |
| `whoosh(t_peak, L)` | noise with its band centre sweeping up, peaking on the cut | every camera move or cut | −1 |
| `thud(t)` | small low hit 76→50 Hz | lock, sink, a heavy UI change | +3 |
| `swell_to(t_end, L)` | reversed-decay noise ending at t | into a reveal or a success | −4 |
| `boom(t)` | sine 52→36 Hz, soft-clipped | frame 1; the claim card | +6 |
| auto `drop()` | riser (noise sweep + a tone gliding 3.2 octaves) into the gap, whoosh, a 64→34 Hz sub boom (ducks 4 dB) and a crack | the drop | |
| auto `endhit()` | a 56→36 Hz boom plus a 6–13 kHz shimmer | the end card | |

**Rules learned:**
- **No bells or "ding" tones anywhere.** Our earlier glass/mug hits were rejected as the "Claude ding".
- **Organic foley fights the hi-hats** in the 2–10 kHz band, and none of the agency films use it.
- **Most effects go in the intro**, where the music is sparse. In the groove keep them few and on the beat.
- **Effects at 10–20% of the energy.** The scorer prints the share; adjust `FXG`.

## 4. Mastering (`scripts/master.sh`)

0. **Pre-limit peaky mixes.** A voice-over or loud clicks can leave too little headroom for loudnorm's linear mode; it then falls back to dynamic mode and lands 1 dB short or more. When that would happen, the script limits the peaks first, just under the final limiter, and prints it. Tested on the first voice-over film (an AI-connector launch for a data product): −15.1 → −14.4 LUFS with voice, and −14.0 without.
1. Two-pass loudnorm to −14 LUFS, TP −1.5.
2. Limiter at 4× oversampling (`aresample=192000,alimiter=0.68`).
3. AAC 256k mux.
4. **True peak measured on the finished mp4.** If it is above −1 dBTP, re-master 1 dB lower, up to 3 times. AAC alone added up to +1.9 dB over the limiter.

**Check the drop** with `scripts/analysis/measure.py film.mp4 <drop_s> <gap_s>`. It compares 2 s after the cut with the 1.2 s before the gap.
- **Targets:** level ≥ +6 dB (+3 is acceptable if the hook is busy with designed sounds) and sub ≥ +12 dB.
- **Too weak:**
  - the intro is too full: trim `intro_db`;
  - or the hook's own effects stack just before the drop;
  - or the intro carries sub: knocks were 70 Hz until we raised them to 112 Hz.
- **Too big (+18 dB or more):** the intro is nearly silent. Raise it; the low-pass may start too low.

## 5. Why measurement and not an AI "listener"

**Gemini 3.8 Flash (video and audio) failed calibration** on a film whose real cue sheet we had:
- It heard 80–86 BPM "lo-fi boom-bap"; the truth was 120 BPM dark electronic.
- Its effect times were only within ±0.25 s, and about 40% of effects were missed.
- It got the effect types wrong.
- On an effects-only stem it **invented** 12 evenly spaced sounds.
- In the agency films it got every section list wrong.

**What did pass:**
- **The transient detector:** 90% of true sound moments within 0.1 s.
- **Google YAMNet tagging:** named glass, clink and ding correctly on the true stem.
- **REPET-SIM separation:** effects share within about 2 points.
- **Reading spectrogram timeline pages yourself.**

Calibrate any new ear on a film you made, where you know the truth (see `analysis.md`).
