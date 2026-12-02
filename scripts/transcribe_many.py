"""python transcribe_many.py out.json a.wav b.wav ... [model=small.en]: Whisper word timestamps for several short clips with ONE model
load (run it in the Python named by $WHISPER_PY). Short clips (one sentence each) give word times within ~0.03 s; a long read drifts up to ~1 s
around its pauses, which is why vo_fit.py cuts the read at its own silences first and times the words per sentence."""
import sys, json, whisper, warnings
warnings.filterwarnings('ignore')
out, files = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith('model=')]
model = next((a[6:] for a in sys.argv[2:] if a.startswith('model=')), 'small.en')
m = whisper.load_model(model); res = {}
for f in files:
    r = m.transcribe(f, word_timestamps=True, condition_on_previous_text=False, fp16=False, language='en')
    res[f] = [dict(w=w['word'].strip(), s=round(w['start'], 3), e=round(w['end'], 3)) for s in r['segments'] for w in s.get('words', [])]
json.dump(res, open(out, 'w'), indent=1)
