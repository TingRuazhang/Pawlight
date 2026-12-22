"""Render the existing unboxing rigs at native 60 Hz with restrained practical lights."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
import surprise as SP
from inside import H, G, P, args, render

def main():
    a=args()
    k=int(a[0])
    out=P/'render'/'winter' / ('gift%d'%k)
    out.mkdir(parents=True,exist_ok=True)
    H.build(carriages=3)
    SP.surprise(k)
    total=210 if k<3 else 270
    frames_arg=a[2] if len(a)>2 else None
    if frames_arg:
        from inside import seq
        indices=[j for j in seq(frames_arg) if 0<=j<total]
    else:
        indices=range(total)
    for i in indices:
        dst=out/f'{i:04d}.png'
        if dst.is_file() and dst.stat().st_size>10000: continue
        SP.posit(i*24/60)
        if k==0:
            # Keep the light inside the parcel away from the face and scarf.
            G.boxes[1][4].data.energy *= .17
        render(dst,1920,int(a[1]) if len(a)>1 else 14)
if __name__=='__main__':main()
