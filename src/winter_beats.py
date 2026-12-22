from pathlib import Path
import numpy as np
from scipy.signal import find_peaks
P=Path(__file__).resolve().parents[1]
a=np.load(P/'audio/rhythm.npz');p,T,on=a['p'],a['T'],a['on']
grid=60/132
for x,y in [(0,28),(29,85),(85,126),(126,166),(166,182),(0,182)]:
    sel=(T>=x)&(T<y)
    print(x,end=': ')
    for channel in [on,p[0,:-1],p[1,:-1]]:
        energy=channel[sel]
        phase=np.exp(-2j*np.pi*T[sel]/grid)
        g=np.sum(energy*phase)
        print(round((-np.angle(g)/np.pi*.5)%1*grid,3),round(abs(g)/energy.sum(),3),end='  ')
    print()
for n in range(0,402,8):
    k=int((n*grid+.028)*200);end=k+int(8*grid*200)
    print(f'{n:3} {k/200:6.2f}',*(f'{x:4.2f}' for x in p[:,k:end].mean(axis=-1)),''.join(' .:!+o*#'[int(min(7,x*1.6))] for x in np.max(np.array_split(p[0,k:k+720],16),axis=1)) if k+720<p.shape[1] else '')

