"""BPM=120 python takesheet.py out.jpg take1.wav [take2.wav ...]: one spectrogram row per take with its measured beat grid, tempo,
phase drift, bar one and strongest notes. Read it to choose takes: steady level, steady grid, the feel you want. A take with a
real pad intro and a hard drop (dark band, then full spectrum) is gold: use its own drop (style.json own_drop)."""
import sys,numpy as np,cv2,scipy.io.wavfile as wv,scipy.signal as sg,warnings;warnings.filterwarnings('ignore')
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from gen_music import measure
rows=[]
for p in sys.argv[2:]:
    bpm=float(os.environ.get('BPM','120'))
    r=measure(p,bpm);sr,x=wv.read(p);m=x.mean(1).astype(np.float64);f,t,Z=sg.stft(m,sr,nperseg=4096,noverlap=4096-960);P=np.abs(Z)**2
    e=np.geomspace(30,16000,141);L=np.array([P[(f>=e[i])&(f<e[i+1])].sum(0) for i in range(140)])+1e-12;d=10*np.log10(L);ref=np.percentile(d,99.5)
    img=cv2.applyColorMap((np.clip((d-(ref-70))/70,0,1)[::-1]*255).astype(np.uint8),cv2.COLORMAP_MAGMA);img=cv2.resize(img,(1800,160))
    pxs=1800/t[-1];B=60/r['bpm']
    for k,bt in enumerate(np.arange(r['bar1']%(4*B),t[-1],B)):cv2.line(img,(int(bt*pxs),0),(int(bt*pxs),10 if k%4 else 22),(255,255,255),1)
    lab=np.full((26,1800,3),18,np.uint8);cv2.putText(lab,f"{p.split('/')[-1]}  {r['bpm']:.2f} BPM  drift {r['drift']*1000:.0f} ms  bar1 {r['bar1']:.2f}s  {r['tri']}  {' '.join(r['top'])}",(6,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1)
    rows+= [lab,img]
cv2.imwrite(sys.argv[1],np.vstack(rows),[cv2.IMWRITE_JPEG_QUALITY,85])
