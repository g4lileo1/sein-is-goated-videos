"""python qa/measure.py final.mp4 drop_s: integrated loudness, LRA, true peak, drop jump (2 s after vs 1.2 s before the pre-drop gap), side/mid"""
import sys,re,json,numpy as np,subprocess,scipy.signal as sg
p,td=sys.argv[1],float(sys.argv[2]);gap=float(sys.argv[3]) if len(sys.argv)>3 else .5
raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar','48000','-f','f32le','-'],capture_output=True).stdout;x2=np.frombuffer(raw,np.float32).reshape(-1,2).astype(float);x=x2.mean(1)
r=lambda a,b,lo=None,hi=None:10*np.log10(((sg.sosfilt(sg.butter(4,[lo,hi],'band',fs=48000,output='sos'),x[int(a*48000):int(b*48000)]) if lo else x[int(a*48000):int(b*48000)])**2).mean()+1e-12)
J=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]
I=re.search(r'I:\s*(-?[\d.]+)',J).group(1);L=re.search(r'LRA:\s*([\d.]+)',J).group(1);T=re.search(r'Peak:\s*(-?[\d.]+)',J).group(1)
a0,a1=max(0,td-gap-1.2),td-gap
sm=10*np.log10((((x2[:,0]-x2[:,1])/2)**2).sum()/(((x2[:,0]+x2[:,1])/2)**2).sum())
print(f"{p.split('/')[-1]:34s} I {I}  LRA {L}  TP {T}  | drop +{r(td,td+2)-r(a0,a1):.1f} dB, sub +{r(td,td+2,30,90)-r(a0,a1,30,90):.1f} dB | side/mid {sm:.1f} dB")
