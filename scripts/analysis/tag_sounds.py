"""Name the sounds with Google's YAMNet (AudioSet, 521 classes), the standard sound tagger. Runs locally, free.

    research/.venv-tags/bin/python tag_sounds.py <outdir> <name> <mix-audio-or-video> [<music_stem.wav> <sfx_stem.wav> <an.json>]

Writes <outdir>/<name>_tags.json:
  track_music  - top classes averaged over the music stem (genre, instruments)
  timeline     - top classes per 0.24 s step on the mix and on the sfx stem
  events       - for each measured transient in <an.json> (rise >= 6 dB): top non-"Music" classes heard on the sfx stem there
YAMNet hears 0.975 s at a time, so a tag is "something in this second sounds like X", not an exact onset."""
import sys, os, json, csv, subprocess, numpy as np
import ai_edge_litert.interpreter as I

HERE = os.path.dirname(os.path.abspath(__file__)); SR = 16000; WIN = 15600; STEP = int(.24 * SR)
NAMES = [r['display_name'] for r in csv.DictReader(open(f'{HERE}/models/yamnet_class_map.csv'))]
GENERIC = {'Music', 'Silence', 'Speech', 'Inside, small room', 'Inside, large room or hall', 'Outside, urban or manmade', 'Outside, rural or natural', 'Sound effect'}
it = I.Interpreter(model_path=f'{HERE}/models/yamnet.tflite'); it.allocate_tensors()
inp = it.get_input_details()[0]['index']; out = it.get_output_details()[0]['index']


def load(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def scores(x):
    x = np.r_[np.zeros(WIN // 2, np.float32), x, np.zeros(WIN, np.float32)]; res = []
    for s in range(0, len(x) - WIN, STEP):
        it.set_tensor(inp, x[s:s + WIN]); it.invoke(); res.append(it.get_tensor(out)[0].copy())
    return np.array(res)          # row i is centred at i*STEP/SR seconds


def top(v, n=5, skip=()):
    o = [(NAMES[i], round(float(v[i]), 3)) for i in np.argsort(v)[::-1] if NAMES[i] not in skip]
    return o[:n]


if __name__ == '__main__':
    outdir, name, mix = sys.argv[1:4]; music = sys.argv[4] if len(sys.argv) > 4 else None; sfx = sys.argv[5] if len(sys.argv) > 5 else None
    anj = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else None
    Sm = scores(load(mix)); res = dict(name=name, step_s=STEP / SR)
    res['track_mix'] = top(Sm.mean(0), 12)
    if music: res['track_music'] = top(scores(load(music)).mean(0), 15)
    if sfx:
        Sx = scores(load(sfx)); res['track_sfx'] = top(Sx.mean(0), 15, GENERIC)
        res['timeline'] = [dict(t=round(i * STEP / SR, 2), mix=top(Sm[i], 3), sfx=top(Sx[i], 3, GENERIC)) for i in range(min(len(Sm), len(Sx)))]
        if anj:
            ev = []
            for e in anj['events']:
                if e['rise_db'] < 6: continue
                i = int(round((e['t'] + .3) / (STEP / SR)))            # window centred ~0.3 s after the onset (covers the body of the sound)
                if i < len(Sx): ev.append(dict(t=e['t'], measured=e['label'], on_beat=e['on_beat'], rise_db=e['rise_db'], heard=top(Sx[i], 4, GENERIC)))
            res['events'] = ev
            cnt = {}
            for e in ev:
                for nm, sc in e['heard'][:2]:
                    if sc >= .05: cnt[nm] = cnt.get(nm, 0) + 1
            res['event_tag_counts'] = sorted(cnt.items(), key=lambda kv: -kv[1])[:20]
    json.dump(res, open(f'{outdir}/{name}_tags.json', 'w'), indent=1)
    print(name, '| music:', ', '.join(f'{a} {b:.2f}' for a, b in res.get('track_music', res['track_mix'])[:8]))
    if sfx: print('   sfx:', ', '.join(f'{a} {b:.2f}' for a, b in res['track_sfx'][:8]))
    if anj: print('   event tags:', res['event_tag_counts'][:12])
