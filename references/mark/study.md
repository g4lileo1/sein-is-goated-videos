# The Mark variant: story-led films arranged in layers (Mark Vassilevskiy / Skale)

From a study of 16 of his films (2026-11-29):
- Replit, Instantly, Baseten, Aside, Conduit, Wayframe, Polymarket, Google AI Studio, MagicPath, T:0, Perplexity, Wave, Basedash, TypeSafe;
- his showreel;
- two cuts of the same film (Replit, Google).

Each film's breakdown is in `breakdowns/`, with the same seven headings as Leo's. The full report, the audio and visual briefs and the raw measurement tables are not included; this file and the breakdowns carry their findings. The study's working files that the breakdowns cite (`v/`, `an/`, `pic/`, `prof/`, `vo/`, `scratch/` and their scripts) are not included either.

## When to use it instead of Leo's formula
| use Leo (the default) | use Mark |
|---|---|
| a short hype cut, 15–25 s | an explainer a buyer has to understand, 30–70 s |
| the drop on "introducing" is the event | a voice-over carries the story, or one object morphs through the whole film |
| dark, loud (−12 LUFS), about 15 effects per minute | readable, calm; effects front-loaded (about 8 per minute) |

Same client, Polymarket:
- **Leo:** 36 s, 130 BPM, a riser into "IS LIVE", a drop at 10.5 s (+5.7 dB, sub +29), word slams in brand blue.
- **Mark:** 30 s, a female voice-over, no drop, a dark match-night world with halftone players and live stats, small captions, −23.8 LUFS.

## The formula, music-only film
1. **Open (0–1.6 s, up to 3.6 s):** the logo builds, or the product's output (a carousel of finished examples, one per beat), or one bold line.
   - Sound: the pad and **bass already playing**, a 50 ms hi-tick per cut. A frame-1 boom is optional (Wayframe).
2. **Promise or problem (to 4–13 s):** 1–3 short lines; the problem shown as objects.
   - Sound: a designed effect per arriving object (a sub thump per icon, a squeak per scribble, an airy sound per build step). **The drums are held back.**
3. **The pivot: the drop on an action.** The drums arrive on the release of a click, the logo snapping into its final shape, the logo's exit, the first typed character, or the cut into the problem. Not on the word "introducing", which, when shown, is a giant cropped type flash before the drop.
   - Optional near-silence before it (0.35 s at about −35 dB) while the logo snaps, plus a one-beat 808 fill.
   - Measured: +5.2 dB level, sub +13.6 (median of 11 films; Leo +7.9 / +13.9 on the same window).
4. **Features:**
   - each one = a title card, then the UI doing it, one object carried through;
   - cuts follow the picture, not the beat;
   - no effects; the groove carries the body;
   - one **mid-film stop (0.7 s) and re-drop** on the second-half title.
5. **Claim:** the beat thins (drums −14 to −20 dB).
6. **End:** **the drums leave 0.65 s before the logo**, one low hit as the name resolves, the URL types or scrambles in, and a **fade of 1.2–2.4 s**. Leo ends on a hard stop or a ringing chord.

Chapters from his own breakdown video: **Intro 22% · Features 33% · Use cases 33% · Outro 12%.**

## The formula, voice-over film
- **Script:**
  - a problem in 3–5 lines (or a credential);
  - "Introducing X";
  - one overview line;
  - 3 named features;
  - one proof number;
  - a summary;
  - the CTA and URL.
- **Rate:** about 3 words/s (2.2–3.6), with 0.8 s gaps. A 45 s film holds about 120 words.
- **The stop on "Introducing":** the kick under the problem, a 16th roll in the last voice gap, **the drums cut on the word**, the bass back one beat later, and the **full beat on the first product object** (Baseten: 7 s later). The proof line sits in a 2–4 bar drumless breakdown; the beat returns on the next key word.
- **No ducking.** A dark bed (95% of its energy under 800 Hz) about 9 dB under the voice. Measured in his films: the music is only +0.2 to +1.7 dB louder in the gaps. All dynamics come from layers entering and leaving.
- **Picture against the voice:** cut 0.3 s before each line; keywords on screen within ±0.2 s of the word, as karaoke captions or huge lowercase cropped type. In talking-head shots, end each shot on the sentence's last syllable.
- **Who speaks:**
  - The owner's own voice is best: his founder films use the founders' audio.
  - A paid TTS only with a yes.
  - macOS `say` is for timing drafts only.
- **A product whose output is sound** (Google TTS): the product's voices are the lead instrument. Use one line in three takes, drums muted for the comparison, and quiet clicks on presses about 20 dB under the voice.

## Picture system
- **Morph continuity instead of cuts:**
  - a button presses (−11% in 2 frames, hold 3), overshoots +7%, then zooms through into the next world;
  - a prompt bar shrinks into its send button, which floats as an orb;
  - a logo folds into the search bar;
  - a problem grid squeezes into a bar that becomes the reveal background;
  - the reverse genie: a window warps out of a dock icon in 11 frames.
- **Light backgrounds** (cream `#F4F2EE`, grey `#E9E9E9`) in about half his films (6 of 13; Leo 1 of 11). Dark only for "worlds" (night, space, match).
- **One accent colour with meaning:** one red phrase per line that settles to black after 0.3–0.8 s; pink for the old way, green for the product.
- **Type:**
  - mostly 45–100 px caps at 1080p, sentence case, grotesk;
  - **giant cropped type as punctuation**: 0.4 s at 650–870 px cap, bleeding off both edges, then a hard cut to the normal line.
- **Card snap with no overshoot:** start about 180% wide; 50% of the travel in 3 frames, 90% in 9–13, settled by 26.
- **Named cursors** with name pills ("James", "Chloe"; "Agent" for an AI). They drag the product name's words in, inside rotated dashed selection boxes.
- **Scribbles:** brand-colour marker strokes (underline, X, loop), 0.1–0.2 s each, each with a short squeak (3.5→1.5 kHz chirp, 0.1 s).
- **UI that runs itself:** numbers tick, lists fill 0.2 s apart, wireframes fill into real screens.
- **Bookend:** the same giant-logo pull-back opens and closes (5.3× in 1.2 s, expo-out); the URL scrambles in over 0.8 s.
- **Motion:** the camera keeps travelling inside a shot (median 1.2 px/frame at 1080p, twice Leo's). The median shot is 2.5 s.

## Short cuts and reels
- **A short cut reuses the long film's music untouched from 0:00.** Slide the long film's best moment by a whole number of bars so it lands on the drop (Replit: +16 bars). Chain demo stretches in story order and end on an action.
- **Longer cuts add whole bars of the same loop** in the middle.
- **Reels:** several films at once in a grid, over the strongest film's score unedited, with 3 of 4 panes changing on its drop.

## Don't copy
- **His masters:** −10 to −27 LUFS, three over 0 dBTP. This skill's masters stay at −14 LUFS and ≤ −1 dBTP.
- **Audio cut off on the last frame.**
- **Silent posts.**
