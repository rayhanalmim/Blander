"""Pitch, loudness and speed of every line. python3 shadow/tone.py KWVGN"""
import json,glob,subprocess,sys,numpy as np
SR=16000
def rd(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
def f0(x):
    v=[]
    for i in range(0,len(x)-1024,320):
        w=x[i:i+1024]*np.hanning(1024)
        if np.sqrt((w**2).mean())<.008: continue
        a=np.fft.irfft(np.abs(np.fft.rfft(w,4096))**2)[:1024]; k=32+np.argmax(a[32:246])
        if a[k]>.5*a[0]: v.append(SR/k)
    return ' '.join('%3d'%q for q in np.percentile(v,[10,50,90])) if len(v)>3 else ' whisper   '
for w in sys.argv[1]:
    for f in sorted(glob.glob(f'raw/?{w}?.mp3')):
        x=rd(f); d=json.load(open(f[:-3]+'json')); c=d['c']; pos=0; print(f)
        for l in d['lines']: p=c.find(l,pos); a,b=d['s'][p],d['e'][p+len(l)-1]; pos=p+len(l); y=x[int(a*SR):int(b*SR)]; r=np.sqrt((y[np.abs(y)>.005]**2).mean()) if len(y) else 0; print(f'  {b-a:5.2f}s {len(l.split())/(b-a):.1f}w/s pitch {f0(y)} loud {20*np.log10(r+1e-6):.0f}  {l}')
