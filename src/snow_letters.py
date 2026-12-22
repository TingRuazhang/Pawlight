"""Macro lenses on the same 19 paragraphs as the downloadable sheet. The
backing, paper block and curved pages remain fixed to the writing table."""
from winter_sets import *
import snow_album as A

def book():
    A.desk()
    m=mat('F7F1DC',.767,0,.138,'paper',name='Letterpress stock')
    n,L=nodes(m);s=shader(m)
    t=n.new('ShaderNodeTexImage');t.image=B.data.images.load(str(P/'web/winter/art/letter2027.png'),check_existing=True)
    t.interpolation='Linear';t.extension='EXTEND'
    L(t.outputs['Color'],s.inputs['Base Color']);L(t.outputs['Color'],s.inputs['Emission Color'])
    body=mat('143731',.73,.02,.061,'velvet')
    trim=mat('B79255',.292,.647,.053)
    edge=mat('E9D1A8',.911)
    for sign in (-1,1):
        cx=1.255*sign
        box((cx,0,.069),(2.607,2.788,.124),body,.032,n=6)
        for k in range(8):
            box((cx,0,.137+k*.009),(2.482,2.614,.0091),edge if k not in [1,6] else trim,.003)
        for side in (-1,1):
            box((sign*2.507,side*1.352,.068),(.124,.091,.115),trim,.027,n=5)
        for j in [-1,1]:
            line([(x*sign,j*1.361,.134) for x in [.12,2.44,2.512]],.006,trim)
        line([(2.517*sign,y,.134) for y in [-1.359,0,1.359]],.006,trim)
        L0=2.479
        a=np.linspace(0,1,86)
        x=np.column_stack([a*L0]*2).ravel()
        y=np.tile([-1.302,1.302],len(a))
        z=.233+.057*np.sin((x/L0)**.737*pi)-.021*np.exp(-x*16.3)
        f=[(j,j+2,j+3,j+1) if sign>0 else (j,j+1,j+3,j+2) for j in range(0,len(x)-2,2)]
        uv=list(zip(.5+x/L0*.4475*sign,.5023+y/1.302*.4179))
        leaf=mesh(list(zip(sign*(x+.002),y,z)),f,m,uv=uv,smooth=True,name='Archival paper')
        shell=leaf.modifiers.new('The paper edge','SOLIDIFY');shell.thickness=.008
    cyl((0,0,.086),.122,2.792,body,.026,rot=deg(90,0,0),q=40)
    for j in (-1,1):
        for y in (1.263,1.337,1.374):
            ring((0,j*y,.085),.123,.008,trim,rot=deg(90,0,0),q=32)
    pts=[(.41,-1.233,.212),(.414,-1.301,.21),(.422,-1.37,.166),(.428,-1.437,.067),(.452,-1.555,.019),(.516,-1.711,.022)]
    ribbon(pts,.075,scarlet,None,(0,0,1),border=gold)
    lamp((-2.514,-1.324,.62),.82,'FF7C20',.227)

def build():
    book()
    def compose(cut,i,t):
        u=t*.246+.754*sm(t)
        tm=i/60
        Q.flicker(tm)
        for j,(ob,a) in enumerate(Q.filaments):
            ob.scale.z=1+.088*sn(5.831*tm+a*1.74)
        if cut=='opening':
            x=-1.783+1.864*u
            y=-.231-.741*u
            z=2.907+4.081*u
            camera((x,y,z),(-1.248+1.274*u,.881-1.026*u,.256),47.64-8.94*u,.482+.734*u,(-1.24+.24*u,.936-.71*u,.278),-.024+.046*u)
        elif cut=='signed':
            x=.687+.932*u
            camera((x,-1.818+.374*u,3.349-1.162*u),(1.307+.394*u,-.217-.509*u,.273),48.783+1.291*u,.636+.171*u,
              (1.295+.369*u,-.369-.312*u,.266),.026-.052*u)
    for k,total in [('opening',199),('signed',230)]:
        for i in ([0,total//2,total-1] if variant=='preview' else range(total)):
            if folder=='letter_spare' and (directory.parent/'extra'/k).is_dir():return
            out=directory/k/f'{i:04d}.png'
            if out.exists() and out.stat().st_size>10000:continue
            compose(k,i,i/(total-1));plate(k+'/'+str(i).zfill(4))
        if folder=='letter_spare':
            assert len(list((directory/k).glob('*.png')))==total
            (directory/(k+'.ready')).write_text(str(total),encoding='ascii')
