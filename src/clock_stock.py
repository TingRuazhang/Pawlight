"""Reproject the clock, the fairy lights and the two hall windows from their Cycles plates."""
from pathlib import Path
import base64,json,re,cv2 as cv,numpy as np, shutil,sys,math
P=Path(__file__).resolve().parents[1]
W=P/'web/winter'
src=P/'render/winter'/(sys.argv[1] if len(sys.argv)>1 else 'clock_final')
canonical=src/'clock.png'
def raster(f):
    return cv.imdecode(np.fromfile(f,dtype=np.uint8),cv.IMREAD_COLOR)
def read(f):return f.read_text(encoding='utf-8-sig')
def publish():
    meta=json.loads(read(src/'clock.json'))
    assert len(meta['marks'])==12
    scene=raster(P/'raw/photos8_0335.png')
    b,g,r=cv.split(scene.astype('int16'))
    # Mask all photo mats, including possible individual replacements.
    ys,xs=np.ogrid[0:1080,0:1920]
    boxes=json.loads(re.search(r'\bpics:\s*(\[\s*\[\[.*?\]\]\s*\])',read(P/'web/index.html'),re.S)[1])
    safe=np.ones_like(b,dtype='uint8')
    for corners in boxes:
        x,y,w,h=cv.boundingRect(np.float32(corners))
        safe[y-22:y+h+22,x-22:x+w+22]=0
    bulbs=(r>229)&(g>171)&(g>b+7)&(b>81)&(np.abs(xs-960)<(ys-75)*.495+17)&(ys>237)&(ys<792)&(safe>0)
    _,_,area,cent=cv.connectedComponentsWithStats(np.uint8(bulbs))
    keep=[]
    for (_,_,w,h,a),(x,y) in sorted(zip(area[1:],cent[1:]),key=lambda row:-row[0][-1]):
        if 4<=a<=315 and w<22 and h<22 and .413<w/h<2.636 and all(math.hypot(ax-x,ay-y)>26 for ax,ay,_ in keep):
            keep.append([round(x,1),round(y,1),int(a)])
    meta['tree']=sorted(keep,key=lambda p:-p[1])
    # Existing blue panes seen through branches. Only a small alpha map is
    # needed. Keep dark mullions, the chandelier and individual needles.
    cool=((b-r>15)&(b>g+5)&(b>39)&(safe>0)).astype('uint8')*255
    cool=cv.GaussianBlur(cool,(9,9),2.437)
    windows=[]
    for x in [567,1097]:
        part=cool[66:666,x:x+256]
        alpha=cv.resize(part,(64,150),interpolation=cv.INTER_AREA)
        windows.append([x,66,base64.b64encode(alpha.tobytes()).decode()])
    meta['windows']=windows
    assert len(keep)>19,keep
    w,h=raster(canonical).shape[:2][::-1]
    assert w*9==16*h and (w==2560 or src.name.startswith('clockproof'))
    meta['tree']=[p[:2] for p in meta['tree']]
    (W/'clock-stock.js').write_text('window.DecemberPlate='+json.dumps(meta,separators=(',',':'))+';\n',encoding='utf8')
    shutil.copyfile(canonical,W/'timepiece.png')
    print(w,h,len(keep),'bulbs',meta['tree'][:5],meta['tree'][-5:])
if __name__=='__main__':publish()

