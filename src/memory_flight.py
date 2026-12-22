"""Export front-facing photo corners for each exposure of the arrival shot.
blender -b --factory-startup --python-exit-code 1 -P src/memory_flight.py
"""
from pathlib import Path
import sys,json,re,math
sys.path.insert(0,str(Path(__file__).parent))
from entry import B,C,K,T,P,origin,empty,insidecamera,camera
from board import quad

C.scene.render.resolution_x=1920
C.scene.render.resolution_y=1080
# Keep the real hangers, swivels and photo surfaces. No image renders are
# needed. The entrance model parents the interior to this same empty.
main=empty(origin,scale=K,name='Great hall')
for n,anchor in enumerate(T.anchors):
    T.locket(n,anchor)
    T.frames[n][0].parent=main

def point_row(i):
    f=i*24/60
    camera(*insidecamera(f))
    T.arriving_photos(f)
    B.context.view_layer.update()
    row=[]
    for _,_,_,_,plane in T.frames:
        q=quad(plane,plane['pw'],plane['ph'])
        # Signed projected area tells us when the decorated back is still
        # visible. Ignore the tiny slice on the very edge of the bevel.
        area=sum(x*q[(j+1)%4][1]-y*q[(j+1)%4][0] for j,(x,y) in enumerate(q))*.5
        if area<55:row.append(None);continue
        row.append([round(v*16) for p in q for v in p])
    return row

first=650
rows=[point_row(i) for i in range(first,840)]
while rows and not any(rows[0]):
    first+=1;rows.pop(0)
assert len(rows)>90 and all(rows[-1])
html=(P/'web'/'index.html').read_text(encoding='utf-8-sig')
prefix=html.split('const BOARD_LAYOUT = {',1)[1]
board=json.loads(prefix.split('pics:',1)[1].split('gifts:',1)[0].strip().rstrip(','))
err=max(abs(q[2*j+k]/16-ref[j][k]) for q,ref in zip(rows[-1],board) for j in range(4) for k in (0,1))
print('First front face',first,'rows',len(rows),'error at handover',err)
assert len(board)==8 and err<.08, (err,rows[-1])
dest=P/'web'/'winter'/'hangers.js'
dest.write_text('window.ESTATE_HANGERS='+json.dumps(dict(first=first,rows=rows),separators=(',',':'))+';\n',encoding='utf-8')
print(dest,dest.stat().st_size)

