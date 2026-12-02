#!/usr/bin/env python3
"""The voice is the clock: lay ONE untouched TTS take on the film, time every word, and fit the MUSIC to the voice.

    python vo_fit.py film_vo.py --report a.wav b.wav ...      rank candidate takes (words, fillers, stray "?", pauses, fit)
    python vo_fit.py film_vo.py take.wav --dry                 the fit only, nothing written
    python vo_fit.py film_vo.py take.wav --tag mark5 [--out DIR]

film_vo.py is a small Python file next to the film (copy assets/film_vo_example.py): the script as PHRASES, the drop word,
the music take, the music EVENTS to fit into the narrator's breaths, and scenes()/keys() that say what the picture keys on.
Needs numpy + scipy (+ ffmpeg for mp3 takes) here, and openai-whisper in the Python named by $WHISPER_PY (default python3).

Nothing in the voice is cut, moved, stretched or sped up. The music is resampled (varispeed: tempo and pitch move together,
at most +-2.5 %) so its bar lines fall inside the narrator's own breaths. If no speed fits, pick another take: never add a pause.

Writes, under --out (default: the config's folder):
  vo_<tag>.wav                                 the take on the film: one piece, one offset, film length, 48 kHz mono
  gen/<take>_<tag>.wav, stems/<take>_<tag>/    the music and its drums/bass/other stems at the new speed
  st_<tag>.json, st_<tag>_vo.json              score.py styles (layer mode) for the music-only and the voice-over mix
  vo/<tag>/timing.json                         {take, scenes {name: start}, keys {T_DROP, T_<EVENT>, DUR, BEAT, ...}, phrases}
"""
import sys, os, re, json, difflib, argparse, subprocess, tempfile, importlib.util
import numpy as np, scipy.io.wavfile as wv, scipy.signal as sg

HERE = os.path.dirname(os.path.abspath(__file__))
SR, HOP = 48000, 480
MURMUR = {'mmm', 'mm', 'hmm', 'mhm', 'mmhmm', 'mmhm', 'um', 'uh', 'ah', 'er', 'erm'}
NUMBERS = {'0': 'zero', '1': 'one', '2': 'two', '3': 'three', '4': 'four', '5': 'five', '6': 'six', '7': 'seven', '8': 'eight',
           '9': 'nine', '10': 'ten'}
TIERS = ((4, 0.), (2, 1.), (1, 3.))   # beats per step and price: a bar line, else half a bar, else any beat


def load_cfg(path):
    spec = importlib.util.spec_from_file_location('film_vo', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.ALIAS = {**NUMBERS, **getattr(m, 'ALIAS', {})}
    m.JOIN = [tuple(j) for j in getattr(m, 'JOIN', [])]
    m.LEAD = getattr(m, 'LEAD', .45); m.TAIL = getattr(m, 'TAIL', (3.2, 2.4)); m.DEV = getattr(m, 'DEV', .025)
    m.BEATS_PER_BAR = getattr(m, 'BEATS_PER_BAR', 4)
    m.END_EVENT = getattr(m, 'END_EVENT', list(m.EVENTS)[-1] if m.EVENTS else None)
    m.DIR = os.path.dirname(os.path.abspath(path))
    return m


def read_audio(path):
    if not path.lower().endswith('.wav'):   # mp3 from ElevenLabs etc.: decode once
        tmp = tempfile.mktemp(suffix='.wav'); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', tmp], check=True); path = tmp
    sr, x = wv.read(path); x = x.astype(np.float64) / (32768. if x.dtype == np.int16 else 2. ** 31 if x.dtype == np.int32 else 1.)
    if x.ndim == 2: x = x.mean(1)
    return sg.resample_poly(x, SR, sr) if sr != SR else x


def env_db(x): e = np.sqrt(np.convolve(x ** 2, np.ones(HOP) / HOP, 'same'))[::HOP] + 1e-9; return 20 * np.log10(e / e.max())


class Script:
    def __init__(self, cfg):
        self.cfg = cfg; self.keys = [k for k, _ in cfg.PHRASES]
        self.words = [(pi, w, self.norm(w)) for pi, (_, s) in enumerate(cfg.PHRASES) for w in s.split() if self.norm(w)]
        self.SW = [w[2] for w in self.words]

    def norm(self, w): w = re.sub(r'[^a-z0-9]', '', w.lower()); return self.cfg.ALIAS.get(w, w)

    def merge(self, hw):
        """join heard tokens that together spell one script word ('read' 'only'), split ones that spell two ('productmcp')"""
        targets, pairs, out, i = set(self.SW), list(zip(self.SW, self.SW[1:])), [], 0
        while i < len(hw):
            if i + 1 < len(hw) and hw[i][0] + hw[i + 1][0] in targets and (hw[i][0] not in targets or (hw[i][0], hw[i + 1][0]) in self.cfg.JOIN):
                out.append((hw[i][0] + hw[i + 1][0], hw[i][1], hw[i + 1][2], hw[i][3] + ' ' + hw[i + 1][3])); i += 2
            elif hw[i][0] not in targets and any(hw[i][0] == a + b for a, b in pairs):
                a, b = next((a, b) for a, b in pairs if hw[i][0] == a + b); m = (hw[i][1] + hw[i][2]) / 2
                out += [(a, hw[i][1], m, hw[i][3]), (b, m, hw[i][2], hw[i][3])]; i += 1
            else: out.append(hw[i]); i += 1
        return out


class Take:
    """one read: its envelope, its own silences, and every script word's (start, end) in take time"""
    def __init__(self, path, sc):
        self.path, self.sc = path, sc; self.x = read_audio(path); self.edb = env_db(self.x)
        quiet = self.edb < -38; self.gaps = []; i = 0
        while i < len(quiet):
            if quiet[i]:
                j = i
                while j < len(quiet) and quiet[j]: j += 1
                if (j - i) * HOP / SR >= .15: self.gaps.append((i * HOP / SR, j * HOP / SR))
                i = j
            else: i += 1
        cuts = [0.] + [(a + b) / 2 for a, b in self.gaps] + [len(self.x) / SR]; self.pieces = []; a0 = 0.
        for c in cuts[1:]:   # Whisper over a whole read drifts ~1 s around pauses: transcribe pieces cut at real silences
            if c - a0 >= 1.5 or c == cuts[-1]: self.pieces.append((a0, c)); a0 = c

    def clips(self, tmp, tag):
        self.files = []
        for k, (a, b) in enumerate(self.pieces):
            f = os.path.join(tmp, f'{tag}_{k:02d}.wav')
            wv.write(f, 16000, sg.resample_poly(self.x[int(a * SR):int(b * SR)], 1, 3).astype(np.float32)); self.files.append(f)
        return self.files

    def align(self, R):
        sc = self.sc; heard = []
        for (a, b), f in zip(self.pieces, self.files):
            for w in R[f]:
                for part in re.split(r'[\s-]+', w['w']):
                    if sc.norm(part): heard.append((sc.norm(part), a + w['s'], a + w['e'], w['w']))
        heard = sc.merge(heard)
        self.fillers = [h[:3] for h in heard if h[0] in MURMUR]; heard = [h for h in heard if h[0] not in MURMUR]
        sm = difflib.SequenceMatcher(None, [h[0] for h in heard], sc.SW, autojunk=False); T = [None] * len(sc.words); raw = [None] * len(sc.words)
        used = set()
        for a, b, n in sm.get_matching_blocks():
            for k in range(n): T[b + k] = (heard[a + k][1], heard[a + k][2]); raw[b + k] = heard[a + k][3]; used.add(a + k)
        self.extra = [heard[i][3] for i in range(len(heard)) if i not in used]   # a stutter ("th"), a misread ("create your")
        self.missing = [sc.words[i][1] for i in range(len(T)) if T[i] is None]; known = [i for i in range(len(T)) if T[i]]
        for i in range(len(T)):   # words not heard: spread between their neighbours
            if T[i] is None:
                lo = max([k for k in known if k < i], default=None); hi = min([k for k in known if k > i], default=None)
                a = T[lo][1] if lo is not None else T[hi][0] - .3; b = T[hi][0] if hi is not None else a + .3
                nl = [k for k in range(len(T)) if T[k] is None and (lo is None or k > lo) and (hi is None or k < hi)]; j = nl.index(i)
                T[i] = (a + (b - a) * j / len(nl), a + (b - a) * (j + 1) / len(nl))
        self.T = T
        # Whisper writes "?" where the voice rose: a statement read as a question
        self.questions = [sc.words[i][1] for i in range(len(T)) if raw[i] and raw[i].rstrip().endswith('?') and '?' not in sc.words[i][1]]

    def snd_on(self, t):    # back from a word start to where its sound (or the breath before it) begins, at most 0.35 s
        i = int(t * SR / HOP); lim = int((t - .35) * SR / HOP)
        while i > max(lim, 0) and self.edb[i - 1] > -40: i -= 1
        return i * HOP / SR

    def snd_off(self, t):   # forward from a word end to where its sound decays, at most 0.35 s
        i = int(t * SR / HOP); lim = int((t + .35) * SR / HOP)
        while i < min(lim, len(self.edb) - 1) and self.edb[i + 1] > -40: i += 1
        return i * HOP / SR

    def pauses(self):
        """every gap over 0.18 s between script words: (after word, length, true silence s, inside a sentence?)"""
        out = []
        for i in range(len(self.T) - 1):
            a, b = self.T[i][1], self.T[i + 1][0]
            if b - a > .18:
                sil = float((self.edb[int(a * SR / HOP):int(b * SR / HOP)] < -38).sum()) * HOP / SR
                out.append((self.sc.words[i][1], round(b - a, 2), round(sil, 2), not re.search(r'[.!?:]$', self.sc.words[i][1])))
        return out


def transcribe(takes):
    tmp = tempfile.mkdtemp(prefix='vofit_'); files = []
    for n, t in enumerate(takes): files += t.clips(tmp, f't{n:02d}')
    out = os.path.join(tmp, 'words.json'); py = os.environ.get('WHISPER_PY', 'python3')
    r = subprocess.run([py, os.path.join(HERE, 'transcribe_many.py'), out] + files, capture_output=True, text=True)
    if r.returncode: raise SystemExit(f'Whisper failed in {py} (set WHISPER_PY to a Python with openai-whisper):\n{r.stderr[-1500:]}')
    R = json.load(open(out))
    for t in takes: t.align(R)


class Film:
    """the take on the film with one offset; word, line-onset and line-end times in FILM seconds"""
    def __init__(self, take, cfg):
        self.t, self.cfg, self.sc = take, cfg, take.sc
        self.OFF = cfg.LEAD - take.snd_on(take.T[0][0])

    def idx(self, key): pi = self.sc.keys.index(key); return [i for i, w in enumerate(self.sc.words) if w[0] == pi]

    def W(self, key, word, n=1):
        """film time of a word's onset (its n-th occurrence in that phrase); word as normalised (lowercase, no punctuation)"""
        hits = [i for i in self.idx(key) if self.sc.words[i][2] == self.sc.norm(word)]
        if len(hits) < n: raise SystemExit(f'"{word}" (#{n}) is not in phrase "{key}"')
        return round(self.t.T[hits[n - 1]][0] + self.OFF, 3)

    def ON(self, key): return self.t.snd_on(self.t.T[self.idx(key)[0]][0]) + self.OFF
    def OFF_(self, key): return self.t.snd_off(self.t.T[self.idx(key)[-1]][1]) + self.OFF

    def windows(self):
        """each event may sit anywhere in the breath before its line: from just before the previous line's sound decays
        to just before the next line's sound starts (or a set offset from one of its words)"""
        WIN, FIRST, NEED = {}, {}, {}
        for ev, e in self.cfg.EVENTS.items():
            lo = self.OFF_(e['after']) + e.get('lo', -.1)
            hi = self.W(e['before'], e['hi_word']) + e.get('hi', -.12) if e.get('hi_word') else self.ON(e['before']) + e.get('hi', -.02)
            WIN[ev] = (lo, hi); FIRST[ev] = self.W(e['before'], self.sc.words[self.idx(e['before'])[0]][2]); NEED[ev] = e.get('need', self.cfg.BEATS_PER_BAR)
        return WIN, FIRST, NEED

    def fit(self):
        cfg = self.cfg; d = cfg.DROP; self.T_DROP = self.W(d[0], d[1]) + (d[2] if len(d) > 2 else -.03)
        WIN, FIRST, NEED = self.windows(); self.WIN = WIN
        def run(loose):
            best = None
            for s in np.arange(round(1 - cfg.DEV, 6), round(1 + cfg.DEV, 6) + .0001, .0001):
                b = 60. / cfg.MUSIC['bpm'] * s; cost = abs(s - 1) * 20; pick = {}
                for ev, (lo, hi) in WIN.items():
                    opts = [(nd, pen) for nd, pen in TIERS if nd <= NEED[ev]] or [(NEED[ev], 0.)]
                    opts = [(nd, pen - opts[0][1]) for nd, pen in opts]
                    # loose: when the narrator leaves almost no breath, a cut may land up to 80 ms INTO its line's first word
                    tiers = [(nd, pen, hi) for nd, pen in opts] + ([(nd, pen + .5, FIRST[ev] + .08) for nd, pen in opts] if loose else [])
                    for nd, pen, h in sorted(tiers, key=lambda o: o[1]):
                        tm = self.T_DROP + int(np.ceil((lo - self.T_DROP) / (b * nd) - 1e-9)) * b * nd
                        if tm <= h: cost += pen + .2 * (tm - lo) / max(h - lo, .01); break
                    else: cost += 99; tm = (lo + hi) / 2
                    pick[ev] = round(float(tm), 3)
                if best is None or cost < best[0]: best = (cost, s, pick)
            return best
        best = run(False); self.loose = False
        if best[0] >= 2 and WIN:   # a bar event fell back to a plain beat, or nothing fits: try cuts on the word itself
            lb = run(True)
            if lb[0] < best[0]: best, self.loose = lb, True
        self.cost, self.s, self.pick = best
        return best

    def summary(self):
        bpm = self.cfg.MUSIC['bpm']
        return (f'music x{1 / self.s:.4f} ({bpm / self.s:.2f} BPM, {-1200 * np.log2(self.s):+.0f} cents), cost {self.cost:.2f}'
                + (' [cuts up to 80 ms into the word]' if self.loose else '') + '; '
                + ', '.join(f'{k} {v:.3f} in [{self.WIN[k][0]:.2f}, {self.WIN[k][1]:.2f}]' for k, v in self.pick.items()))


def report(cfg, paths):
    """per take: what was heard, what is wrong with it, its pauses and its music fit; then a ranked table"""
    sc = Script(cfg); takes = [Take(p, sc) for p in paths]; transcribe(takes); rows = []
    for t in takes:
        f = Film(t, cfg); f.fit(); ps = t.pauses(); first, last = t.T[0][0], t.T[-1][1]
        mid = [p for p in ps if p[3] and p[2] >= .25]            # a real stop inside a sentence (a comma breath is shorter)
        longs = [round(b - a, 2) for a, b in t.gaps if a > first and b < last and b - a > .3]
        print(f'\n== {os.path.basename(t.path)}  ({len(t.x) / SR:.1f} s)')
        print(f'   words {len(sc.words) - len(t.missing)}/{len(sc.words)}' + (f', NOT HEARD: {t.missing}' if t.missing else ''))
        if t.extra: print(f'   EXTRA words heard (stutter or misread; listen): {t.extra}')
        if t.fillers: print(f'   FILLERS (reject, do not patch): {[h[0] for h in t.fillers]}')
        if t.questions: print(f'   "?" where the script has none (a rise, or question-worded clause; listen): {t.questions}')
        print('   stops inside sentences (>= 0.25 s silence): ' + (', '.join(f'"{w}" {sil:.2f}' for w, g, sil, m in mid) or 'none'))
        print('   breaths between sentences: ' + ', '.join(f'"{w}" {sil:.2f}' for w, g, sil, m in ps if not m))
        print('   ' + (f.summary() if f.cost < 99 else 'NO music speed fits its breaths'))
        bad = len(t.missing) + len(t.extra) + 3 * len(t.fillers) + (5 if f.cost >= 99 else 0)
        rows.append((os.path.basename(t.path), bad, len(t.missing), len(t.extra), len(t.fillers), len(t.questions), len(mid), len(longs),
                     max(longs, default=0), f.cost))
    print('\n take                        reject? missing extra fillers  "?"  stops-in-sentence  silences>0.3s  longest  fit-cost')
    for r in sorted(rows, key=lambda r: (r[1] > 0, r[1], r[5], r[6], r[7], r[8], r[9])):
        print(f' {r[0]:28s} {"REJECT" if r[1] else "  ok  "} {r[2]:7d} {r[3]:5d} {r[4]:7d} {r[5]:4d} {r[6]:18d} {r[7]:14d} {r[8]:7.2f}s {r[9]:9.2f}')
    print('\nReject takes that miss or add words, have a filler or no fit. Among the rest prefer fewer "?" and stops inside sentences,'
          '\nfewer and shorter silences; a "?" on a question-worded clause may be fine: listen. Let the owner pick the best two by ear.')


def build(cfg, path, tag, out, dry):
    sc = Script(cfg); t = Take(path, sc); transcribe([t]); f = Film(t, cfg)
    print(f'{len(sc.words) - len(t.missing)}/{len(sc.words)} script words heard; placed between neighbours: {t.missing}')
    if t.fillers: print('WARNING: fillers in this take (pick another take, do not patch it):', t.fillers)
    if t.questions: print('WARNING: read as a question:', t.questions)
    for k in sc.keys: print(f'  {k:8s} {f.ON(k):6.2f}-{f.OFF_(k):6.2f}')
    f.fit(); print(f.summary())
    if f.cost >= 99: raise SystemExit('no music speed within the allowed range fits the breaths: pick another take, never add a pause')
    if dry: return
    M = cfg.MUSIC; s = f.s; B = 60. / M['bpm'] * s; last = sc.keys[-1]
    t_end = f.pick[cfg.END_EVENT] if cfg.END_EVENT else f.OFF_(last)
    DUR = round(t_end + max(cfg.TAIL[0], f.OFF_(last) - t_end + cfg.TAIL[1]), 3)

    vo = np.zeros(int((DUR + .5) * SR)); i0 = int(round(f.OFF * SR)); seg = t.x[max(0, -i0):]; i0 = max(0, i0)
    vo[i0:i0 + len(seg)] = seg[:len(vo) - i0]; vo *= .5 / np.abs(vo).max(); wv.write(os.path.join(out, f'vo_{tag}.wav'), SR, vo.astype(np.float32))

    rel = lambda p: p if os.path.isabs(p) else os.path.join(cfg.DIR, p)
    name = os.path.splitext(os.path.basename(M['take']))[0] + '_' + tag; take_out, stems_out = f'gen/{name}.wav', f'stems/{name}'
    srcs = [(rel(M['take']), take_out)] + ([(os.path.join(rel(M['stems']), k + '.wav'), f'{stems_out}/{k}.wav') for k in ('drums', 'bass', 'other')] if M.get('stems') else [])
    for src, dst in srcs:   # a resample: tempo and pitch move together, nothing is stretched
        r_, y = wv.read(src); y = y.astype(np.float64) / (32768. if y.dtype == np.int16 else 2. ** 31 if y.dtype == np.int32 else 1.)
        z = sg.resample(y, int(round(len(y) * s)), axis=0); os.makedirs(os.path.dirname(os.path.join(out, dst)), exist_ok=True)
        wv.write(os.path.join(out, dst), r_, z.astype(np.float32))
    base = dict(take=take_out, bpm=round(M['bpm'] / s, 5), bar1=round(M['bar1'] * s, 5), root=round(M['root'] / s, 3), arrange='layers')
    if M.get('stems'): base['stems'] = stems_out
    base.update(M.get('style', {}))
    json.dump(base, open(os.path.join(out, f'st_{tag}.json'), 'w'))
    json.dump(dict(base, vo=f'vo_{tag}.wav', vo_at=0, vo_db=M.get('vo_db', -9)), open(os.path.join(out, f'st_{tag}_vo.json'), 'w'))

    T = dict(DROP=round(f.T_DROP, 3), BEAT=round(B, 5), DUR=DUR, **f.pick)
    S = {k: round(v, 3) for k, v in cfg.scenes(f.W, f.ON, f.OFF_, T).items()}
    K = dict(T_DROP=round(f.T_DROP, 3), **{'T_' + ev.upper(): v for ev, v in f.pick.items()}, DUR=DUR, BEAT=round(B, 5))
    K.update(cfg.keys(f.W, f.ON, f.OFF_, T) if hasattr(cfg, 'keys') else {})
    od = os.path.join(out, 'vo', tag); os.makedirs(od, exist_ok=True)
    json.dump(dict(take=os.path.basename(path), scenes=S, keys=K, phrases={k: dict(on=round(f.ON(k), 3), off=round(f.OFF_(k), 3)) for k in sc.keys}),
              open(os.path.join(od, 'timing.json'), 'w'), indent=1)
    print("breaths between lines (the narrator's own, untouched):", [round(f.ON(sc.keys[i + 1]) - f.OFF_(sc.keys[i]), 2) for i in range(len(sc.keys) - 1)])
    print('scenes', S); print(f'drop {f.T_DROP:.2f}  ' + '  '.join(f'{k} {v:.2f}' for k, v in f.pick.items()) + f'  film {DUR:.2f} s')
    print(f'wrote vo_{tag}.wav, {take_out}' + (f', {stems_out}/' if M.get('stems') else '') + f', st_{tag}.json, st_{tag}_vo.json, vo/{tag}/timing.json under {out}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('config'); ap.add_argument('takes', nargs='+'); ap.add_argument('--report', action='store_true')
    ap.add_argument('--dry', action='store_true'); ap.add_argument('--tag', default='vo'); ap.add_argument('--out')
    a = ap.parse_args(); cfg = load_cfg(a.config)
    if a.report: report(cfg, a.takes)
    else:
        if len(a.takes) != 1: raise SystemExit('give ONE take (or --report to compare several)')
        build(cfg, os.path.abspath(a.takes[0]), a.tag, os.path.abspath(a.out or cfg.DIR), a.dry)
