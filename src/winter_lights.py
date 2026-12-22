"""The garden's light organ, shared between a WebGL2 visitor and the DI.
Use a real point on the palace model for every gobo and spotlight.
RGB PNG pairs preserve 13-bit positions through browsers' 8-bit decoders.
"""
import json,argparse,math,shutil
import cv2 as cv
import moderngl as gl
import numpy as np
from pathlib import Path
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
from winter_score import P,W,WEB
from winter_gl import FULL_VERT
from winter_paper import dump,webp
from winter_footage import read
MAT=Path(__file__).with_name('illuminate.glsl')
lights=['blue','amber','polar','rose']
def packed(d):
    raw=read(d/'xyz.png',cv.IMREAD_UNCHANGED)[:,:,:3]
    assert raw.dtype=='uint16'
    buf=np.concatenate([(raw>>8).astype('uint8'),(raw&248).astype('uint8')])
    return np.ascontiguousarray(buf)
def pngdata(im):
    ok,encoded=cv.imencode('.png',im,[cv.IMWRITE_PNG_COMPRESSION,6])
    assert ok
    return encoded.tobytes()
def uri(v,fmt='webp'):
    return 'data:image/'+fmt+';base64,'+b64encode(v).decode('ascii')
def publish(d):
    preview=d!=W/'court'
    assert preview or read(d/'blue.png').shape==(1080,1920,3)
    print('Preparing illuminated gardens',flush=True)
    data=json.loads((d/'party.json').read_text(encoding='utf-8-sig'))
    data['plates']=[uri(webp(d/(k+'.png'),q=96)) for k in lights]+[uri(pngdata(packed(d)),'png')]
    data['shader']=MAT.read_text('utf-8-sig')
    stock=P/'tests/winter/lights/draft-stock.js' if preview else WEB/'palace-stock.js'
    dump(stock,'WINTER_PALACE',data)
    if not preview:
        shutil.copyfile(d/'amber.png',WEB/'palace.png')
        shutil.copyfile(d/'blue.png',WEB/'palace_dusk.png')
    print('Garden catalogue:',len(data['spark']),'bulbs,',sum(map(len,data['plates'])),'bytes')
class Garden:
    def __init__(self,d,context=None,rig=('blue','amber','polar','rose')):
        self.ctx=ctx=context if context is not None else gl.create_standalone_context(require=330)
        print('Light control on',ctx.info['GL_RENDERER'])
        self.program=s=ctx.program(vertex_shader=FULL_VERT,fragment_shader='#version 330\n'+MAT.read_text(encoding='utf-8-sig'))
        nodes=json.loads((d/'party.json').read_text(encoding='utf-8-sig'))['nodes']
        s['rigX']=tuple(float(nodes[k][0])/1080 for k in (3,5,8,6))
        s['rigY']=tuple(float(nodes[k][1])/1080 for k in (3,5,8,6))
        self.draw=ctx.vertex_array(s,[])
        self.images=[]
        for i,k in enumerate(['dawnMap','goldMap','polarMap','roseMap','xyzMap']):
            if i==4:plate=packed(d)
            else:
                file=d/(lights[i]+'.png')
                plate=read(file if lights[i] in rig else d/'amber.png')
            h,w=plate.shape[:2]
            tex=ctx.texture((w,h),3,plate.tobytes(),alignment=1)
            tex.swizzle='BGR1';tex.repeat_x=tex.repeat_y=False
            tex.filter=(gl.LINEAR,gl.LINEAR)
            self.images.append(tex)
            tex.use(i);s[k]=i
        self.shape=(h//2,w,3)
        self.fb=ctx.framebuffer([ctx.texture((w,h//2),3)])
        self.fb.use()
    def frame(self,t,b=-1,ages=None,ice=0,rose=0,tap=(0,0,-1),pulse=None,flash=None):
        s=self.program
        self.fb.use()
        for i,tex in enumerate(self.images):tex.use(i)
        s['timeSec']=float(t);s['beat']=float(b);s['dimmer']=1.
        s['throb']=math.exp(-4.81*(b%1)) if pulse is None else float(pulse)
        s['lily']=float(ice);s['merlot']=float(rose)
        s['westFlash']=(0.,0.,0.) if flash is None else tuple(flash[0])
        s['eastFlash']=(0.,0.,0.) if flash is None else tuple(flash[1])
        s['age']=ages if ages is not None else (4.,)*5
        s['tap']=tap
        self.draw.render(gl.TRIANGLES,vertices=3)
        return np.frombuffer(self.fb.read(components=3,alignment=1),'uint8').reshape(self.shape)[:,:,::-1].copy()
def proof(d):
    out=P/'tests/winter/lights'
    out.mkdir(exist_ok=True,parents=True)
    g=Garden(d)
    for i,b in enumerate([-3,-2,-1,.3,1.52,3.8,8.35,18.95,23.2,32,40,52,55,59,64]):
        plate=g.frame(b*60/132,b,[-1.]*5 if i==0 else [5,4,0.2,-1,-1] if i==1 else None)
        assert cv.imwrite(str(out/(f'p{i:02}.png')),plate)
        print(i,round(float(plate.mean()),2),round(float((plate>250).mean()),4))
def save(path,image):
    ok,buf=cv.imencode('.png',image,[cv.IMWRITE_PNG_COMPRESSION,1])
    assert ok
    tmp=path.with_suffix('.next')
    tmp.write_bytes(buf.tobytes())
    tmp.replace(path)
def night(d):
    assert d==W/'court'
    folder=W/'extra/illumination';folder.mkdir(exist_ok=True,parents=True)
    g=Garden(d); assert g.shape==(1080,1920,3)
    def cue(i):
        # The musical phrase opens on the central clock. The light travels
        # through two arcades and up the spruce alleys into the snowy sky.
        b=i/60*2.2
        return g.frame(i/60+78.113,b, pulse=math.exp(-4.112*((b+.5484)%1)))
    remaining=set()
    with ThreadPoolExecutor(max_workers=3) as pool:
        for i in range(258):
            path=folder/f'{i:04}.png'
            if path.exists() and path.stat().st_mtime>max(Path(__file__).stat().st_mtime,MAT.stat().st_mtime):continue
            if len(remaining)>=7:
                done,remaining=wait(remaining,return_when=FIRST_COMPLETED)
                for f in done:f.result()
            remaining.add(pool.submit(save,path,cue(i)))
            if i%60==0:print('Lighting',i,'/ 258',flush=True)
        for f in remaining:f.result()
    assert len(list(folder.glob('*.png')))==258
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tasks',nargs='*',default=['proof'],choices=['proof','publish','night'])
    parser.add_argument('--draft',action='store_true')
    a=parser.parse_args()
    for task in a.tasks:
        {'proof':proof,'publish':publish,'night':night}[task](W/('court3' if a.draft else 'court'))
