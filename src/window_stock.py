"""Optics for the window nook. Independent Cycles backgrounds, microscopic
water and growing ice. All images are bundled as origin-clean local textures.
Usage: python src/window_stock.py [study] [preview]
"""
from pathlib import Path
import cv2 as cv
import sys,math,numpy as np,subprocess as sp,json
from math import cos,sin,pi,exp
from base64 import b64encode
from winter_paper import dump
cv.setNumThreads(2)
P=Path(__file__).resolve().parents[1]
W=P/'render/winter';web=P/'web/winter'
study='study' in sys.argv
folder=W/('window_study' if study else 'window_final')
proof='preview' in sys.argv
rng=np.random.default_rng(20261222)
u=rng.uniform
H=1080;A=1920
Y,X=np.ogrid[0:H,0:A];X=X.astype(np.float32);Y=Y.astype(np.float32)
def load(p):
    data=cv.imdecode(np.fromfile(p,np.uint8),cv.IMREAD_UNCHANGED)
    if data is None:raise ValueError(p)
    return data
def bgr(color):return np.array(list(bytes.fromhex(color)[::-1]),np.float32)
def byte(f):return np.clip(f+.5,0,255).astype('uint8')
def path(name,im):
    file=folder/name
    file.write_bytes(cv.imencode('.png',im,[cv.IMWRITE_PNG_COMPRESSION,2])[1].tobytes())
def uri(bgra,quality=95):
    mode='bgra' if bgra.shape[2]==4 else 'bgr24'
    data=sp.check_output(['ffmpeg','-v','error','-f','rawvideo','-pix_fmt',mode,'-s','1920x1080',
        '-i','pipe:0','-frames:v','1','-c:v','libwebp','-quality',str(quality),'-threads','2',
        '-compression_level','5','-f','webp','-'],input=bgra.tobytes())
    return 'data:image/webp;base64,'+b64encode(data).decode('ascii')
def noise(s):
    if s==1:return rng.standard_normal((H,A),dtype=np.float32)
    return cv.resize(rng.standard_normal((int(H/s)+2,int(A/s)+2),dtype=np.float32),(A,H),interpolation=cv.INTER_CUBIC)
def blur(a,r):
    if r<6:return cv.GaussianBlur(a,(0,0),r)
    sc=3 if r<14 else 8
    return cv.resize(cv.GaussianBlur(cv.resize(a,(A//sc,H//sc),interpolation=cv.INTER_AREA),(0,0),r/sc),(A,H),interpolation=cv.INTER_LINEAR)
def spot(x,y,rx,ry):
    return np.exp(-((X-x)/rx)**2-((Y-y)/ry)**2)
def paint(im,mask,c,amt=1):
    im+=mask[:,:,None]*bgr(c)*amt
def edge():
    # Crystals grow from the colder glazing bead. Sixfold, self-similar
    # branches follow the same lattice orientation as their parent.
    layer=np.zeros((H,A),np.uint8)
    def ice(x,y,d,a,generation,opacity,spread):
        count=9 if generation==0 else 6 if generation==1 else 4
        step=d/count
        for j in range(count):
            f=(j+1)/count
            turn=a+spread*f
            qx=x+step*cos(turn);qy=y+step*sin(turn)
            if not (-1<=qx<=A and -1<=qy<=H):return
            cv.line(layer,(int(8*x),int(8*y)),(int(8*qx),int(8*qy)),
                 int(np.clip(opacity*u(.61,1.14),0,255)),2 if generation==0 and d>84 and f<.67 else 1,cv.LINE_AA,3)
            if generation<2 and d*(1-f) >5 and rng.random()<.821:
                for s in (-1,1):
                    reach=d*(.87-.71*f)*u(.26,.64)
                    if reach>3:ice(qx,qy,reach,turn+s*pi*u(.269,.36),generation+1,opacity*u(.58,1.16),spread*.23)
            x,y=qx,qy
    for i in range(178):
        x=u(171,1761);size=u(.39,1)
        if i%2:a=pi*.5;y=u(27,61);d=u(28,114)*size
        else:a=-pi*.5;y=u(833,879);d=u(22,147)*size
        if i%5<2:
            side=1 if i%5==1 else -1
            x=960+side*u(741,786);y=u(78,873);a=0 if side==-1 else pi;d=u(32,171)*size
        ice(x,y,d,a+u(-.836,.836),0,u(91,241),u(-.28,.28))
    for j in range(33):
        x=u(128,1762);y=u(36,846)
        if 342<x<1550 and 169<y<704:continue
        angle=u(0,pi);d=u(14,53)
        for k in range(6):ice(x,y,d*u(.844,1.029),angle+k*pi/3,1,u(64,156),0)
    return layer.astype('float32')/255
def droplets():
    # An ellipsoid on the inside of a vertical pane has a bright lower
    # caustic and a small specular point facing the window lights.
    fleck=np.zeros((H,A),np.float32)
    for k in range(9800):
        x=int(u(83,1834));y=int(u(6,891))
        rad=1+int(4*rng.random()**9)
        v=u(.26,1);length=rad*u(1.09,1.83)
        if rad==1:
            fleck[y,x]=v*.56;fleck[y-1,x]=-v*.25
            continue
        top=math.ceil(length+2)
        if y-top<0:continue
        ang=u(-.15,.15)
        yy,xx=np.ogrid[-top:top+1,-rad-1:rad+2]
        q=((xx+ang*yy)/rad)**2+(yy/length)**2
        a=np.where(q<1,.74*yy/length-.291,.0)
        a+=.35*np.exp(-((q-1)*6)**2)
        a+=1.36*np.exp(-((xx/rad+.29)**2+(yy/length+.46)**2)*14)
        fleck[y-top:y+top+1,x-rad-1:x+rad+2]+=a.astype(np.float32)*v
    return fleck
def resin(data):
    gold=np.zeros((H,A),np.float32)
    for x,y in data['lamps']+data['candles']:
        r=u(38,72)
        a=int(round(x));b=int(round(y))
        if not (8<a<A-8 and 4<b<H-4):continue
        q=int(r*2)
        xs=slice(max(0,a-q),min(A,a+q+1));ys=slice(max(0,b-q),min(H,b+q+1))
        gold[ys,xs]+=np.exp(-(((X[:,xs]-a)/r)**2+((Y[ys]-b)/r)**2))*u(.23,.71)
    return gold
def frosted():
    # A thin film of vapour has different coverage at different scales.
    field=sum(f*noise(d) for d,f in [(291,3.8),(149,2.4),(81,2.6),(47,1.7),(26,1.83),(12,1.1),(5,1.52),(2,2.24),(1,4.85)])
    gradient=np.clip((Y-14)/802,0,1)
    rim=np.clip(np.maximum(np.abs((X-960)/739),np.abs((Y-443)/407)),0,1.5)
    cold=.28+.64*np.minimum(1,rim)**6
    crystals=edge()
    feathery=(crystals*.464+blur(crystals,.94)*.26+blur(crystals,6.3)*.65)
    veil=np.zeros((H,A,3),np.float32)
    paint(veil,np.broadcast_to(gradient,(H,A)),'98B8C6',.81)
    paint(veil,np.broadcast_to(1-gradient,(H,A)),'659CC3',.93)
    paint(veil,cold,'C8EBF5',.135)
    paint(veil,feathery,'ECFAFF',.66)
    paint(veil,blur(np.clip(crystals*6,0,1),16),'D1EDFF',.38)
    paint(veil,field,'DFEEFA',1/237)
    paint(veil,droplets(),'EFFBFF',.372)
    paint(veil,spot(225,591,245,359),'FF8A42',.23)
    paint(veil,spot(1582,770,295,312),'FEB568',.175)
    paint(veil,spot(849,79,453,181),'7DDEE7',.083)
    return veil
def exterior(src,kind,haze,incense):
    # A high oblique projection would distort an existing panorama. These
    # plates are frontal, centered and only scaled to the window opening.
    source=load(src)[:,:,:3].astype('float32')
    source=cv.resize(source,(1712,963),interpolation=cv.INTER_AREA)
    source=cv.copyMakeBorder(source,6,111,104,104,cv.BORDER_REFLECT_101)
    out=blur(source,.86)
    glow=blur(np.maximum(out-146,0),6.2)
    through=out*.912+glow*.311
    paint(through,incense,'FFB26D',.186)
    paint(through,spot(1633,489,247,571),'405A7B',.066)
    bloom=blur(np.maximum(out-108,0),19)
    scatter=blur(source,21.5)
    mist=haze*.809+scatter*.327+bloom*.284
    # Discrete defocused pin lights give a sense of the scene behind the glass.
    kernel=cv.getStructuringElement(cv.MORPH_ELLIPSE,(33,33)).astype('float32')
    kernel/=kernel.sum()
    glints=cv.filter2D(np.maximum(out-177,0),-1,kernel)
    mist+=glints*.48
    paint(mist,incense,'FFCE83',.255)
    # The candlelight falls on the side of the glass, leaving a legible
    # silhouette around each flame and the striped peppermint stick.
    nd=1-.363*spot(223,690,201,245)-.196*spot(1662,662,234,264)
    mist*=nd[:,:,None]
    mist=np.where(mist<205,mist,205+49*(1-np.exp(-(mist-205)/57)))
    if kind:through*=.867
    return byte(through),byte(mist)
def main():
    meta=json.loads((folder/'casement.json').read_text(encoding='utf8'))
    texture=load(folder/'casement.png')
    if not study:assert texture.shape==(1620,2880,4)
    if texture.shape!=(H,A,4):
        # Premultiply only while downsampling the antialiased edge.
        t=texture.astype(np.float32)
        t[:,:,:3]*=t[:,:,3:]/255
        t=cv.resize(t,(A,H),interpolation=cv.INTER_AREA if t.shape[0]>H else cv.INTER_LINEAR)
        t[:,:,:3]*=255/np.maximum(t[:,:,3:],.05)
        texture=byte(t)
    meta['frame']=uri(texture,97) if not proof else ''
    views=[('极光湖畔',web/'mirrormere.png'),('星灯集市',web/'gala_fair.png'),('圣诞邮车',W/'extra/bridge/0183.png')]
    mist=frosted();gleam=resin(meta)
    meta['scenes']=[]
    for i,(name,src) in enumerate(views):
        dry,wet=exterior(src,i,mist,gleam)
        screen=texture[:,:,3:].astype('float32')/255
        if i==0 or proof:
            # Hand-drawn trail to review contrast at the three different luminances.
            x=np.linspace(0,2*pi,420)
            x0=960-15.44*16*np.sin(x)**3
            y0=406-15.44*(13*np.cos(x)-5*np.cos(2*x)-2*np.cos(3*x)-np.cos(4*x))
            mask=np.zeros((H,A),np.uint8)
            cv.polylines(mask,[np.int32(np.column_stack([x0,y0]))],True,244,44,cv.LINE_AA)
            m=blur(mask.astype('f'),2.1)[:,:,None]/255
            base=dry*(.116+.884*m)+wet*(1-m)*.884
            path(f'look{i}.png',byte(texture[:,:,:3]*screen+(1-screen)*base))
        if not proof:meta['scenes'].append(dict(title=name,winter=uri(dry),steam=uri(wet,95)))
        print(name,flush=True)
    if not proof:
        out=web/'window-stock.js'
        dump(out,'DECEMBER_WINDOW',meta)
        print(out,out.stat().st_size)
if __name__=='__main__':main()

