"""BPM=120 python gen_music.py prompts.json N [outdir]   (or: gen_music.py measure take.wav ... to re-measure)  -> N Lyria 3 Clip takes per prompt (~30 s each), in parallel, through Google's
Gemini API with your own key ($GEMINI_API_KEY, or a file named by $GEMINI_KEY_FILE), or through the treg CLI if it is installed and
no key is set. The answer is megabytes of base64: the script decodes it; never print it. Decoded to <outdir>/<name>_<k>.wav (default ./gen),
then measured: tempo (and its steadiness in 5 s windows), bar one, level per 2 s, strongest notes. Prints one table to pick from.
prompts.json = {"name": "prompt text", ...}. Costs $0.04 per take."""
import json,sys,os,base64,subprocess,shutil,urllib.request,urllib.error,concurrent.futures as cf,numpy as np,scipy.io.wavfile as wv,scipy.signal as sg
N_='C C# D D# E F F# G G# A A# B'.split()
GEN='gen'
def make(name,k,text):
    stem=f'{GEN}/{name}_{k}';json.dump({"contents":[{"parts":[{"text":text}]}]},open(stem+'.req.json','w'))
    key=os.environ.get('GEMINI_API_KEY') or (open(os.environ['GEMINI_KEY_FILE']).read().strip() if os.environ.get('GEMINI_KEY_FILE') else None)
    if key or not shutil.which('treg'):
        if not key:return stem,'FAILED: set GEMINI_API_KEY (or GEMINI_KEY_FILE), or install the treg CLI'
        rq=urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/lyria-3-clip-preview:generateContent',data=open(stem+'.req.json','rb').read(),
                                  method='POST',headers={'x-goog-api-key':key,'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(rq,timeout=300) as h:out=h.read().decode()
        except urllib.error.HTTPError as e:return stem,f'FAILED HTTP {e.code} {e.read()[:300]!r}'
        r=type('R',(),{'stdout':out,'stderr':''})()
    else:r=subprocess.run(['treg','call','google-ai.music-gen.lyria-3-clip','--query','model=lyria-3-clip-preview','--data','@'+stem+'.req.json'],capture_output=True,text=True)
    try:
        d=json.loads(r.stdout);parts=d['candidates'][0]['content']['parts']
        mp=[p for p in parts if 'inlineData' in p][0];open(stem+'.mp3','wb').write(base64.b64decode(mp['inlineData']['data']))
    except Exception as e:return stem,f'FAILED {e} {r.stdout[:200]} {r.stderr[:200]}'
    subprocess.run(['ffmpeg','-v','error','-y','-i',stem+'.mp3','-ar','48000','-ac','2','-c:a','pcm_f32le',stem+'.wav'])
    return stem,None
def measure(path,bpm_hint):
    sr,x=wv.read(path);m=x.mean(1).astype(np.float64);hop=512;n=2048
    fr=np.lib.stride_tricks.sliding_window_view(m,n)[::hop]*np.hanning(n);S=np.abs(np.fft.rfft(fr,axis=1))
    fl=np.maximum(0,np.diff(np.log1p(S),axis=0)).sum(1);fl=(fl-fl.mean())/fl.std();fps=sr/hop
    def comb(b,a=0,e=None):
        e=min(e or len(fl),len(fl));per=60/b*fps;best=(-9,0.)   # a short take: windows past its end are clipped
        for ph in np.arange(0,per,1.):
            idx=(a+ph+np.arange(0,e-a-per,per)).astype(int)
            if len(idx):
                s=fl[idx].mean()
                if s>best[0]:best=(s,ph/fps)
        return best
    cand=[b for b in np.arange(bpm_hint-3,bpm_hint+3,.05)];sc=[(comb(b)[0],b) for b in cand];s0,bpm=max(sc)
    _,ph=comb(bpm);B=60/bpm
    win=[comb(bpm,int(w*fps),int((w+5)*fps))[1]%B for w in range(0,25,5) if (w+5)*fps<=len(fl)];drift=max(abs(((w-win[0])+B/2)%B-B/2) for w in win)
    st=lambda t0:np.sqrt((m[int(t0*sr):int((t0+.08)*sr)]**2).mean())-np.sqrt((m[max(0,int((t0-.08)*sr)):int(t0*sr)]**2).mean())
    nb=int((len(m)/sr-ph)/B)-1;bb=[np.mean([st(ph+(4*k+j)*B) for k in range(nb//4)]) for j in range(4)];bar1=ph+int(np.argmax(bb))*B
    lv=[20*np.log10(np.sqrt((m[int(t*sr):int((t+2)*sr)]**2).mean())+1e-9) for t in np.arange(0,min(28,len(m)/sr-2),2)]
    seg=m[int(ph*sr):int((ph+22)*sr)];f,t,Z=sg.stft(seg,sr,nperseg=16384,noverlap=12288);Pw=np.abs(Z)**2;ok=(f>60)&(f<2000);pc=np.round(12*np.log2(f[ok]/440)+9)%12
    ch=np.array([Pw[ok][pc==k].sum() for k in range(12)]);ch/=ch.max();top=[N_[k] for k in np.argsort(ch)[::-1][:5]]
    tri=max((ch[r]+ch[(r+q)%12]+ch[(r+7)%12],N_[r]+('m' if q==3 else '')) for r in range(12) for q in(3,4))[1]
    return dict(bpm=bpm,comb=s0,drift=drift,ph=ph,bar1=bar1,levels=lv,top=top,tri=tri,dur=len(m)/sr)
if __name__=='__main__':
    if sys.argv[1]=='measure':   # re-measure takes already made: gen_music.py measure gen/house_*.wav
        hint=float(os.environ.get('BPM','120'))
        for w_ in sys.argv[2:]:
            r=measure(w_,hint);print(f"{w_}: {r['bpm']:.2f} BPM (comb {r['comb']:.2f}, phase drift {r['drift']*1000:.0f} ms), beat at {r['ph']:.3f}s, bar one {r['bar1']:.3f}s, {r['dur']:.1f}s long, strongest {' '.join(r['top'])}, chord {r['tri']}");print('    dB per 2 s:',' '.join('%.0f'%v for v in r['levels']))
        sys.exit()
    P=json.load(open(sys.argv[1]));K=int(sys.argv[2]) if len(sys.argv)>2 else 2
    hint=float(os.environ.get('BPM','120'));GEN=sys.argv[3] if len(sys.argv)>3 else 'gen';os.makedirs(GEN,exist_ok=True)
    jobs=[(n,k,t) for n,t in P.items() for k in range(1,K+1)]
    with cf.ThreadPoolExecutor(len(jobs)) as ex:res=list(ex.map(lambda j:make(*j),jobs))
    for stem,err in res:
        if err:print(stem,err);continue
        r=measure(stem+'.wav',hint)
        print(f"{stem}: {r['bpm']:.2f} BPM (comb {r['comb']:.2f}, phase drift {r['drift']*1000:.0f} ms), beat at {r['ph']:.3f}s, bar one {r['bar1']:.3f}s, {r['dur']:.1f}s long, strongest {' '.join(r['top'])}, chord {r['tri']}")
        print('    dB per 2 s:',' '.join('%.0f'%v for v in r['levels']))
