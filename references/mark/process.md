# How to make a voice-over product video (the full process)

This is the exact process behind a finished 45-second feature announcement film (the first voice-over film, an AI-connector launch for a data product, takes 1-5): a realistic voice-over, animated product UI, a layered music bed, synthesized sound design, and mastered and checked deliverables. It took five rounds of owner feedback to get right. Every rule below comes from a real correction.

**How to use this document.** The owner sends you, separately, what THIS video should show: the feature, the story beats and the look. That brief wins on content and design. This document is the method: how to write, voice, time, animate, score, master, check and deliver. Follow it step by step. Where the brief and this document disagree on content, follow the brief. Where they disagree on process quality (no pauses, no glitches, checks before delivery), ask.

---

## 0. The owner's standing rules (non-negotiable)

1. **Never post, publish or send** the video anywhere without the owner's explicit yes. Deliver files, and say nothing was posted.
2. **Speed with quality.** Run independent work in parallel (voice takes, music takes, renders, analysis) as background jobs or subagents, and keep working while they run. State any money spent.
3. **Frames before the full render** when the owner is around: show a contact sheet of 8–16 key frames, labelled with their times, and get a go. If they say they are away, decide yourself and finish everything.
4. **Every claim comes from the real product.** Read the feature's code and UI copy first. Quote button labels, steps and consent text verbatim. Map each on-screen claim to its source file in the README. Never say "live now" unless it is.
5. **Numbers on screen are invented sample data**, tagged "Sample data" on every shot that shows them, under a demo customer name.
6. **Speak as the customer.** Example questions and copy come from the buyer's seat, in the persona who will use the feature.
7. **Third-party apps** (an AI chat, a browser, a store) are drawn from scratch to read as themselves. Use no screenshots or copied assets, except logos the product already ships.
8. **The product's own colours**, never a reference agency's palette. Take them from the app's theme tokens (CSS variables, Tailwind config) and its earlier videos.
9. **No bells and no "ding" sounds.** Clicks are still highlighted, with a tuned synthesized "thock".
10. **Never freeze, slow-mo or hold the picture to make reading time.** The camera always moves.
11. **A "style" request means a new story and structure, not a reskin** of the last film.
12. **The voice is ONE direct, energetic, flowing take.** Never add or stretch a pause in it. The picture AND the music follow the voice.
13. **Zero animation glitches**: no double moves, no garbled numbers, no blinking elements, no empty frames at cuts. Measured, not eyeballed (section 11).

---

## 1. Toolchain

- **Python 3 venv for rendering and analysis:** `skia-python`, `numpy`, `scipy`, `opencv-python`.
- **A second venv for audio ML:** `openai-whisper` (word timestamps) and `demucs==4.0.1` with `torch==2.5.1`/`torchaudio==2.5.1`/`soundfile` (stems). Run Demucs on the CPU: Apple's `mps` backend fails on htdemucs.
- **ffmpeg / ffprobe.** Homebrew builds may lack `drawtext` and `rubberband`. Label contact sheets with OpenCV, and never time-stretch a voice.
- **Paid generators, with your own keys:**
  - Voice: Fish Audio S2.1 Pro (about $0.01 per 45-second take) through `$S/tts_takes.py` with your own Fish key (`FISH_API_KEY`), or the treg CLI if installed. ElevenLabs with your own key. MiniMax Speech 2.8 HD (about $0.06 a take) is an alternative the scripts don't call. Gemini Flash TTS is not good enough.
  - Music: Google Lyria 3 Clip ($0.04 per ~30 s take) through `$S/gen_music.py` with your own Gemini key (`GEMINI_API_KEY`), or the treg CLI if installed. The answer is megabytes of base64: let the script decode it, never print it.
- **This skill's scripts** (`S=~/.claude/skills/sein-is-goated-videos/scripts`):
  - `tts_takes.py`: N whole-script takes in parallel (Fish with your key or the treg CLI, or ElevenLabs with your own key), settings that worked;
  - `vo_fit.py`: per-piece Whisper word times, the take report, the music fit, the varispeed music + stems, `timing.json` and the scorer styles;
  - `kit.py`, `timeline.py`, `render.py` (Skia drawing kit, 3D camera, 1080p60 with motion blur), `score.py` (layer mode + sound design + voice bed), `master.sh`, `discord.sh`, `stems.sh`, `gen_music.py`, `takesheet.py`;
  - `analysis/`: `pops.py` (glitches, empty cuts), `frozen.py`, `measure.py`, `av_analyze.py`.
- **A worked config:** `assets/film_vo_example.py` is the first voice-over film's `vo_fit.py` config. That film's scenes, its own engine and its round-by-round notes are not included.

---

## 2. Learn the feature

Before writing a word:
- Read the feature's actual code and UI: its routes, components, copy strings and limits.
- Write down the real button labels, steps, permissions and what the feature can NOT do (often the strongest trust line).
- Note the product's font file (e.g. from the web build's `static/media/*.woff2`) so redrawn UI matches pixel for pixel.
- Note the colour tokens: ground, text, secondary text, card, success, alert, warning.
- Decide the persona the voice speaks to.

---

## 3. Story and structure

The default arc for a 40–50 s voice-over film (story-led, studied from Skale's films for Replit, Baseten, Google and Perplexity). Adapt the beats to the owner's brief:

| # | Beat | Job | Typical length |
|---|------|-----|----------------|
| 1 | Hook | The customer's real frustration, shown in a real-looking app | 3–4 s |
| 2 | Old way | The painful workaround, escalating ("…and repeat, every single week") | 3–4 s |
| 3 | Handoff | The old-way pile morphs into the product's first UI element (one object becomes the next) | ~1.2 s |
| 4 | Reveal | A click releases on the product name: the music DROPS on the spoken name | 3–3.5 s |
| 5 | The system | The feature in 3 pillars (three objects landing, one per spoken word) | ~2.4 s |
| 6–8 | Features | Each opens by diving into its pillar, and each shows the real UI doing the thing | 3–6 s each |
| 9 | Turn | "Now just ask / Now just …": a short beat, the music re-drops | ~1 s |
| 10 | Montage | Several real use cases, one per spoken clause; one persistent card swaps its contents | 8–10 s |
| 11 | Callback | The hook's opening situation again, now solved | ~4 s |
| 12 | Claim | Two short sentences ("Your X. Your Y.") | ~2 s |
| 13 | End card | The logo draws on, the name is spoken, then the product address or URL | ~3.5 s |

One event per beat. Every transition belongs to ONE scene, and the next scene opens on the previous scene's last frame.

---

## 4. The script

- **Word budget:** a natural read is about 2.5 words per second, so a 45 s film is about 110 words.
- **One paragraph. No "..." anywhere**, because TTS engines hesitate on ellipses. Use commas and full stops only.
- **Lists are one flowing sentence with commas** ("who your top customers were last week, which items are still selling, how concentrated revenue is, and which invoices are still due"). Never separate questions: the engine reads each as a question and waits.
- **Short pillar lines use commas** ("One link, eight tools, read-only."), not three full stops.
- **Give every picture beat its words.** If an animation needs more time than the read gives, ADD A SPOKEN PHRASE that carries it; never a pause. Two examples:
  - "…upload, and repeat, **every single week**." The pile of files multiplies on these words.
  - "Introducing <Product>, **so your AI can finally see your <data>**." This answers the hook, and the on-screen subtitle is this exact line.
- **On-screen text matches the spoken words.** Text may lead the voice by up to about 0.6 s, but never trail it.
- **End with the product name alone** ("<Product>."), so the end card lands on it.
- Save the script as `SCRIPT.txt`, exactly as sent to the engine.

---

## 5. The voice

**Generate the WHOLE script as ONE request**, so sentences connect with natural breaths. Never generate line by line, which sounds fake and leaves dead air.

Request for Fish Audio S2.1 Pro (`req.json`):
```json
{
 "text": "<the whole script, one paragraph>",
 "reference_id": "0d472141c45549ff993bb70198a3a89e",
 "format": "wav", "sample_rate": 44100,
 "temperature": 0.6, "top_p": 0.7,
 "prosody": {"speed": 1.0, "volume": 0, "normalize_loudness": true},
 "chunk_length": 300, "normalize": true, "latency": "normal",
 "repetition_penalty": 1.2, "condition_on_previous_chunks": true
}
```
```bash
curl -s -o take.wav https://api.fish.audio/v1/tts -H "Authorization: Bearer $FISH_API_KEY" -H 'Content-Type: application/json' -H 'model: s2.1-pro' -d @req.json
# or, with the treg CLI: treg call fishaudio.tts.s2-1-pro --header 'model: s2.1-pro' --data @req.json > take.wav
```
`python $S/tts_takes.py SCRIPT.txt vo/candidates --engine fish --voice <id> --n 5 --name <voice>` does this for N takes at once and saves each request next to its take.
- `0d472141c45549ff993bb70198a3a89e` is Fish's public voice "SleepyCat", a voice that worked: warm, real and confident. Use it unless the brief names another voice. If the owner wants to choose a new voice, generate 4–6 candidates (Fish and MiniMax voices) of the same script, export them as MP3s at matched loudness, and let them pick by ear.
- **Settings that worked:** temperature 0.6, speed 1.0. Speed above 1.0 risks processing artefacts. For energy, rely on the read and the music.
- **Do NOT use delivery tags** like `[energetic presenter]`: they made the engine turn lists into separate questions.
- **Make 5 takes in parallel**; Fish allowed 5 concurrent requests. Then pick by measurement: `python $S/vo_fit.py film_vo.py --report vo/candidates/*.wav` prints everything below per take and a ranked table:
  - every script word heard, in order;
  - no filler or murmur ("um", "mmm"). **Reject such a take; don't patch it**, because muting leaves a hole;
  - **no "?" in Whisper's transcript where the script has none.** Whisper punctuates rising intonation, so a stray "?" means the engine read a statement as a question;
  - no silence over about 0.5 s anywhere inside the read, and no pause inside a sentence;
  - the ending lands (full stops, not a run-on "Your X, your Y, Product,").
- Keep every take and its request JSON in `vo/candidates/`, and record which one was picked and why.

**ElevenLabs (with a voice id and your own API key).** Keep the key in a private temp file (mode 600) and use it only in the request header. Never write it into the project, a log or a message. Shared Voice Library voices work in text-to-speech straight by their id, even though `GET /v1/voices/{id}` answers "not found" for them.
```bash
curl -s -o take.mp3 -H "xi-api-key: $(cat /path/to/.key)" -H 'Content-Type: application/json' \
  "https://api.elevenlabs.io/v1/text-to-speech/<voice_id>?output_format=mp3_44100_192" \
  -d '{"text":"<the whole script>","model_id":"eleven_v3","voice_settings":{"stability":0.5,"similarity_boost":0.8,"style":0,"use_speaker_boost":true}}'
ffmpeg -i take.mp3 -ar 44100 -ac 1 -c:a pcm_s16le take.wav
```
`ELEVEN_KEY_FILE=<private file> python $S/tts_takes.py SCRIPT.txt vo/candidates --engine eleven --voice <id> --n 8 --name <voice>` does it for N takes, keeping the key out of argv, logs and the request files.
- Use **`eleven_v3` with stability 0.5**. It reads a paragraph as one connected presentation. `eleven_multilingual_v2` paused at nearly every comma, even at speed 1.1–1.15, and blurred two words of the script into a different phrase.
- v3 varies a lot from take to take: some stutter ("th... thing"), hesitate ("can... finally") or read list items as questions. Make 5–10 takes (5 run at once on a Creator plan) and pick with the same checks as above.

---

## 6. Word timing and the timeline (the voice is the clock)

**Word times.** Whisper over a whole 45 s read drifts up to about 1.2 s around pauses. So:
1. Find real silences: 10 ms RMS envelope, at least 0.15 s under −38 dB. A breath at −22 to −36 dB is not silence.
2. Cut the read at the silences, and merge pieces until each is at least 1.5 s long, so Whisper has context.
3. Transcribe each piece separately (one model load), then add back each piece's offset. This is accurate to about 0.03 s.
4. Align the heard words to the script with `difflib.SequenceMatcher`. Normalise first:
   - lowercase, strip punctuation;
   - aliases for common mishearings: "8"→"eight", "clod"→"claude", product-name variants;
   - join split tokens ("read only"→"readonly");
   - split joined ones ("ProductMCP"→"product mcp").

   Words not heard are interpolated between their neighbours.

**The timeline.**
- The take goes on the film as ONE piece, with ONE offset (its first sound at about 0.45 s). Nothing is cut, moved, stretched or sped up.
- Scenes start about 0.3 s before their line. A scene that opens with a 0.5 s dive starts 0.6 s before it, and a scene whose first object drops in starts 0.2 s before its word, so the object is already moving on frame 1.
- Things that land (objects, docks, counters, strike-throughs, list items) start their move about 0.2 s before their spoken word, so they arrive on it.
- **The drop:** the Copy (or Install, or Connect) click RELEASES on the first syllable of the product name. The name title appears about 0.2 s later, while it is being spoken.
- **The music fits the voice, never the reverse.** The music's speed is changed by a plain resample of at most ±2.5% (tempo and pitch move together; no stretch artefacts). That puts bar lines inside the narrator's own breaths before:
  - the re-drop (the turn, beat 9);
  - the claim;
  - the end card.

  The bar line on the drop is set by where the music starts. Cut those three scenes on the chosen bar lines. Usually the speed change is under 1%, which nobody can hear.

**The tool: `scripts/vo_fit.py`** (numpy + scipy here; Whisper in `$WHISPER_PY`). It does all of the above from a small config, `film_vo.py`, next to the film. Copy `assets/film_vo_example.py`:
- `PHRASES`: the script exactly as sent, split into keyed lines;
- `ALIAS` / `JOIN`: this script's mishearings;
- `DROP = (line, word, -0.03)`: the click releases 30 ms before the product name;
- `MUSIC`: the take, its stems, `bpm`, `bar1`, `root`, extra scorer style keys;
- `EVENTS`: each music event fitted into a breath, `dict(after=line, before=line, need=4|2|1)` (bar, half bar, beat), optional `lo`/`hi`/`hi_word` to shape its window;
- `scenes(W, ON, OFF, T)` and `keys(W, ON, OFF, T)`: scene starts and the spoken words the picture lands on. `W(line, word, n)` is a word's onset, `ON`/`OFF` a line's sound start/decay, `T` holds `DROP`, `BEAT`, `DUR` and each event's time.

```bash
WHISPER_PY=<whisper venv>/bin/python python $S/vo_fit.py film_vo.py --report vo/candidates/*.wav   # rank the takes
WHISPER_PY=... python $S/vo_fit.py film_vo.py vo/candidates/<pick>.wav --dry                        # the fit only
WHISPER_PY=... python $S/vo_fit.py film_vo.py vo/candidates/<pick>.wav --tag <name>                 # write everything
```
It writes `vo_<tag>.wav` (the take on the film, one piece), the music and stems resampled by the fitted speed (`gen/<take>_<tag>.wav`, `stems/<take>_<tag>/`), `st_<tag>.json` + `st_<tag>_vo.json` for `score.py`, and `vo/<tag>/timing.json` (`scenes`, `keys`, `phrases`) for the film module to read. The fit tries every speed in ±2.5 % in 0.01 % steps; each event takes its asked division, else half a bar (+1), else a beat (+3), plus |speed−1|×20 and a small lateness cost. A cost of 99 or more means no speed fits: pick another take, never add a pause. Proven: it reproduces takes 4 and 5 of the first voice-over film byte for byte.

**When the narrator leaves almost no breath** (for example 0.1 s between the claim and the product name), no bar line may fit before the line. `vo_fit.py` does this by itself: when the strict fit costs 2 or more, it runs the fit again with each window's latest point moved to **80 ms after the line's first word onset**, at a cost of +0.5 per event, and keep that result only if it is cheaper. A drum hit or a cut that lands within 80 ms of a word reads as on the word. An end card that cuts on the word must time its title to the spoken word, not to the cut.

**The take report** (`--report`) lists, per candidate, every gap over 0.18 s between words with its true silence (frames under −38 dB), marked MID inside a sentence, plus fillers, stray "?", unheard words and the fit; then a ranked table. Compare the takes side by side.

---

## 7. The picture

- **Engine:** Skia (skia-python), 1920×1080, 60 fps. Each frame averages 8 sub-frames over half a frame (180° shutter motion blur). Encode H.264 at crf 15, using all cores but one.
- **A film is a Python module of scene functions** `f(canvas, u, d)`: `u` is seconds into the scene and `d` the scene's length. The timeline (start times) comes from the voice's `timing.json`. Scenes never assume a fixed length.
- **The look:**
  - the product's own tokens;
  - a dark radial ground (or the product's own ground), white type, secondary words in grey, spent words darker grey;
  - white UI cards;
  - the success colour only for connected or done, and the alert colour for "out of date" and strike-throughs;
  - the product's font.

  Redraw the real UI faithfully: real labels and real layout.
- **Motion rules (each one fixed a real complaint):**
  - **The camera never stops:** a slow push (2–9% scale over the scene) in every scene, so no frame is still. Objects that have landed float gently.
  - **Animation constants scale with the scene:** `sc = clamp(d / 1.5, 0.6, 1)`, multiplied into the scene's internal timings. The voice decides scene lengths, so a scene may get 1.1 s instead of 1.5.
  - **First content on the first frame** of every scene. Never open a cut on empty ground; even 3 dark frames read as a flicker.
  - **A transition belongs to ONE scene.** If scene A dives into an object, scene B starts on A's last frame (same push, same title) and continues; it does not dive again. Two dives read as a "double zoom".
  - **Fly-throughs:** a linear clock with an ease-IN zoom, the object fading only in its last 25%, dissolving rather than flashing white, and the next content starting the moment it ends.
  - **Counters and typed text use the frame's own time** (quantise `t` to the 60 fps frame before drawing), or the 8 blur sub-frames draw 8 different numbers, which shows as garbled digits. Lay numbers out on their final width so digits never shift.
  - **Montages:** ONE card persists, and its contents swap, the old content fading over 0.12 s as the new one starts. A card that blinks out and back per item reads as a glitch.
  - **Big white elements ease in** (scale and fade over about 0.3 s), never hard-snap.
  - **The reveal:** the Copy button springs back, the address lifts away within about 0.5 s, and the name scales down from a blurred 1.7× onto the spoken word. The subtitle is the spoken line.
  - **A cursor with a coloured name tag** ("You") does the clicks: it glides in, rests, and presses 85 ms before the release.
- **Frames first:** render stills at 8–16 key moments, tile them with time labels (OpenCV `putText`), look at them yourself, and show the owner if they are around.

---

## 8. The music

1. **Generate 3 takes** of one prompt that describes SOUND and never names artists. The prompt that worked:
   > Minimal, warm deep-house instrumental at 120 BPM in A minor, soft four-on-the-floor kick, claps on two and four, quiet off-beat open hi-hats, a rounded sub bass following a four-chord loop, mellow filtered chords, dark rolled-off top end, calm and confident tech-launch mood. Steady groove from the first bar, no vocals, no intro, no fade-out, no breakdown.

   ```bash
   echo '{"house": "<prompt>"}' > prompt.json
   BPM=120 python $S/gen_music.py prompt.json 3 gen   # Gemini API with $GEMINI_API_KEY (or the treg CLI); decodes the base64 to gen/house_<k>.wav
   ```
2. **Measure each take:** its tempo, the tempo's steadiness in 5 s windows, its first downbeat (`bar1`) and its root note. Pick the steadiest groove.
3. **Split stems** with Demucs htdemucs (`drums`, `bass`, `other`; drop `vocals`).
4. **Place the music** from the take's full groove (past any intro of its own) so a bar line lands on the drop. If the film is longer than the take, repeat an 8-bar phrase on bar lines with 15 ms crossfades.
5. **The layered arrangement** (Skale style; stems are switched by gain events on the beat grid):
   - **Frame 1:** bass and chords play. In the voice-over version, light drums at −6 dB start at about 0.6 s, so the hook already has energy.
   - **Two beats before the drop:** the drums leave (on "Introducing").
   - **0.25 s before the drop:** all music dips to −30 dB, a short hole while the voice continues.
   - **The drop (the click release on the name):** the full drums.
   - **The turn:** one beat of stop (drums out, bass −24 dB) under the voice, then everything back on the bar line.
   - **The claim:** drums to −14 dB.
   - **0.65 s before the end card:** drums out. One low thud lands as the name is said, the chord rings out through a long reverb, and the music fades with the card.
   - **Music-only version:** the same, except the drums first arrive on the drop.
6. **The bed sits 9 dB under the voice's active level**, set once and never ducked. Arrange with layers instead of ducking.

---

## 9. Sound design (all synthesized: no samples, no bells, no dings)

| Cue | Recipe | Where |
|-----|--------|-------|
| Click "thock" | A 35 ms pitched body tuned to 2× the music's root (re-tune after a varispeed), a 1.5–6.5 kHz noise transient (2 ms decay) and a 92 Hz thump; no ring | Every click, loudest on the drop's Copy release |
| Typing | Random band-passed noise ticks, about 14 per second | Text typing in |
| Whoosh | Band-swept filtered noise, 0.35–0.46 s | Camera moves; ONE per fly-through |
| Thud | A low pitched drop plus low-passed noise | Objects landing; the re-drop; the end card |
| Knock | A short soft body | Cards and files landing |
| Counter | A stream of ticks while digits roll | Numbers counting up |
| Marker squeak | A 3.5 → 1.5 kHz chirp with a little noise grit, 0.06–0.11 s | Strike-throughs, stamps |
| Stream / swell | A dense tick bed; a rising swell into a cut | Many items appearing; a squeeze or transition |

Every cue sits on its picture event, and so on its word. In a voice-over film, effects are 3–8% of total energy; in a music-led hype cut, 10–20%.

---

## 10. Mastering

- Make two mixes: **voice-over** and **music-only**, on the same picture.
- Run a two-pass `loudnorm` to **−14 LUFS integrated**, then a limiter at 4× oversampling. The **true peak must be ≤ −1 dBTP measured AFTER the AAC encode**; if it isn't, re-master 1 dB lower.
- A voice-over mix is peaky. Pre-limit its peaks just enough that the loudness gain stays linear, or `loudnorm` falls back to dynamic mode and lands about 1 dB short.
- Mux: H.264 picture plus AAC audio, `+faststart`.

---

## 11. Quality checks (run all of them before delivering)

1. **Single-frame pops and flickers** (OpenCV, 320×180 grey, frame-to-frame mean absolute difference):
   - a pop is a frame whose change exceeds 4× the median of the 12 frames around it (and 1.5 absolute), away from a planned cut (±1.5 frames);
   - a flicker is a big change, almost none, then a big change again;
   - a blank is a uniform frame between two busy ones.

   Look at every suspect frame by frame (tile 6 consecutive frames). Designed snaps (a question swapping in, a card dropping) are fine; anything else is a bug.
2. **Freezes:** report any stretch over 0.25 s where the picture barely moves (mean difference < 0.08 on 160×90 grey), plus the share of barely-moving frames. About 5% is healthy, and no stretch over 0.25 s is allowed.
3. **Empty cuts:** for each scene start, count the frames before any content appears. The target is 0. A light window ground (like a chat app) fools a "dark frame" test, so check by eye.
4. **The voice track:** list every silence over 0.3 s inside the speech. Expect only natural sentence breaths, none over about 0.5 s, and none inside a sentence.
5. **Words:** run Whisper on the FINAL mix. Every script word must be there, in order, with no murmur.
6. **Loudness:** −14.0 LUFS and true peak ≤ −1 dBTP on both deliverables.
7. **A contact sheet** of the moments that changed since the last round, looked at before delivering.

The pop detector (`$S/analysis/pops.py film.mp4 <cut times>`; it also counts empty frames after each cut):
```python
import sys, cv2, numpy as np
cap = cv2.VideoCapture(sys.argv[1]); fps = cap.get(cv2.CAP_PROP_FPS); cuts = [float(c) for c in sys.argv[2].split(',')] if len(sys.argv) > 2 else []
d, sd, prev = [], [], None
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32); sd.append(g.std())
    if prev is not None: d.append(float(np.abs(g - prev).mean()))
    prev = g
d = np.array(d); near = lambda i: any(abs((i + 1) / fps - c) <= 1.5 / fps for c in cuts)
for i in range(len(d)):
    nb = np.concatenate([d[max(0, i - 6):i], d[i + 1:i + 7]]); med = np.median(nb)
    if d[i] > max(4 * med, 1.5) and not near(i): print(f'{(i + 1) / fps:7.3f} s pop {d[i]:.2f} (neighbours {med:.2f})')
for i in range(1, len(d) - 1):
    if d[i - 1] > 2 and d[i + 1] > 2 and d[i] < .35 * min(d[i - 1], d[i + 1]) and not near(i - 1) and not near(i + 1): print(f'{(i + 1) / fps:7.3f} s flicker')
for i in range(1, len(sd) - 1):
    if sd[i] < 2 and sd[i - 1] > 6 and sd[i + 1] > 6 and not near(i - 1): print(f'{i / fps:7.3f} s blank')
```

---

## 12. Deliverables and report

- `final/<name>-vo.mp4` (voice-over) and `final/<name>.mp4` (music only), 1080p60.
- **A thumbnail** (1920×1080 plus a 1280×720 copy), designed rather than a random frame: the product ground, the name, the key object.
- **A Discord/social copy** under 10 MB. Discord previews the FIRST frame, so the copy opens on the thumbnail for 0.5 s (with the sound delayed to match) and carries the thumbnail as cover art. Encode at the bitrate that lands about 9.3 MB.
- **A README** next to the film with:
  - what changed in this round and why (the owner's words, then each cause);
  - the claim-to-source map;
  - the chosen voice take and settings, the candidates, and the money spent;
  - the measurements from section 11;
  - exact rebuild commands (voice timeline → render → score both mixes → master both → Discord copies).
- **Report to the owner:**
  - what you changed and what caused each problem;
  - anything you added to the script, and why;
  - the measurements;
  - where the files are;
  - that nothing is posted, and that only automated checks have "heard" it.

  Send the voice-over version first.

---

## 13. Mistakes already made (don't repeat them)

| What the owner saw or heard | Cause | Fix |
|---|---|---|
| A voice that sounded fake, with dead air between lines | TTS generated line by line and placed on scene times | One TTS request for the whole script; the picture follows the voice |
| "It says a question, then awkwardly waits, then another" | The list was written as separate questions, and pauses were stretched | The list as one comma sentence; never add pauses |
| A hesitation in the voice | "..." in the script | No ellipses |
| Long waits around "Introducing" and the name ("should flow like a presentation") | Pauses stretched up to 1.2 s to put musical events on bar lines | Fit the MUSIC to the voice (varispeed ≤2.5%); add a spoken phrase where the picture needs time |
| Statements read as questions | Delivery tags like "[energetic presenter]" | No tags; reject takes whose transcript shows a stray "?" |
| A murmur ("mmm") between sentences | An engine artefact | Reject the take (muting leaves a hole) |
| Animation keyed to the wrong word | Whisper drifting about 1 s on a long read | Per-piece transcription at real silences |
| A double zoom | A dive split across two scenes | One scene owns the transition; the next starts on its last frame |
| Garbled numbers | Each motion-blur sub-frame drew a different counter value | Quantise counter and typing time to the frame; final-width layout |
| Cards blinking out and back | The card re-created per item | One persistent card; swap its contents |
| A flicker at a cut | 3–6 empty frames before content appeared | Content on frame 1 of every scene |
| "Frozen frames" | Scenes slowed or held for reading time | The camera always moves; never slow-mo |
| "Doesn't fit us" | The reference agency's colours | The product's own tokens |
| A "ding" on clicks | Bell-like click sounds | A tuned synthesized thock, no ring |

---

## 14. Final checklist

- [ ] Claims checked against the product's code; sample data tagged; persona-correct copy.
- [ ] The script: one paragraph, no "...", lists as comma sentences, every beat has words, on-screen text = spoken words.
- [ ] 5 takes generated; the picked take has every word, no fillers, no stray "?", no silence over 0.5 s, and a landed ending.
- [ ] The voice is laid as one piece; no pause added or stretched; no time-stretch on the voice.
- [ ] The drop is on the product name; the music is fitted to the voice (bar lines inside breaths); the bed is 9 dB under, never ducked.
- [ ] The product's colours and font; the camera always moving; content on every scene's first frame; no double transitions.
- [ ] Counters and typing quantised to the frame; one persistent montage card.
- [ ] QA: pops reviewed, no freeze stretch, no empty cuts, voice silences OK, every word in the final mix, −14 LUFS / ≤ −1 dBTP.
- [ ] Both versions, thumbnail, Discord copies, README with rebuild commands.
- [ ] Nothing posted. The owner told exactly what changed and where the files are.
