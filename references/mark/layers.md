# Layer mode in score.py, and what the first real film taught

Paths: `S=~/.claude/skills/sein-is-goated-videos/scripts`, `A=~/.claude/skills/sein-is-goated-videos/assets`.

## How to drive it
1. **Music:** generate takes with the `house` (VO bed, 120 BPM), `tresillo` (music-only, 80 BPM) or `lofi` (VO bed for a voice product, 90 BPM) prompts:

   ```
   python3 -c "import json; p = json.load(open('$A/prompts.json')); json.dump({'house': p['house']}, open('house_prompt.json', 'w'))"
   BPM=120 python $S/gen_music.py house_prompt.json 3 gen
   ```

   `gen_music.py` runs every prompt in the file it is given, so give it a one-entry file.
2. **Stems:** `bash $S/stems.sh gen/house_2.wav stems` writes Demucs drums, bass, other and vocals into `stems/house_2/`. It needs a Python with demucs; see the script's header.
3. **Style:** copy `$A/styles/house.json` (or `tresillo`/`lofi`). Set `take`, `bar1`, `root` and `stems`. The scorer takes the stems from the take's **full groove** (past any intro of its own) and puts one of its bar lines on the drop.
4. **The film module:** put the `drop` scene on the **action** (a click's release, the logo snap). Script extra layer moves in `LAYERS`. `when` is seconds or `(scene, u)`; the layer is `drums`, `bass`, `other` or `all`; `None` means off.

   ```python
   LAYERS = [((intro, 0), 'drums', None, .01),        # the stop on "Introducing"
             ((intro, .12), 'bass', 0, .003),          # (start bass muted in the style: "start": {"bass": null})
             ((system, 0), 'drums', 0, .003),          # full beat on the first product object
             ((proof, 0), 'drums', None, .05), ((proof, .9), 'drums', 0, .003)]   # drumless proof line
   AUTO_CUES = dict(low_end=True)                      # the default in layer mode: no riser/boom, one low hit on the end card
   ```

   Automatic moves:
   - bass and other from frame 1, drums off;
   - drums on at the drop;
   - `pre_silence` seconds of −30 dB before the drop;
   - drums at `claim_drums_db` (−14) on the claim card;
   - drums off 0.65 s before the end card;
   - a fade of up to 1.5 s.
5. **Voice-over:** set `"vo": "vo.wav"`, `"vo_at": 0.3` and `"vo_db": -9`. The bed level is set once from the voice's active level, never ducked. `STEMS=1` writes `_music`, `_sfx` and `_vo` stems next to the mix for checking.
6. **Check:**
   - `measure.py film.mp4 <drop_s> 0.5`: aim for level +4 to +8 dB and sub +6 to +14 (the bass is already in, so the sub jump is small by design).
   - Read the timeline page: bass lines from frame 1, a dark top, the black `pre_silence` column, drum columns from the drop's bar line, a thinner top under the claim, no columns after `end − 0.65`.

Tested 2026-11-29 on the example film with the night take, which has a 12 s intro of its own:
- drop +5.1 dB / sub +6.0;
- pre-silence 33 dB under the groove;
- hats −11.6 dB on the claim;
- the bed at exactly −9.0 dB under a `say` voice;
- the master at −14.2 LUFS / −3.1 dBTP;
- Leo mode unchanged: the same output to 6e-8.

## History of the first voice-over film (an AI-connector launch for a data product, takes 1-5)

**Real use (2026-11-29, the first voice-over film, in Mark's style):**
- The take was house_2 (warm deep house, 120 BPM; its harmony stem is quiet, so the intro is mostly bass).
- `FXG=2` put the effects at 3% of the energy, front-loaded and clearly visible on the timeline. 5% needed effects as loud as the kick.
- Measured drop: music-only +7.2 dB / sub +8.1; voice-over +11.5 / +8.8, since it comes after the stop on "Introducing".
- Gemini 3.8 Flash TTS (voice Charon) cost about $0.002 a line. The lines are placed by scene time and checked with Whisper.
  - Fix overlaps with `atempo` (pitch kept) and by shortening pauses inside a line.
  - Read adjacent lines together: "Introducing… it lives in your sidebar" had to go.

**What the owner rejected, and the fix (take 3 of that film, 2026-11-29). Apply all of it by default:**
- **A voice generated line by line sounds fake**, and lines placed on scene times leave dead air between them ("it says a question, then awkwardly waits, then says another"). Generate the WHOLE script as ONE TTS request, so its sentences connect with natural breaths. Cut it only in its own silences between sentences, and let the **picture follow the voice**: each scene starts about 0.3 s before its line, and every landing (cubes, docks, counters, strikes, list items) keys on its spoken word, using Whisper word times. Only the pauses at sentence ends may be stretched, by at most about 1 s, to put the drop, the re-drop and the end card on bar lines. Spread the bar-line slack over several pauses ("water-filling"), never one long gap. Write a list as one flowing sentence ("who…, which…, how…, and which…"), not as separate questions. Never speed up TTS with `atempo`. (That engine is not included; take 4 replaced it.)
- **Take 4 superseded the pause-stretching above (2026-11-29): NEVER add or stretch a pause.** The owner heard 1 s waits around "Introducing" and the product's name as "weird cuts": it must flow "like a presentation", direct and energetic. Lay the take as ONE piece with one offset (`$S/vo_fit.py`), and fit the MUSIC to it instead:
  - put a bar line on the drop word;
  - resample (varispeed, max ±2.5 %, no stretch artefacts; retune the click root) so bar lines fall inside the narrator's breaths before the re-drop, the claim and the end card;
  - cut those scenes on the bar lines.
  - Script rules: no "...", because the engine hesitates on it. Where the picture needs more time than the read gives, add a spoken phrase that carries it, not a pause. Animations take their length from the scene (scale constants by `d/1.5`).
  - Fish S2.1 delivery tags ("[energetic presenter]") turned lists into separate questions, so use no tags; temperature 0.6, speed 1.0. Make about 5 takes and reject any with a question-like rise or a silence over 0.5 s.
  - Check that no cut opens on empty ground: the first content must be on the scene's first frame.
- **Take 5 (2026-11-29): the ElevenLabs voice "Courtney", a voice that worked (`xd8j2LFPw16XKmJ5qeBK`, eleven_v3, stability 0.5), take e4 of 10.** It left only 0.13 s before the product's name, so no bar line fit in that breath: the end card now cuts 62 ms into the name (the fit's 80 ms on-the-word tier), and the end card's name rises on the spoken word instead of a fixed time after the cut. Music x0.9815. The fitter written for that film became this skill's `$S/vo_fit.py` (it reproduces takes 4 and 5 exactly).
- **Realistic voices:** Gemini Flash TTS is not good enough. Use ElevenLabs if you have your own key; otherwise Fish Audio S2.1 Pro (~$0.01 a take) through `$S/tts_takes.py` with your own Fish key, or the treg CLI if installed. MiniMax Speech 2.8 HD (~$0.06 a take) also worked, but the scripts don't call it. Make 4–6 candidates and let the owner pick by ear.
- **House colours beat the study's colours.** Mark's cream and coral read as Claude's brand, not the product's. Use the product's own colours, from its theme tokens and earlier videos. For the first voice-over film that meant the near-black `dark()` ground, white type with grey for the lesser words, and white UI cards, with the success green only for connected and done, and the app's alert red for strikes and "out of date".
- **Glitches the owner saw, and their causes:**
  - A "double" zoom: one scene ended by diving into a cube, and the next started un-zoomed and dived again. A transition belongs to ONE scene, and the next scene starts on the previous last frame (same push, same title).
  - A dive that zooms in 5 frames and then shows an empty ground for 0.4 s. Use a linear clock with an ease-IN zoom, fade the object out only in the last 25%, and start the next content the moment it ends.
  - Garbled rolling numbers: the 8 motion-blur sub-frames each drew a different number. Counters and typed text use the frame's own time (quantise `u` to the 60 fps frame before drawing them). Lay them out on their final width so digits never shift.
  - A card that blinked out and back on every montage item. Keep one card and swap its contents, with the old content fading 0.12 s while the new one starts.
  - Check with `$S/analysis/pops.py film.mp4 <cut times>`. It flags single-frame pops, one-frame flickers and blank frames away from planned cuts; take 2 had about 20 suspects.
