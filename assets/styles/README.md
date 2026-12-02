# Soundtrack styles

Three styles were studied and proven. Generate takes with `scripts/gen_music.py` (prompts in `../prompts.json`), pick one with `scripts/takesheet.py`, then copy the matching style JSON next to your film and set its values from the take sheet:
- `take`: the take's path.
- `bar1`: from the sheet.
- `root`: the strongest bass note in Hz; it tunes the clicks.
- `own_drop`: only if the take has a real intro followed by a drop.

| Style | Feel | Tempo | Reference |
|---|---|---|---|
| glow | warm, bright major, half-time, bubbly arpeggio, 808 glides | 75 BPM | Fomo "replay share cards" |
| night | dark minor, filtered pads, 808 gliding every 2 bars, soft claps | 120 BPM | Fomo "web discovery" |
| pulse | punchy 808 on every beat, heavy side-chain pump, rolling hats | 100 BPM | Axiom, Based |
| house | Mark: minimal warm deep house, four-on-the-floor, a dark bed for a voice-over | 120 BPM | Baseten Grid, Conduit (layer mode) |
| tresillo | Mark: dark sub-heavy downtempo, 3-3-2 kick, two seventh chords | 80 BPM | Instantly AI Sales Agent (layer mode) |
| lofi | Mark: soft half-time lo-fi, very dark and narrow, under a voice product's demos | 90 BPM | Google AI Studio TTS (layer mode) |

The three Mark styles use **layer mode** (`"arrange": "layers"`). They need Demucs stems of the take (`scripts/stems.sh take.wav stems`), and `stems` must point at that take's folder. Set `vo` to a voice-over wav, or leave it null for a music-only film. The method for those films is the Mark style (`styles/mark.md`).
