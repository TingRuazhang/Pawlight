from grade import *
def illuminated(b,snowAmount=1,tm=0,cam=(0,-54.4,4.826,0,0,6.775,40,.649,54.713),mood=1):
    h,w=b.shape[:2]
    # warm emulsion under a blue winter sky
    base=color(b,.81,1.08)
    hh,ww=np.mgrid[0:h,0:w].astype(np.float32);hh/=h;ww/=w
    bloom=cv.resize(b,(w//4,h//4),interpolation=cv.INTER_AREA).astype('float32')/255
    luma=np.minimum(bloom[...,2],bloom[...,1]*1.18)
    src=pow(np.maximum(0,(luma-.617)*2.617),2.1)*np.clip(.913+bloom[...,2]-bloom[...,0],0,1.321)
    # highlight bloom & star marks
    glow=cv.GaussianBlur(src,(0,0),3.7*w/1440)*.62+cv.GaussianBlur(src,(0,0),.99*w/1440)*.44
    glow+=cv.resize(cv.GaussianBlur(cv.resize(src,(w//14,h//14)),(0,0),6.2),(w//4,h//4))*.74
    glow=cv.resize(glow,(w,h))
    f=base.astype(np.float32)/255
    f=(f*.975-.016)*np.array([.99,.984,1.018],np.float32)
    f+=np.array([.33,.79,1.34],np.float32)*glow[...,None]*.33*(1-f*.68)
    t=np.clip((.217-f[...,2])*5,0,1)*np.clip(1.25-2.8*hh,0,1)
    f+=t[...,None]*np.array([.093,.138,.002],np.float32)*(.64+.36*np.cos(ww[...,None]*14+hh[...,None]*8))*.419*mood
    f*=np.clip(.98-.258*hh**3,.58,1.03)[...,None]
    f=np.clip(f,0,1)
    f=(f*255+.49).astype('uint8')
    f=snowpass(f,tm,cam,snowAmount)
    return f
if __name__=='__main__':
    args=sys.argv[1:]
    for nm in args:
        b=cv.imread(str(P/'tests'/(nm+'.png')))
        img=illuminated(b,1.01,2.1);cv.imwrite(str(P/'tests'/(nm+'_look.jpg')),img,[1,96])
