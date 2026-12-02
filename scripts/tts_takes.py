#!/usr/bin/env python3
"""Make N takes of the WHOLE script as ONE request each, in parallel, with the settings that worked. Then rank them with
vo_fit.py --report and let the owner listen to the best two.

    python tts_takes.py SCRIPT.txt vo/candidates --engine fish   --voice 0d472141c45549ff993bb70198a3a89e --n 5 --name sleepycat
    ELEVEN_KEY_FILE=~/.secrets/eleven.key \
    python tts_takes.py SCRIPT.txt vo/candidates --engine eleven --voice xd8j2LFPw16XKmJ5qeBK --n 8 --name courtney

fish   = Fish Audio S2.1 Pro (~$0.01 per 45 s take) through Fish's API with your key ($FISH_API_KEY or a file named by
         $FISH_KEY_FILE), or through the treg CLI if it is installed and no key is set. 5 at once. Temperature 0.6,
         speed 1.0, no delivery tags ("[energetic]" turned lists into separate questions).
eleven = ElevenLabs with the owner's own key. The key is read from the file $ELEVEN_KEY_FILE (keep it mode 600 in a
         temp folder, never in the project) and goes only into the request header: never print, log or save it. eleven_v3 at
         stability 0.5 flows like a presentation; eleven_multilingual_v2 pauses at nearly every comma. Shared library voices
         work by id even though GET /v1/voices/{id} says not found. 5 requests at once on a Creator plan.
Writes <name>_<k>.wav (44.1 kHz mono) + <name>_<k>.request.json (no key) per take. The script file is sent as one paragraph."""
import sys, os, json, shutil, argparse, subprocess, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('script'); ap.add_argument('out'); ap.add_argument('--engine', choices=('fish', 'eleven'), required=True)
ap.add_argument('--voice', required=True); ap.add_argument('--n', type=int, default=5); ap.add_argument('--name', default='take')
ap.add_argument('--start', type=int, default=1, help='first take number (to add takes without overwriting)')
ap.add_argument('--model', default='eleven_v3'); ap.add_argument('--stability', type=float, default=.5)
ap.add_argument('--temperature', type=float, default=.6)
a = ap.parse_args()
text = ' '.join(open(a.script).read().split())
if '...' in text or '…' in text: sys.exit('the script has "...": TTS engines hesitate on it. Use commas and full stops.')
os.makedirs(a.out, exist_ok=True)
TREG = next((p for p in (os.path.expanduser('~/.local/bin/treg'), 'treg') if p == 'treg' or os.path.exists(p)), 'treg')


def fish(k):
    req = {'text': text, 'reference_id': a.voice, 'format': 'wav', 'sample_rate': 44100, 'temperature': a.temperature, 'top_p': .7,
           'prosody': {'speed': 1.0, 'volume': 0, 'normalize_loudness': True}, 'chunk_length': 300, 'normalize': True,
           'latency': 'normal', 'repetition_penalty': 1.2, 'condition_on_previous_chunks': True}
    base = os.path.join(a.out, f'{a.name}_{k}'); json.dump(req, open(base + '.request.json', 'w'), indent=1)
    key = os.environ.get('FISH_API_KEY') or (open(os.environ['FISH_KEY_FILE']).read().strip() if os.environ.get('FISH_KEY_FILE') else None)
    if key or not shutil.which(TREG):
        if not key: return f'{k}: set FISH_API_KEY (or FISH_KEY_FILE), or install the treg CLI'
        hr = urllib.request.Request('https://api.fish.audio/v1/tts', data=json.dumps(req).encode(), method='POST',
                                    headers={'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json', 'model': 's2.1-pro'})
        try:
            with urllib.request.urlopen(hr, timeout=300) as r: open(base + '.wav', 'wb').write(r.read())
        except urllib.error.HTTPError as e: return f'{k}: FAILED HTTP {e.code} {e.read()[:300]!r}'
        return f'{k}: {base}.wav'
    with open(base + '.wav', 'wb') as f:
        r = subprocess.run([TREG, 'call', 'fishaudio.tts.s2-1-pro', '--header', 'model: s2.1-pro', '--data', '@' + base + '.request.json'],
                           stdout=f, stderr=subprocess.PIPE, text=False)
    if r.returncode or os.path.getsize(base + '.wav') < 10000: return f'{k}: FAILED {r.stderr.decode(errors="replace")[-300:]}'
    return f'{k}: {base}.wav'


def eleven(k):
    kf = os.environ.get('ELEVEN_KEY_FILE')
    if not kf or not os.path.exists(kf): return f'{k}: set ELEVEN_KEY_FILE to the private file holding the owner\'s key'
    req = {'text': text, 'model_id': a.model, 'voice_settings': {'stability': a.stability, 'similarity_boost': .8, 'style': 0, 'use_speaker_boost': True}}
    base = os.path.join(a.out, f'{a.name}_{k}'); json.dump(req, open(base + '.request.json', 'w'), indent=1)
    url = f'https://api.elevenlabs.io/v1/text-to-speech/{a.voice}?output_format=mp3_44100_192'
    hr = urllib.request.Request(url, data=json.dumps(req).encode(), method='POST',
                                headers={'xi-api-key': open(kf).read().strip(), 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(hr, timeout=300) as r: open(base + '.mp3', 'wb').write(r.read())
    except urllib.error.HTTPError as e: return f'{k}: FAILED HTTP {e.code} {e.read()[:300]!r}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base + '.mp3', '-ar', '44100', '-ac', '1', '-c:a', 'pcm_s16le', base + '.wav'], check=True)
    os.remove(base + '.mp3'); return f'{k}: {base}.wav'


with ThreadPoolExecutor(5) as ex:
    for line in ex.map(fish if a.engine == 'fish' else eleven, range(a.start, a.start + a.n)): print(line)
