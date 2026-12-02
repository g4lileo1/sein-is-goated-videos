# p1b: second video in the Basedash breakdown post (25 s, silent). It is not the Basedash film

Source: media 2026667296798961664, attached as video **#2** of tweet 2032427954806915170 ("breakdown of the video for @Basedash", 2026-03-13). 3840×2160, 25 fps, 25.0 s, **video stream only**.
Evidence used: ffprobe, `pic/p1b_pic.json`, per-quadrant cut detection (`scratch/E/p1bq_*`), per-quadrant 2 fps sheets (`scratch/E/p1b_TL|TR|BL|BR.jpg`), full-resolution crops (`scratch/E/p1bf/`), k-means palettes per pane.

## 1. Identity
- **Correction to the brief:** p1b is **not the Basedash final film**.
  - The Basedash film is the one playing inside the p1 breakdown frame. It is 51.7 s and dark, with dot-matrix graphics; see p1.md.
  - p1b is a **2×2 split-screen showreel of four other live-action launch films**. None of the four panes shows Basedash branding.
  - The media id decodes to an upload on **2026-02-25**, 16 days before the tweet. The TL pane shows a "FEBRUARY 2026" wall calendar. So it is earlier work re-attached to the breakdown post, probably as "more of our work". That is an inference; the post itself does not say.
- **The four panes:**
  - **TL:** a cinematic short with no product shown in these 25 s. A tired office worker, a teal grade, a "FEBRUARY 2026" calendar with days crossed in red, a wall clock, a beige CRT PC, an "IMPORTANT" folder, a vending-can close-up. Client: can't tell.
  - **TR:** a talking head with lower third "**Ben Hylak, CTO**", intercut with a code-agent chat UI ("actions.yml", "what's the environment variable to disable the github actions cache for a single job?", "Agent", "claude-4-sonnet", "Thought for 4 seconds", "I can't reach the GitHub Actions docs"). Kinetic type: "is this just a one-off? or the sign of a much bigger issue?" The client is not named on screen in this window.
  - **BL:** a founder talking head (no name visible) and a maroon motion-graphics card: "Data Science doesn't work that way" / "Your data may have: outliers · missing values · poorly documented schemas". It ends on a dark agent UI with a pixel crab mascot: "Make a linear regression model for X using Y", "Create or update my CLAUDE.MD file". Client: can't tell (a data-science agent).
  - **BR:** "**Olof Mathé**, Co-founder & CEO" saying "Everything is sales" (with "sales" in purple), then film/meme collage cards "Dating is sales / Hiring is sales / Fundraising is sales / Always be closing", then a flood of notifications and iMessage bubbles ("Hello?", "One last ping."). Client: can't tell (a sales/follow-up product).
- **Length:** 25.0 s.
- **Story:** four founder or "problem" films playing at once. Each is in its problem-statement phase: frustration, an agent failing, messy data, "everything is sales". It is a taste of the agency's live-action-plus-graphics style, not a single story.

## 2. Section map
| start | end | label | on screen | music |
|---|---|---|---|---|
| 0.00 | 2.0 | open | TL: worker lit by a CRT; TR: Ben Hylak, CTO; BL: founder talking; BR: Olof Mathé, "Everything is sales" | none (silent file) |
| 2.0 | 10.0 | problem montage | TL: calendar, clock, eye close-up, CRT, folder, fast cuts; TR: chat UI typed query → "Generating" → "Thought for 4 s / I can't reach the GitHub Actions docs" (pushed in to 4× size, 6.0–8.0); BL: maroon card builds "Data Science doesn't work that way" → "Your data may have…" list (4.0–9.6); BR: collage cards "Dating/Hiring/Fundraising is sales" (2.0–8.7) | — |
| 10.0 | 22.5 | talking heads | TL: calendar and office wides, typing hands; TR: Ben long take with kinetic type "one-off? / of a much bigger issue?" (12.5–16.0); BL: founder long take; BR: "Sales" kinetic type, then a second angle (11–17), then notifications (20–22) | — |
| 22.5 | 25.0 | hand-off | TL: dark close-ups; TR: Ben; BL: agent UI with crab mascot (22.76–25); BR: iMessage bubbles | — |

## 3. AUDIO (the deep part)
**Silent as posted.** ffprobe lists only an h264 stream (3840×2160, 25 fps); there is no audio stream, so there is no `an/p1b.json` and no `prof/p1b.json`. All four films clearly had dialogue: TR and BL are talking heads with lip movement. The reel was exported without sound for silent autoplay.

- **Music:** none.
- **Arrangement over time:** none.
- **Sound design inventory:** 0.
- **Mix:** n/a.
- **Voice:** none audible. The speech is implied by talking heads, lower thirds and kinetic type.
- **Rules:** with no sound, the meaning is carried by on-screen type: names (lower thirds), the problem line as kinetic type, and UI text pushed in to near full-pane size so it reads in a quarter-frame.

## 4. PICTURE
### Shot list (per pane; per-pane frame-difference cuts checked on 2 fps sheets)
| pane | shots | median / mean shot | camera | transitions | motion character |
|---|---|---|---|---|---|
| TL (cinematic short) | 29 | 0.80 / 0.86 s (0.12–2.68 s) | handheld macro and close-ups, slow push on the calendar and clock, wides of the office | hard cuts only | restless, montage-fast; the fastest pane by far |
| TR (Ben Hylak) | 5 | 2.20 / 5.0 s (one 15.4 s take, 9.56–25) | locked medium talking head; UI shots push in to an extreme zoom on "Thought for 4 s" | hard cuts; UI push-ins | calm; motion comes from the UI zoom and the type |
| BL (data founder) | 5 | 3.76 / 5.0 s (one 10.6 s take) | locked medium, a wider second angle at 10.0–12.2 | hard cuts | calm; the maroon card builds item by item |
| BR (Olof Mathé) | 8 | 2.28 / 3.1 s | locked medium, second angle (11–17) | hard cuts; collage cards fly in and stack | collage: about 6–10 film-still cards in a loose overlapping pile, re-stacked each beat of the line |

The cut rhythms differ hugely between panes: about 29 shots (TL) against 5 (TR and BL). Fast and slow panes sit side by side so the eye always has one calm anchor.

Measured moves:
- **TR chat push-in:** from full UI (5.5 s) to "Thought for 4 s / I can't reach the G…" filling the pane (6.0 s), a cut-in rather than an animated zoom, held 2 s, then back to the full chat at 8.5 s.
- **BL list build:** "outliers" at 6.5, "missing values" at 7.0, "poorly documented schemas" at 8.0. Items arrive about 0.5–1.0 s apart, each a pale pill (#deccc7 on #62383b) sliding in beside a small square bullet.
- **BR kinetic word:** "Every…thing is **sales**" builds over 0.5–1.5 s, with "sales" in purple (#9818ca). Later "Sales" types on with a purple ghost duplicate (10.0–10.5).

### Typography
- **TR:** neo-grotesque in blue-violet (#3d5f80 range) for kinetic lines ("one-off?", "much bigger issue?"), building word by word at top-left over the speaker, about 4 lines stacked. The lower third "Ben Hylak / CTO" is small, at bottom-left.
- **BL:** small grotesque in pills on maroon, mixed case, with thin rule lines and tick marks.
- **BR:** large bold geometric sans over the face ("Everything is sales"), white with a purple accent word. The lower third "Olof Mathé / Co-founder & CEO" is white and grey.
- **TL:** no type.
- Median OCR cap height 52.5 px at 1080p of the full frame, so about 105 px inside a pane at full size. Text is on screen 70% of the time.

### Colour system (per-pane k-means)
- TL: teal and black: #04070f, #1e3949, #4a6c75, #8ab1b0. A heavy vignette.
- TR: warm white room (#eeede4, #c7bbae) against cold UI blues (#90a5b2, #3d5f80, #0b1c39) and a purple tint (#2c1554) on the macro.
- BL: neutral greys and browns (#a39f92, #827975), maroon graphics **#62383b** with pale pills **#deccc7**, then a near-black UI (#1b1b1a) with a coral mascot.
- BR: dark brick (#0a0403, #532d1f, #99735f), accent purple **#9818ca**, iMessage blue **#168dee**.

Overall the whole frame is "mid" (100% mid by luma), because the four panes average out.

### UI treatment
Real product UI recreated or screen-captured large:
- TR: a code-agent chat with typed query, "Generating", "Stop", and a status line;
- BL: an agent prompt box with a data table and suggestion chips;
- BR: notification stacks and iMessage bubbles composited over the talking head.

No cursor is visible. UI is used as a **problem prop** (a failure message, a messy data list, a notification flood), not as a feature demo.

### 3D and depth
None beyond lens depth of field on the live action (shallow on TL close-ups, medium on the talking heads) and a 2.5D stacked collage in BR (cards overlap with slight shadows).

## 5. Pacing
- Combined, the panes show about 47 shots in 25 s.
- The calm panes (TR/BL) hold 10–15 s takes while TL cuts every 0.8 s.
- Names appear at 0.0–2.0 (TR "Ben Hylak CTO", BR "Olof Mathé Co-founder & CEO").
- No product names and no CTA.
- Energy (motion): pic motion median 1.05 px/frame, driven almost entirely by TL.

## 6. Versus Leo's formula
- **Same:** none of the audio rules apply (silent). Like Leo's feature cards, the UI is pushed in until one line of it fills the frame.
- **Different:** live-action founders and actors, problem-first storytelling, no 3D UI camera, no drop.
- **Unique to Mark:**
  - the **2×2 grid reel** again (as in m17), here silent and at 4K;
  - pairing one hyper-cut cinematic pane against three calm talking-head panes;
  - meme/film-still collages as a metaphor device (BR);
  - CTO/CEO lower thirds as credibility.

## 7. Steal list
1. **Silent 2×2 reel at 4K:** four 1920×1080 panes, no gutters, exported without audio for autoplay feeds. Each pane is a different film at a different phase of its story.
2. **One fast pane, three slow:** cut one pane at a 0.8 s median (0.12–2.7 s) while the other three hold 2–15 s takes, so the grid always has movement and a resting place.
3. **Lower third in the first second:** name plus title (for example "Ben Hylak / CTO") at bottom-left from 0.0–2.0 s, so the reel opens on credibility even without sound.
4. **Problem line as kinetic type over the speaker:** 3–4 short lines stacked top-left, one word or phrase every 0.5–1.0 s, in a single tinted colour (blue-violet) instead of white.
5. **Accent word:** set the punch word of the line in one saturated colour (purple #9818ca on "sales"); everything else white.
6. **UI failure push-in:** cut from the full chat UI to a crop where one failure line fills the pane ("I can't reach the G…"), hold 2 s, cut back.
7. **List-on-a-colour-card:** a maroon (#62383b) full-pane card; a header phrase centred; items arrive as pale pills (#deccc7) 0.5–1.0 s apart beside square bullets, with thin rule lines and tick marks as decoration.
8. **Collage metaphor:** 6–10 film or meme stills in an overlapping pile, the pile re-stacking on each repetition of the phrase ("Dating is sales" → "Hiring is sales" → "Fundraising is sales"), the phrase in big white type over the pile.
9. **Notification flood:** stack app notifications, then iMessage bubbles (blue #168dee), around a talking head over 2–3 s, ending on a lone "One last ping."
10. **Cinematic problem B-roll:** a teal grade with a heavy vignette, calendar days crossed in red, a clock and a CRT. Use objects that mean "time wasted" as the visual problem statement.
