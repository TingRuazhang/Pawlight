"""The west drawing room, on the very last minute of December.
Timeless clockwork with a cast ring, twelve ruby cabochons and a midnight
blue astronomical plate. The moving hands share this real projection.
"""
from winter_sets import *
import snow_village as village
import snow_kitchen as baking

front=deg(90,0,0)
C0=V((-1.87,0,2.26))
ink=mat("130E21",.386,.2)
indigo=mat('0B2336',.294,.386,.017,'lacquer')
marine=mat('103848',.452,.17,.036)
gilt=mat("F5CF81",.246,.792,.054,'lacquer')
cham=mat('FFF0BB',.271,.739,.071)
old=mat('915325',.286,.661,.013)
claret=mat('690F23',.41,.2,.031,'velvet')
mahogany=wood('51211C')
firwood=wood('132C33')
paper=mat('F8E7C3',.563,.093,.028,'paper')
enamel=mat('E9D1A5',.29,.17,.021,'glaze')
bulb=glow('FFD391',3.65)
numerals=['XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI']
font=B.data.fonts.load('C:/Windows/Fonts/georgia.ttf')
markers=[];visible_lamps=[];flames=[]
def lettering(txt,p,size,m,par=None,angle=0,space=1):
    curve=B.data.curves.new('Engraving','FONT')
    curve.body=txt;curve.font=font;curve.size=size;curve.space_character=space
    curve.align_x='CENTER';curve.align_y='CENTER'
    curve.extrude=.0028;curve.bevel_depth=.00095;curve.bevel_resolution=2;curve.resolution_u=6
    curve.materials.append(m)
    return mob(curve,p,(pi*.5,angle,0),par,'Inlaid '+txt)
def radial(r,a,y=-.44):
    return (sin(a)*r,y,cos(a)*r)
def face():
    root=empty(C0,name='December observatory')
    # Milled stepped profile and brass glazing bead.
    for r,y,h,material,w in [
      (1.931,.138,.717,mahogany,.087),(1.916,-.153,.171,bronzedark,.063),
      (1.871,-.206,.14,gilt,.046),(1.832,-.246,.155,mahogany,.046),
      (1.788,-.29,.119,maroon,.029),(1.732,-.316,.108,brass,.019),
      (1.723,-.352,.083,indigo,.017),(1.591,-.384,.081,old,.016),
      (1.546,-.39,.082,paper,.01),(1.133,-.427,.024,gilt,.013),
      (1.092,-.44,.023,marine,.007),(1.042,-.447,.02,indigo,.006)]:
        cyl((0,y,0),r,h,material,w,root,front,q=160)
    for r,y,b,m in [(1.891,-.247,.018,gold),(1.804,-.337,.011,gilt),(1.774,-.331,.012,brass),
         (1.721,-.396,.012,cham),(1.612,-.401,.012,gold),(1.544,-.432,.027,gilt),
         (1.484,-.433,.0034,bronzedark),(1.167,-.433,.004,old),(1.1,-.447,.014,gold),
         (1.048,-.458,.006,cham),(.914,-.461,.004,brass),(.804,-.462,.0034,gilt),
         (.367,-.462,.006,gold),(.327,-.462,.0025,gilt)]:
        ring((0,y,0),r,b,m,root,front,q=192,sides=8)
    for i in range(120):
        a=tau*i/120
        if i%10:
            b=.021 if i%2==0 else .014
            ball(radial(1.663,a,-.414),b,cham,root,q=8)
        if i%2==0:
            box(radial(1.435,a,-.436),(.019 if i%10==0 else .009,.009,.088 if i%10==0 else .052),ink,.002,root,(0,a,0))
            ball(radial(1.006,a,-.462),.009 if i%10 else .016,gold,root,q=8)
    for i in range(12):
        a=i*pi/6
        # Upright Roman numerals, sitting on a porcelain chapter ring.
        lettering(numerals[i],radial(1.301,a,-.439),.224 if i!=8 else .196,ink,root,space=.986)
        cyl(radial(1.664,a,-.418),.076,.046,gilt,.011,root,front,q=24)
        ring(radial(1.664,a,-.446),.063,.008,cham,root,front,q=32,sides=7)
        ball(radial(1.664,a,-.447),(.055,.027,.055),ruby,root,q=20)
        markers.append(C0+V(radial(1.664,a,-.472)))
        for j in [-1,1]:
            leaf=ball(radial(1.666,a+j*.069,-.409),(.042,.008,.0144),gold,root,q=10)
            leaf.rotation_euler.y=a+.478*j
    # Constellation map. The six-point rose is drawn from fitted triangles.
    for i in range(16):
        a=i*pi/8
        r=.771 if i%4==0 else .544 if i%2==0 else .404
        for sign,m in [(-1,old),(1,gilt)]:
            panel((0,-.466,0),[(0,.376 if i%4==0 else .226),(.061*sign,.278),(0,r)],.008,m,.001,root,(0,a,0))
    sparkle=mat("FFE4A1",.292,.652,.189)
    for j in range(161):
        a=R(0,tau);r=R(.394,.991)
        if j%13==0:star(radial(r,a,-.462),R(.028,.052),cham,root,inner=.256,arms=4)
        else:ball(radial(r,a,-.461),R(.0034,.0116),sparkle,root,q=6)
    for k in range(7):
        line([radial(.855+.031*sin(12*a+k*.098),a,-.466-k*.0004) for a in np.linspace(0,tau,211)],.00183,gilt,root,res=2,bev=1)
    # Bronze pivot rosette is also the origin of the working hands.
    cyl((0,-.479,0),.241,.024,bronzedark,.008,root,front,q=60)
    cyl((0,-.495,0),.218,.026,gilt,.006,root,front,q=60)
    ring((0,-.517,0),.182,.009,brass,root,front,q=64)
    for i in range(16):ball(radial(.145,i*pi/8,-.52),.0118,cham,root,q=7)
    for j in [-1,1]:
        lathe((j*1.345,.04,-2.14),[(.252,0),(.25,.054),(.214,.073),(.18,.139),(.182,.216),(.105,.32),(.161,.38)],gilt,root)
        for pos,h,w,m in [(0,.364,.24,mahogany),(.25,.083,.237,gilt),(.41,.303,.21,mahogany),(.635,.056,.17,old)]:
            box((1.312*j,0,pos-1.794),(.343,h+.285,w),m,.029,root,(0,j*.57,0),n=5)
        for h in range(3):
            radius=1.94+h*.053
            pts=[radial(radius,a*j,-.06) for a in np.linspace(.139,.747,37)]
            line(pts,.021,gold if h!=1 else old,root)
    for w,h,z,m in [(3.633,.13,-2.156,mahogany),(3.487,.043,-2.079,gilt),(3.451,.143,-1.994,mahogany),
                     (3.47,.026,-1.915,gold),(3.262,.154,-1.82,mahogany),(3.176,.029,-1.728,brass)]:
        box((0,.048,z),(w,.769,h),m,.018,root,n=6)
    box((0,-.359,-1.995),(1.26,.067,.196),gilt,.024,root,n=6)
    lettering('DECEMBER   ·   31',(0,-.406,-1.994),.119,indigo,root,space=1.144)
    for sgn in [-1,1]:
        ball((.57*sgn,-.399,-1.992),.018,old,root,q=8)
        bow((1.707*sgn,-.12,-.76),.296,root,deg(0,sgn*16,0),drop=1.1,border=gold)
    # A red French ribbon and the horizontal crown at the top.
    lathe((0,0,1.871),[(.081,0),(.18,.042),(.14,.099),(.107,.152),(.129,.182),(.091,.204)],gilt,root)
    ring((0,.039,2.181),.209,.027,brass,root,front,q=64)
    bow((0,-.063,2.041),.452,root,drop=.939,border=gilt)
    return root
maroon=mat('651726',.33,.16,.03,'lacquer')


def new_moon():
    # The long window looks over a little hollow in the mountains. Its
    # centre is kept clear of bright lamps, so the visitor can write here.
    village.northern_sky((-16.474,40,8.739,.647),starcount=886)
    for j in range(3):
        ridge(37-6.02*j,2.053-.576*j,glow(["2B446B","123251","0B2039"][j],.811),.56+j)
    box((0,13,-2.523),(83,34,.707),snow)
    for i in range(13):
        x=-12.81+i*2.281
        village.house((x,R(9.813,12.746),-2.116),R(.489,.673),R(-26,18),i%6,True,0,i%2)
    for i,(x,y,sc,rot) in enumerate([(1.58,6.42,.651,-18),(3.487,7.27,.593,14),(5.59,6.781,.684,19)]):
        village.house((x,y,-2.116),sc,rot,i+1,True,2,1)
    village.church((6.518,13.239,-1.827),.413,-16)
    for i in range(24):
        j=R(-11,11)
        h=R(2.747,6.17) if j<.029 or j>5.517 else R(1.502,2.464)
        snowfir((j,R(4.713,6.836),-2.09),h,shape=i%3,wide=1.09)
    snowfir((-.517,3.519,-2.011),6.954,wide=1.09)
    snowfir((6.92,4.939,-2.011),7.979,wide=1.018)
    lamp((0,2.871,6.244),626,'83B4FF',9.515,(0,7,0))
    for j in range(2):
        p=swag((-5.974,1.666+j*.24,5.854-j*.677),(5.784,1.666+j*.24,5.521+j*.061),.385+j*.179,42)
        fairy(p,46-7*j,.027+j*.007,drop=.054)
    # Thin brass reveals and a tied-back velvet curtain.
    for x in [-5.512,-1.518,5.326]:
        box((x,1.921,2.51),(.192,.273,6.788),firwood,.021)
        for a in [-1,1]:
            box((x+.087*a,1.764,2.51),(.014,.019,6.788),gilt,.003)
    for sign in (-1,1):
        for j in range(10):
            x=sign*(4.647+.13*j)
            line([(x-sign*.328,.989,5.777),(x-sign*.216,.947,5.016),
                  (x+sign*.214,.843,3.248),(x+sign*.249,.89,2.104),
                  (x-sign*.049,.835,-.714)],.108,claret)
        f=swag((4.931*sign,.889,5.394),(.019*sign,1.023,5.519),.411,24)
        garland(f,.247,density=.728,detail=0)
        bow((4.504*sign,.456,4.786),.512,rot=deg(0,sign*12,0),drop=1.368,border=gilt)
        for j in range(3):
            x=(3.956+j*.366)*sign
            y=.496-.19*j
            z=4.2-.225*j
            line([(x,y,5.129),(x,y,z)],.0067,brass)
            sz=[.18,.134,.211][j]
            ball((x,y,z),sz,[ruby,gilt,maroon][j],q=30)
            cyl((x,y,z+sz),sz*.252,.065,brass,.004,q=20)
            ring((x,y,z),sz+.002,.005,brass,q=64)
            for a in range(9):
                o=V((x,y,z))+V(radial(.686*sz,a*tau/9,-sz*.734))
                ball(o,.009,cham,q=8)

def still_life():
    for i in range(8):
        box((0,-2.86+i*.667,-.095),(15.2,.666,.268),[walnut,trim,mahogany][i%3],.015)
    # Two chased brass candlesticks and a short votive.
    for x,y,z,h,w in [(-4.14,-.161,1.418,.86,.129),(.323,.126,.762,.79,.118),(.734,-.271,.328,.553,.151)]:
        lathe((x,y,.04),[(.296,0),(.302,.046),(.218,.085),(.146,.16),
              (.056,.19),(.072,.41*z+.141),(.061,z-.107),(.191,z-.043),(.176,z)],gilt)
        for k,r in [(.206,.088),(.39*z+.174,.103),(z-.115,.112)]:
            if k<z-.08:ball((x,y,k+.038),(r,r,.068),brass,q=16)
        l=Q.candle((x,y,z+.04),h,lit=True,r=w)
        l.scale.z=1.092
        p=V((x,y,z+.04+(h+.087)*1.092))
        flames.append(p)
        lamp(p,12.631,'FF953F',.192)
    Q.gift((4.193,.467,.039),(.94,.948,1.031),firwood,gilt,angle=-9,style=1)
    Q.gift((3.86,-.328,.039),(1.05,.891,.61),maroon,gilt,angle=12)
    Q.gift((3.136,-.697,.039),(.666,.639,.395),ivory,claret,angle=-15)
    for a,b,y in [(-4.854,-3.63,-.423),(-.249,1.736,-.747),(2.694,4.48,-1.02)]:
        garland(straight((a,y,.167),(b,y-.204,.104),16),.226,density=1.1,detail=1)
    baking.cane((3.871,-1.007,.294),1.207,rot=deg(-15,19,-16))
    for i in range(5):
        x=[-3.626,-3.741,.618,1.53,2.911][i]
        y=R(-1.346,-.992);r=[.16,.124,.194,.103,.119][i]
        ball((x,y,r+.04),r,[ruby,ballgold,ruby,ballgold,ruby][i],q=32)
        ring((x,y,r+.04),r,.003,gilt,rot=deg(34,i*53,11))
    path=[]
    for i in range(72):
        t=i/71
        p=V((-4.934+9.589*t,-1.017-.522*cos(t*tau*2.092),.077))
        path.append(p)
        if i%2==1:
            ball(p,.033,pick(lights),q=8)
            visible_lamps.append(p)
    line(path,.0064,bronzedark)
    for x in [-3.217,1.53,3.307]:lamp((x,-1.396,.493),9.35,'FF9B42',.271)

def decor():
    face()
    new_moon()
    still_life()
    expose('8CAADF',.237,.044)
    lamp((-5.433,-4.082,5.65),394,'FFE3AC',3.167,(-1.84,0,2.329),rect=1.261)
    lamp((2.196,-2.735,4.689),192,'FFD8A1',1.18,(-2,0,1.994),rect=3.78)
    lamp((-2.277,-4.712,-.397),48.8,'FFF4DD',3.4,(-1,0,2.059),rect=.657)
    lamp((.523,.791,4.251),176,'9DCEFF',3.526,(-1.71,-.11,1.12))
    lamp((-2.598,-.933,5.191),77,'FF962D',2.944,(-2,.13,2.736),rect=.436)
    lamp((4.451,-2.312,2.142),83,'FFB36B',2.041,(3.469,0,.531))

def build():
    decor()
    camera((0,-11.33,2.38),(0,0,2.38),41.8,.56,(C0.x,-.445,C0.z))
    B.context.view_layer.update()
    pivot=C0+V((0,-.55,0))
    save_meta('clock',dict(center=px(pivot),unit=round(px(pivot+V((1,0,0)))[0]-px(pivot)[0],4),
                 marks=[px(v) for v in markers],candles=[px(v) for v in flames],
                 lamps=[px(v) for v in visible_lamps]))
    plate('clock')

