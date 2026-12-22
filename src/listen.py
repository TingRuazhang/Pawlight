from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import find_peaks,correlate
P=Path(__file__).resolve().parents[1]
a,sr=sf.read(P/'audio/star.wav',dtype='float32')
mono=np.mean(a,axis=1)[::2]; Fs=sr/2
hop=120
v=np.lib.stride_tricks.sliding_window_view(mono,1440)[::hop]
x=np.abs(np.fft.rfft(v*np.hanning(1440).astype('f'),axis=1))
p=np.stack([np.sqrt((x[:,i:j]**2).mean(axis=-1)) for i,j in [(2,8),(9,20),(21,60),(60,110),(110,330)]])
p/=p.mean(axis=1,keepdims=True)
s=np.maximum(0,np.diff(np.log(x[:,:360]+.13),axis=0)).mean(axis=1)
d=np.maximum(0,np.diff(p,axis=1)).sum(axis=0)
on=s/s.mean()+.39*d/d.mean()
aut=correlate(on-on.mean(),on-on.mean(),mode='full')[len(on)-1:]
q=find_peaks(aut[:750],distance=8)[0]
print('tempi and matching strength',[(round(12000/i,3),i,round(100*aut[i]/aut[0],1)) for i in sorted(q[q>30],key=lambda i:-aut[i])[:12]])
T=np.arange(len(on))/200+.03
for step in [0,48,96,144]:
    keep=(T>step)&(T<step+48)
    b=np.arange(70,161,.02)
    def score(i):return np.sum(on[keep]*np.exp(-2j*np.pi*T[keep]*i/60))
    pr=np.array([score(i) for i in b])
    j=np.argmax(abs(pr));bpm=b[j];offset=((-np.angle(pr[j])/np.pi/2)%1)*60/bpm
    print(step, 'BPM',round(bpm,3),'first beat',round(offset,3))
for i in range(0,182,4):
    print('%03d'%i,*(round(x,2) for x in p[:,i*200:(i+4)*200].mean(axis=-1)),''.join('▁▂▃▄▅▆▇█'[min(7,int(l*2.7))] for l in p[0,i*200:(i+4)*200][:len(p[0,i*200:(i+4)*200])//50*50].reshape(-1,50).mean(axis=1)))
np.savez(P/'audio/rhythm.npz',p=p,on=on,T=T)
