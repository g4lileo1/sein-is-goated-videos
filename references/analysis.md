# Analysis kit: how to "see" sound and check a film

All scripts are in `scripts/analysis/`. Run them with the project's venv (`numpy scipy opencv-python`).

| Script | Use | Output |
|---|---|---|
| `av_analyze.py video.mp4 outdir name` | full audio + picture analysis of any video (yours or a reference) | `name.json` (BS.1770 loudness, 5 bands, tempo comb, Krumhansl key, transients with labels, whooshes, dropouts, cuts, visual events, sync stats) + **timeline pages** `name_tl_*.jpg` + contact sheets `name_cs_*.jpg` |
| `measure.py film.mp4 drop_s gap_s` | the release check | integrated LUFS, LRA, true peak, the drop's level and sub jump, side/mid |
| `frozen.py film.mp4 .03` | find frozen stretches | % of frames that barely move; every still run longer than 0.25 s; motion per second |
| `separate.py video outdir name` | REPET-SIM: repeating music vs non-repeating effects | `_music.wav`, `_sfx.wav`, effects share (accurate to about ±2 points) |
| `music_profile.py an.json music.wav sfx.wav out.json` | how the music is built | chord per bar, bass notes, pump depth, confident-effect fingerprints (16-step drum grids are noisy; don't trust them) |
| `tag_sounds.py outdir name mix [music sfx an.json]` | name sound families with Google YAMNet (AudioSet, 521 classes) | top tags for the track, per 0.24 s, per transient |

## Reading a timeline page (the best "ear")
Each row covers 8 s, two rows per page:
- **Frame strip:** a frame every 0.5 s.
- **Log-frequency spectrogram:** 30 Hz–16 kHz, bright = loud.
  - Vertical columns = drums or transients.
  - Curved streaks at 40–150 Hz = 808 glides.
  - Horizontal lines = pads, bass notes.
  - A dark top = filtered.
  - A black column = silence.
- **Markers:**
  - Red lines: cuts. Orange ticks: visual changes.
  - Beat ticks: white ones are bar lines.
  - **Hits lane:** coloured by type; a thick marker is off the beat, so likely a designed effect.
  - Cyan bar: whoosh or riser.
- **Lanes:** a loudness lane (momentary white, short-term yellow) and band lanes (sub, bass, low-mid, high, air).

What a good Leo-style film looks like on it:
- The first seconds are dark on top and have no sub, apart from a frame-1 boom.
- A riser line climbs into a black gap.
- At the reveal cut everything lights up: sub streaks, hat columns.
- Hits sit on the cursor's clicks.
- A short black gap comes before the claim card.
- On the end card the columns stop and the horizontal lines ring out.

## Calibrate any "ear" before trusting it
Render a film whose truth you know (the cue sheet times and the true music and effect stems from your own mix), then score the tool:
- **Detector:** found 90% of true sound moments within 0.1 s, but 63% of what it finds is music. Use the separator to mark confident effects: 80–100% precise.
- **YAMNet:** on true foley it heard Ding / Glass / Clink; on music, Electronic / Synthesizer. That's good for sound families, not exact onsets (it hears 0.975 s windows).
- **Gemini video understanding: failed.** Wrong tempo and genre, ±0.25 s timing, about 40% of effects missed, invented effects, wrong section lists. Use it only for broad descriptions, if at all.

**YAMNet setup:**
```
python3 -m venv .venv-tags
.venv-tags/bin/pip install "ai-edge-litert==1.3.0" numpy scipy
```
Version 2.x is broken on Python 3.9 macOS wheels. The model and class map are bundled in `analysis/models/`.

## Studying a new reference video
1. **Download.**
   - Many tweets carry one video each; collect the thread's tweet ids with the browser first.
   - Download with `yt-dlp -f "bv*+ba/b" --merge-output-format mp4`.
   - Put downloads in their own folder.
2. **Run `av_analyze.py`** on each, then `separate.py` and `tag_sounds.py`.
3. **Read the timeline pages yourself:** find the drop (when sub and drums enter), the intro devices, the stops, the ending.
4. **Measure the drop** with a window before the gap and 2 s after.
5. **Picture side:**
   - Burned-in section bars or editor timelines under the picture often label sections (Hook, Introduction, Showcase, Outro…).
   - Where the bar's playhead changes speed marks a section boundary.
   - Parallel subagents reading 10–30 fps frames work well for shot lists.
