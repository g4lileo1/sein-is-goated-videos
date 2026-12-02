# Picture: the engine, the camera, the UI, the pauses

## 1. A film is a module
```python
import os, sys; sys.path.insert(0, os.path.expanduser('~/.claude/skills/sein-is-goated-videos/scripts'))
from kit import *                      # W, H, curves, P, rr, t, num, words, rise, caption, lower, tag, film_rect, cursor, glide, tap, rush ...
from timeline import Film, LIVE, push, idle
def scene(cv, u, d): ...               # u = designed second of this scene's events, d = its designed length
FILM = Film([(scene_a, 2.0), (scene_b, 4.0), ...], drop=2, brk=6, end=7, bpm=float(os.environ.get('BPM', 120)), holds={...})
def cues(c, at): ...                   # optional: the sound for each event (engine-audio.md)
```
- **Start from `assets/example_film.py`.** It has all six section types.
- **Render:** `BPM=.. python scripts/render.py film.py still t1 t2 ...` or `... picture.mp4`.
- **Motion blur:** `SUBS` sub-frames per frame (default 8) over a 180° shutter, plus a static dither so dark gradients don't band.

## 2. The grid (`timeline.Film`)
- **Bar-line anchors:** the drop scene and the end card start on bar lines.
- **Everything else** is spread proportionally between those anchors and snapped to half beats. A scene never squashes; minimum 0.9 s.
- **One render per tempo:** each soundtrack has its own BPM, so render the picture again for each.
- **The music lines up with no extra work:** the scorer starts the take on a bar line at the drop cut.
- **The length follows the designed scene lengths:**
  - Fast cut: about 22–25 s.
  - Reading cut: about 39–41 s, made with longer cards plus pauses.

## 3. Reading pauses without frozen frames
**What failed:** slowing a whole scene to 15% for a "hold". The owner said it was "so weird with frozen frames".

**What works:**
- **Title, claim and end cards are designed longer**, with a slow push such as `scale 1 + .022*u`.
- **In UI scenes only the EVENTS pause:**
  - `holds={scene: [(u_mark, extra_s)]}`. Events ease to a stop exactly on `u_mark`, wait, then ease back (0.28 s ramps), adding exactly `extra_s`.
  - Choose marks where the cursor has arrived on its next button (arrival ≤ mark < click − 0.15), or where an answer or row has fully landed. A mark mid-glide makes the cursor stop in mid-air.
- **The camera keeps going:** inside the scene, drift with `LIVE.RT` (real seconds), not `u`. Wrap the camera matrix in `push(m, LIVE.RT - u)` (+4% per paused second), and add `idle()` to the cursor position (it breathes only while paused).
- **For several shots in one scene** (question after question), measure the push from the shot's own start: `LIVE.RT - LIVE.tau(shot_start_u)`.
- **Check with `analysis/frozen.py film.mp4 .03`:** no still run longer than 0.3 s outside the title cards.
- **Pace:** the owner wanted about 40 s for one walkthrough, with about 1–2 s on every screen the viewer must read: the panel, a consent text, each answer.

## 4. Camera
- **`film_rect(w, h, s, px, py, rx, ry, rz, tz, ox, oy)`** films point (px, py) of a w×h surface at the screen centre. Draw inside `cv.save(); cv.concat(m); ...; cv.restore()`. Map points for the cursor with `m.mapXY`.
- **Drift:** tilt rx 6–10° and ry ±8–14°, drifting about 1.5–3°/s. Scale grows about 1–2%/s. Never perfectly flat.
- **Flights** (wide app → one detail): ease `(.55, 0, .1, 1)` over about 1.7 s, from s about 0.6 with a strong tilt to s about 2.3 with a mild tilt. Start in depth (`tz` 900 → 0).
- **Hidden cuts:**
  - `rush()`: a zoom-through blur exit over the last 0.35–0.45 s.
  - Match moves.
  - **Carry an object across** (the copied URL flew out of the app's panel and landed in the AI app's URL field).
- **Hook objects come from the product's data:** a line that draws itself with a glowing head, avatars rushing into a ranked list, a number counting up.

## 5. Redrawing UIs
- **The product's own UI:** read the component code (Tailwind classes give px sizes and colours) and redraw it in its own pixel sizes. Use its own font: `FONT=path/to/app.woff2` (a variable font with a wght axis). Bundled default: Inter.
- **Logos and icons the product ships** (SVG paths in its code): parse with `scripts/svgpath.py` (M L H V C S Q T A Z, compact arc flags) into a `skia.Path`. Mind `fill-rule="evenodd"`.
- **Third-party apps (e.g. Claude):**
  - Draw them from scratch so they read as themselves: Claude = cream canvas (250,249,245), warm ink (41,38,27), orange (217,119,87), the starburst mark, Charter serif replies (`stext`), a "Reply to Claude…" composer with an orange send button, and tool rows with the connector's icon.
  - Follow the product's own documented steps (e.g. Settings › Connectors › Add custom connector → Name, Remote MCP server URL → Add → Connect).
  - No screenshots, no copied assets beyond marks the product already ships.
- **Copy:** take every label, step and consent sentence verbatim from the code. Keep a claims table (on screen → source file).
- **Captions:** `lower()` draws a fade over the bottom 430 px; keep important UI above y = 650 while it shows. Captions state the action ("Copy your address.", "Pick your workspace.", "Then just ask.").
- **Persona:** example questions come from the buyer's role (e.g. a store owner: "What were my top products in the last 7 days?", then "And who bought them?").

## 6. Thumbnail (a separate script, rendered with the kit at 2×)
- **Dark ground.** Left: "New in <Product>" (34 px, grey), the name (about 156 px), a two-line promise (40 px), the three app marks in dark chips, and the product logo at the bottom.
- **Right:** the product, tilted (`film_rect` with ry about −22°), placed so it never touches the title (ox about +590). Fade the left 1050 px to keep the type clean.
- **Output:** 1920×1080 and 1280×720 JPEGs.

## 7. Traps that cost time
- **`from somemodule import *` can overwrite your `HERE`**; use a private name for the module's own folder.
- **SVG paths:** smooth quadratics (`t`) and compact arc flags (`011.5`) exist in real icon sets.
- **A click during a cursor move doesn't read:** arrive, hold, then press (`glide` + `tap`).
- **A ring or chart that shows "0%"** before its answer exists looks broken: fade it in with the answer.
- **Scenes squashed by cumulative grid snapping:** the anchors-only grid fixes this.
- **Rebuilding one film rebuilds every soundtrack of it,** so re-render every tempo you changed the scenes for.
- **`pgrep -f` waits that match their own command line** never end. Wait on a log file or a PID.
