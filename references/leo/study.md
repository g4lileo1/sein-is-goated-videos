# The study: ten "best works" of Leo's agency (+ the thread's intro montage)

Source thread: https://x.com/leomeethewoo/status/2119424559996895655 (2026-11-08). The raw study (`src/` videos, `an/` timeline pages and json, `sep/`, `tags/`, `prof/`) is not included; file names below like `an/v01_tl_1.jpg` refer to it. To rebuild it, download the thread and run the kit (`../analysis.md`).

How it was studied:
- Measured with `$S/analysis/`.
- Read as spectrogram timeline pages.
- Picture side by four subagents at 10–30 fps. Their per-video breakdowns are in `breakdowns/v00.md`–`v10.md`; read one when you want that film's shot list, sound-landing moments and craft lessons.

"Ours" in this file means the first in-house film (a feature announcement with a looped soundtrack). It is the counter-example the formula fixed.

Contents:
1. The verdict
2. The formula, with the numbers (the first second · intro · THE DROP table · groove: tempo, pump, harmony, loudness · punctuation · endings · effects · mix)
3. Per-video audio notes
4. How the picture is built (section maps of all 11 films; picture lessons)
5. The first in-house film against the formula
6. → see `../engine-audio.md`
7. Method, calibration and limits

---
| # | Film | Length |
|---|---|---|
| v00 | Thread intro (montage of their work) | 14.6 s |
| v01 | Fomo, replay share cards | 22.2 s |
| v02 | EthenaPay, Earn + | 48.3 s |
| v03 | Based | 70.7 s |
| v04 | Polymarket, Perps Competition | 36.0 s |
| v05 | Cero, Launch | 34.9 s |
| v06 | Trust Wallet, Meme Trading | 20.2 s |
| v07 | JTX, Launch | 34.4 s |
| v08 | Fomo, Web Discovery | 33.1 s |
| v09 | Axiom, BNB V2 | 40.1 s |
| v10 | HIFI, Push To Card Payouts | 48.1 s |

Every audio claim below is **measured** or **read from the spectrogram**, never guessed. The method and its calibration are in section 7. The one-line verdict on the first in-house film is in section 5.

---

## 1. The verdict

Their soundtrack is **an arrangement cut to the picture**, not a loop laid under it. Nine of the ten product videos hold the beat back through a sparse intro and **drop the full beat on the reveal cut**. At that moment the level jumps by about **+7 dB (median)** and the sub-bass by **+12 to +29 dB**. They then run a loud groove under the demo, use silence and stops as punctuation, and end by cutting the drums on the last line and letting one chord ring under the logo, or by stopping dead.

Sound effects carry **4–27% of the energy**. They are mostly synthetic and tonal, they sit where the music is sparse, and they are blended into the music once the groove is running.

Our film does none of that structural work. The same two-bar loop plays from frame 1 to the end card at a flat level, and its hi-hats bury our desk sounds.

## 2. The formula, with the numbers

### 2.1 The first second
- Sound starts within 0.05–0.46 s in every video. There is never a silent lead-in.
- Two videos open on a **sub boom on frame 1**, under the first title card: Fomo replay cards and Trust Wallet.

### 2.2 The intro: no full beat yet (1 to 10.5 s)

What happens in the intro:

| Device | Where |
|---|---|
| **Pad or drone, top end filtered off** | Thread intro (warm bass chord, highs closed until 3.6 s); Fomo replay cards (0–2.45 s); Fomo web discovery (0–7 s); Axiom (1 s chord under "Introducing"); Polymarket (3.5–10.5 s under the text cards) |
| **Filter-open build** (highs rise steadily into the reveal) | EthenaPay: 6 s from near silence (−38 LUFS momentary) to the reveal; highs +13.5 dB at the drop |
| **Tonal riser** (a harmonic stack sweeping up) | Polymarket: 1.4 to 2.9 s, landing on "IS LIVE" |
| **Stutter gating** (music in short bursts with dead silence between, one burst per text card) | Based: 14 measured gaps of 0.09–0.24 s; a stab on every card ("introducing", "Based", "V3", "See what moves the market") |
| **UI and typing ticks synced to animated text** | Fomo web discovery (a comb of ticks while "just got" types; ~1 kHz blips on the search UI); Trust Wallet (ticks every ~0.1 s under "is now instant") |
| **Live-action ambience** before the product appears | Cero (street, ball whoosh); JTX (keyboard and watch) |
| **Whooshes on camera moves** | All of them; 6–46 per video, 10 median (ours: 3) |

### 2.3 THE DROP, on the reveal cut

| Video | Drop at | % in | Level | Sub 30–90 Hz | Highs 6–16 kHz | What is on screen |
|---|---|---|---|---|---|---|
| Fomo replay cards | 8.85 s | 40% | +7.0 dB | +12.5 | +16.1 | the 3D fomo card flies in (stage 1: hats enter at 2.45 s on the green dot) |
| EthenaPay | 5.95 s | 12% | +1.2 | −0.9 | +13.5 | "Your dollars" reveal, end of the 6 s filter-open build |
| Based | 8.5 s | 12% | +8.3 | +12.3 | +10.1 | groove after the stutter-gated title cards |
| Polymarket | 10.5 s | 29% | +5.7 | **+28.9** | +3.1 | the product demo starts |
| Cero | 2.2 s | 6% | +2.9 | +6.6 | 0.0 | cut from street footage to the app |
| Trust Wallet | 5.2 s | 26% | **+10.1** | +18.8 | +3.0 | cut to the app after "Meme trading is now instant" |
| JTX | 1.0 s | 3% | **+11.8** | +22.5 | +0.7 | beat after a short pad |
| Fomo web discovery | 7.0 s | 21% | +3.8 | +12.6 | −2.7 | cut to the coins reveal |
| Axiom | 1.05 s | 3% | +9.0 | +20.7 | +7.6 | first cut after the "Introducing" chord |
| HIFI | (none) | – | – | – | – | groove from 0.1 s; it uses a hard stop instead (2.5) |
| **Ours** | **(none)** | – | – | – | – | the loop starts on frame 1 and never changes |

The drop always lands **on a cut**, and the cut is the most important visual reveal: the product, the logo, or the first UI. The most common form is the sub-bass entering (median +12.6 dB). Some drops lift the highs instead, as a filter opening: EthenaPay, and Fomo replay cards' first stage.

### 2.4 The groove under the demo

**Tempo**

| Video | BPM |
|---|---|
| Fomo (both), thread intro | 75 (half-time) |
| EthenaPay | 76 |
| Cero | 80 |
| HIFI | 91 |
| Axiom | 100 |
| Trust Wallet | 102 |
| Based | 107 |
| Fomo web discovery | 120 |
| Polymarket | 130 |
| JTX | 134 |

**The bass is an 808 sub with pitch glides.** It shows as the curved streaks on every timeline. It plays on each beat (Based, Axiom, Trust Wallet, Polymarket) or holds and glides to a new note every two bars (Fomo).

**Pumping (side-chain), measured on the sub folded over one beat**

| Video | Pump depth |
|---|---|
| HIFI | 13.0 dB |
| Axiom | 12.9 dB |
| EthenaPay | 9.2 dB |
| Based | 8.3 dB |
| Trust Wallet | 7.0 dB |
| JTX | 5.5 dB |
| Thread intro | 5.4 dB |
| Polymarket | 4.4 dB |
| Fomo replay cards | 4.0 dB |
| Fomo web discovery | 2.1 dB |
| **Ours** | **3.6 dB** |

**Harmony: short loops, mostly minor**

| Video | Loop |
|---|---|
| Based | Dm–B♭–Gm–C (i–VI–iv–VII) |
| EthenaPay | C♯m–A (i–VI) |
| Axiom | Fm–B♭–C (i–iv–V) |
| Fomo web discovery | A♭–Fm–D♭ (I–vi–IV) |
| Fomo replay cards | F♯–C♯–G♯ (IV–I–V, bright major) |
| JTX, Polymarket | a single static minor chord |
| HIFI | modulates upward (F → E♭ → G) for its second half, a classic lift |

**Level**

| Video | Integrated loudness |
|---|---|
| Trust Wallet | −8.5 LUFS |
| Axiom | −9.5 LUFS |
| HIFI | −9.8 LUFS |
| EthenaPay | −11.3 LUFS |
| Polymarket | −12.1 LUFS |
| Based | −12.4 LUFS |
| JTX | −12.5 LUFS |
| Thread intro | −13.2 LUFS |
| Fomo replay cards | −13.9 LUFS |
| Cero | −16.3 LUFS |
| Fomo web discovery | −17.8 LUFS |
| **Ours** | **−16.3 LUFS** |

- Median: **−12.4 LUFS**, about 4 dB louder than ours.
- Several are mastered so hot that X's encode pushes the true peak above 0 dBFS (Trust Wallet +4.1, Based +2.5).

**Text cards cut on the beat.** Polymarket's CTA "START / TRADING / TO ENTER" changes on successive beats.

### 2.5 Punctuation: stops, gaps and breakdowns
- **Hard stop as a section break:** HIFI goes to 0.6 s of complete silence at 15.7 s, then restarts.
- **Breakdown:** JTX pulls the sub out at 15.4 s for a beat.
- **Micro-gaps on cuts:** Based (14 gaps), Polymarket (5 gaps of 0.1–0.16 s).

The silence makes the next hit land harder.

### 2.6 The ending
- **Fomo style** (Fomo replay cards; Fomo web discovery is similar):
  - The drums and 808 **cut on the final tagline cut** ("watch your trades", 18.45 s).
  - **One bass note and chord rings on**, with a soft shimmer swell at 19.8–20.2 s.
  - It fades over about 1.7 s under the "fomo" logo.
  - Fomo web discovery's last 1.6 s are **silent under the logo**.
- **Hard stop:** Based (−31.6 dB/s in the last 3 s), Fomo web discovery (−22.9 dB/s).
- The others ride the groove to the last frame (−4 to −7 dB/s).

### 2.7 Sound effects
- **Energy share**, estimated by the repeating-pattern separator:

  | Video | Effects share |
  |---|---|
  | Trust Wallet | 27% |
  | Fomo replay cards | 19% |
  | Fomo web discovery | 18% |
  | Thread intro | 16% |
  | Cero | 16% |
  | Based | 12% |
  | JTX | 10% |
  | EthenaPay | 9% |
  | Axiom | 7% |
  | Polymarket | 6% |
  | HIFI | 4% |
  | Ours | 13% |

  This share includes anything in the music that does not repeat, so read it as an upper bound.
- **What they are.** YAMNet's tags for the non-repeating sound are mostly "Electronic music / Synthesizer / Dubstep" (musical stabs, risers and fills), plus "Ringtone / Jingle / Glass / Chink, clink / Ding" for UI tones (EthenaPay, Cero, Based). **No organic foley** (desk, paper, hands) was detected in any of their videos.
- **Where they are.** Most effects sit in the **intro**, where the music is sparse: typing ticks, UI blips, whooshes. Once the groove runs they thin out, and many hit **on the beat** so they read as part of the music.

### 2.8 The mix
- **Fomo is very dark and warm.**
  - Spectral centroid ≈ 146 Hz.
  - "Air" above 6 kHz is only 0.05–0.12% of the energy.
  - Most energy is in the 60–250 Hz band (78–80%), not the deep sub.
  - The stereo image is **wide** (side/mid −4.4 to −5.6 dB). Ours is −11.2.
- The other clients are brighter (Based has 6.6% air) and heavier in the sub (JTX 70% sub).

## 3. Per-video audio notes

Each video's timeline pages (`an/vXX_tl_*.jpg`) show what is described here.

### v00 · Thread intro (montage)
- The same track family as Fomo replay cards: C♯ major, 75 BPM.
- 0–3.6 s: a warm sustained bass chord (~100–130 Hz) with the top end closed, and a riser at 2.3–2.8 s.
- At 3.6 s the filter opens: highs jump, 808 glides start on every beat, and a bubbly arpeggiated pluck with delay comes in (the dotted pattern at 3–8 kHz).
- At 13.3 s the top end closes again for the outro.
- −13.2 LUFS.

### v01 · Fomo, replay share cards
- **Sub boom on frame 1**, under the black "Replay trade" card.
- 0–2.45 s: a sparse pad.
- 2.45 s: **hats and arpeggio enter as the green dot appears** (drop stage 1).
- 8.85 s: **full drop** as the 3D fomo card flies in: level +7, sub +12.5, highs +16 dB.
- The groove is 808 glides each beat under an F♯–C♯–G♯ loop. It is warm (centroid 147 Hz) and wide.
- 18.45 s: the drums cut on "watch your trades". One chord rings with a shimmer, then a 1.7 s fade under the logo.

### v02 · EthenaPay, Earn +
- **The build is the hook.** From near silence over 6 s: low plucked bass pulses, a riser, and the **top end opening gradually** under the macro shot of the eye.
- The reveal "Your dollars" lands at 5.95 s.
- Then a dense soundtrack/trance-flavoured groove: C♯m–A, pump 9.2 dB, −11.3 LUFS.
- It has the second-widest loudness range in the set (8.5 LU) because of the build.
- UI tones: YAMNet heard "Ringtone / Glass / Chink, clink".

### v03 · Based
- **A stutter-gated intro.** Each title card gets its own burst of music, cut to silence between cards, with a hit per card.
- The groove arrives at 8.5 s (+8.3 dB): 107 BPM, an 808 on each beat, a **Dm–B♭–Gm–C** loop.
- It has the most whooshes and risers (46) and the brightest top end (6.6% air).
- It is the most dynamic video (LRA 9.7) and ends with a **hard stop**.

### v04 · Polymarket, Perps Competition
- A **tonal riser** climbs 1.4–2.9 s and lands on "IS LIVE".
- Then 7 s without drums under the info cards ("EVERY 2 WEEKS", "Up to 50x", "90 markets").
- **Drop at 10.5 s** as the demo starts. The sub rises by +28.9 dB, the biggest in the set.
- The groove is 130 BPM: an 808 every beat and claps on the 8ths.
- The CTA words change on the beats.
- Five 0.1–0.16 s gaps punctuate the cuts.

### v05 · Cero, Launch
- Live-action opening with street ambience and a ball whoosh.
- **The music enters on the cut to the app** (2.2 s).
- 80 BPM, 808, C♯–F♯.
- The flattest and quietest of theirs (−16.3 LUFS, LRA 1.9). It relies on many small tonal UI hits: tagged "Ringtone / Jingle / Telephone", landing on reveals such as "$1,100,000".

### v06 · Trust Wallet, Meme Trading
- **Sub boom on frame 1** under "Meme trading".
- Tonal sweeps and **typing ticks under "is now instant"**.
- **Drop at 5.2 s** on the cut to the app: +10.1 dB, sub +18.8.
- 102 BPM with a drum-and-bass/dubstep flavour.
- The loudest master (−8.5 LUFS) and the busiest effects (27%).

### v07 · JTX, Launch
- Live-action keyboard and watch, with a pad.
- **The beat drops at 1.0 s** (+11.8 dB): 134 BPM techno/house with a four-on-the-floor kick.
- The heaviest sub (70%) and the narrowest stereo (−17 dB).
- **Breakdown at 15.4 s** (sub out) as a section break.
- Its effects are mostly musical stabs.

### v08 · Fomo, Web Discovery
- **A 7 s ambient intro**: soft pad, ~1 kHz blips on the search UI, a comb of ticks under the typed text, and soft whooshes on the camera moves.
- **Drop at 7.0 s exactly on the cut to the coins reveal**: sub +12.6 dB.
- The groove is 120 BPM. The 808 glides to a new note every two bars (A♭–Fm–D♭).
- Very dark mix. The quietest master (−17.8 LUFS).
- A **hard stop** at 31.5 s, then silence under the logo.

### v09 · Axiom, BNB V2
- One sustained chord under "Introducing".
- **Drop at 1.05 s** on the first cut (+9 dB, sub +20.7).
- 100 BPM trap/dnb feel with an 808 every beat, **the strongest pump (12.9 dB)** and an Fm–B♭–C loop.
- −9.5 LUFS. Effects are only 7%: the music does the work.

### v10 · HIFI, Push To Card Payouts
- **No intro**: the groove starts at 0.1 s under the "breaking news" headlines.
- Dark (centroid 142 Hz). Pump 13 dB. YAMNet heard an Afro/electronic flavour.
- **A 0.6 s hard stop at 15.7 s** as a section break.
- **Modulates up** for the second half.
- Effects only 4%.

## 4. How the picture is built (sections)

Full per-video breakdowns are in `breakdowns/vXX.md`: section maps, shot lists, sound-landing moments, pacing, the visual system and craft lessons. Four subagents wrote them from frames at 10–30 fps. Most of the videos carry the agency's own **section bar** under the picture, and the times were read from where its playhead changes speed.

| Video | Sections (as labelled on screen, in seconds) | Shots, average |
|---|---|---|
| v00 Thread intro | a 2×2 montage of four looping clips, no labels; sound = v01's track from 5.23 s | about 1.5 s per tile shot |
| v01 Fomo replay cards | Feature 0–4.9 · Hook 4.9–11.0 · Introduction 11.0–13.7 · Showcase 13.7–18.5 · Outro 18.5–22.2 | 11, 2.0 s |
| v02 EthenaPay Earn+ | Hook 0–5.9 · Context 5.9–11.3 · Upgrade 11.3–15.7 · Feature 15.7–21.8 · Product 21.8–31.0 · Benefits 31.0–41.8 · Outro 41.8–48.3 | 22, 2.2 s |
| v03 Based | Hook 0–4.0 · Introduction 4.0–8.7 · Feature 1–5 8.7–64.6 · Summary 64.6–67.8 · Outro 67.8–70.7 | 33, 2.1 s |
| v04 Polymarket | Hook 0–4.9 · Product intro 4.9–14.4 · Product demo 14.4–20.9 · Rewards 20.9–31.8 · Outro 31.8–33.2 · End 33.2–36.0 | 27, 1.3 s |
| v05 Cero | Hook 0–4.3 · Trigger #1 4.3–9.2 · Result #1 9.2–12.5 · Switch 12.5–13.7 · Trigger #2 13.7–22.6 · Result #2 22.6–32.3 · Outro 32.3–34.9 | 30, 1.2 s |
| v06 Trust Wallet | Feature Introduction 0–5.2 · How it works 5.2–15.7 · Outro 15.7–20.1 | 15, 1.3 s |
| v07 JTX | Hook 0–1.0 · Intro 1.0–9.1 · Feature #1–#5 9.1–31.1 · Outro 31.1–34.3 | 30, 1.1 s |
| v08 Fomo web discovery | Hook 0–6.0 · Feature reveal 6.0–11.0 · Core benefit 11.0–18.0 · Product demo 18.0–27.9 · Call to action 27.9–33.1 | 13, 2.5 s |
| v09 Axiom | Product Intro 0–14.0 · Speed demo 14.0–24.2 · Risk insights 24.2–29.8 · Trading workflow 29.8–35.5 · Call to action 35.5–40.1 | 16, 2.5 s |
| v10 HIFI | Hook 0–7.2 · Problem 7.2–18.1 · Product intro 18.1–21.9 · Global reach 21.9–35.5 · Product demo 35.5–48.1 | 25, 1.9 s |

**What the picture side adds to the audio findings**
- **The drop belongs to a section boundary.** Fomo replay cards drops at 8.85, inside its Hook, just before the whip. Fomo web discovery drops at 7.0, on the Hook → Feature reveal cut. HIFI's 0.6 s silence holds the Problem → solution cut inside it, and the drop lands on the word "transfers".
- **The feature card can be the app's own control.** Fomo opens on its own "▶ Replay trade" button, and the play icon morphs into the glowing dot that draws the hook's trade line.
- **One object carries through the cuts.** Examples: Fomo's trade line, Fomo's mascot coin, Axiom's 8.9 s single take (logo → chart → avatar field → list row → real screens), and Based's button presses that become the transitions.
- **Numbers roll, never just appear.** Profit tickers, odometers (6% → 12%), counters (4+ → 195+ countries), and a leaderboard where the viewer's row climbs from 39th to 1st.
- **Shots accelerate before a payoff.** HIFI's seven headline shots shrink from 1.9 s to 0.13 s before the hard stop.
- **Only hero moments get designed hits.** Across the set, picture moments matched a sound within ±50 ms at about chance, 19–63% depending on how dense the music is. Tight hits sit on object state changes: presses, slams, logo landings, the "IS LIVE" cut (2.102 against 2.103), and a counter landing on $50,000 (3.25 against 3.253). Everything else rides the music. Polymarket's two biggest word slams land on 0.10–0.15 s **silences**, not hits.
- **Gemini's section lists were wrong in every video checked:** shifted by one section, merged sections, and invented boundaries. That confirms the calibration verdict in section 7.

## 5. The first in-house film against the formula

| Device | Theirs | Ours |
|---|---|---|
| Sparse intro before the beat | 9 of 10 (1–10.5 s) | none: the full loop from frame 1 |
| Drop on the reveal cut | 9 of 10: +7 dB median, sub +12–29 dB | none |
| Loudness range (LRA) | 2.3–9.7 LU, median 4.1 | **1.7 LU**, the flattest of all 12 |
| Integrated loudness | median −12.4 LUFS | −16.3 LUFS |
| Whooshes and risers on camera moves | 6–46, median 10 | 3 |
| Silence or stops as punctuation | 4 of 10 | one 0.08 s dip at the end |
| Bass | 808 glides that follow a chord loop; pump up to 13 dB | 808 drop each bar; pump 3.6 dB |
| Effects | synthetic and tonal; mostly in the intro; on the beat in the groove | organic desk foley throughout, masked by the hi-hats in the same 2–10 kHz band |
| Stereo width | Fomo −4.4 to −5.6 dB side/mid | −11.2 dB |
| Ending | drums cut on the tagline and one chord rings, or a hard stop | a hit and a ring-out (closest to theirs) |

**The verdict.** The music was a good *sound*, chosen correctly from the FOMO study, but it was not **arranged**. A loop that ignores the picture makes a 25 s film feel like one long state. Their videos have at least three audio states: intro, drop and groove, and an ending. They change state exactly on the picture's biggest cuts.

## 6. The audio brief for the next video
It is in `../engine-audio.md`, first applied to three AI-connector launch films for a data product, 2026-11-28.

## 7. Method, calibration and limits

**I cannot hear audio.** So every "ear" was first tested on the first in-house film, whose true cue sheet (47 cues → 42 sound moments) and true stems could be rebuilt from its own mix script (not included).

| Tool | What it does | Calibration on our film | Used for |
|---|---|---|---|
| `$S/analysis/av_analyze.py` | Loudness (BS.1770 K-weighting), 5 bands, tempo comb, key (Krumhansl), transients, whooshes, cuts. Draws 16 s timeline pages. | Found **90%** of the true sound moments within 100 ms; 63% of what it finds is music, not effects. Tempo 120 BPM and key C minor correct. | All the numbers; the timelines I read |
| `$S/analysis/separate.py` | REPET-SIM separation into repeating (music) and non-repeating (effects) | Effects share 22% against a true 20%. Effects SDR only 3.5 dB (rough). Classifying "this transient is an effect" was 80–100% precise and caught about 30% of our deliberately quiet foley. | Effects share; confident effects |
| `$S/analysis/tag_sounds.py` | Google YAMNet (AudioSet, 521 classes), run locally | **Passed.** On our true foley it heard Ding / Clang / Glass / Chink, clink; on our music, Electronic / Synthesizer. | Naming genres and effect families |
| `$S/analysis/music_profile.py` | Chords per bar, bass pump, effect fingerprints | Chord labels are plausible but noisy; **16-step drum grids are noisy, not used** | Chord loops, pump depth |
| `gemini_listen.py` (not included) | Gemini 3.8 Flash "listens" (about $0.03/video) | **Failed.** It called our music 80–86 BPM lo-fi boom-bap (truth: 120 BPM dark electronic). Effect times were only within ±0.25 s, about 40% of effects were missed, types were wrong, and on the effects-only stem it **invented** 12 evenly spaced effects. | Not used for any claim |

**Limits.**
- Tempo can be read at half or double: the Fomo tracks feel like 150 but measure 75.
- The chord names are a best fit, not a transcription.
- Drop times were read from the spectrograms to about ±0.1 s.
- Effects buried under loud music are undercounted.
