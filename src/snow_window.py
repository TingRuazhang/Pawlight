"""The right-hand casement. Transparent camera pass in front of the glass.
All candles, ornaments and ropes of greenery are modelled in room coordinates.
A small coordinate file gives the browser the exact wick and mug projections.
"""
from winter_sets import *
import snow_kitchen as K

amber=mat('C58A41',.268,.712,.02,'lacquer')
gilt=mat('F8D997',.247,.728,.082,'lacquer')
claret=mat('781523',.379,.14,.026,'velvet')
teak=wood('573026')
sill=wood('733D28')
polish=wood('9A5730')
dust=mat('FFDDB7',.56,.04,.031,'clay')
wick=mat('301711',.709)
warmspots=[];tap=[]

def jamb():
    for s in (-1,1):
        for x,m,r,y,d,b in [(2.41,teak,.4,.139,.361,.034),(2.201,polish,.064,.045,.243,.015),
                (2.169,amber,.015,-.085,.019,.005),(2.14,teak,.049,.054,.107,.008),
                (2.116,gilt,.012,-.022,.032,.005),(2.414,claret,.161,-.066,.149,.018),
                (2.303,gilt,.012,-.069,.037,.005)]:
            box((x*s,y,1.3),(r,d,3.8),m,b,n=5)
        for i in range(10):
            z=.18+i*.244
            ball((s*2.235,-.053,z),(.0095,.005,.0095),gilt,q=10)
        # A slender secondary panel and brass glazing bead at the edge.
        for x,y,z0,d,w,m in [(1.98,.09,1.09,.11,.08,teak),(1.953,.026,1.09,.026,.015,polish),
               (1.977,.024,1.09,.031,.023,amber),(2.006,.026,1.09,.027,.02,polish)]:
            box((x*s,y,z0),(w,d,3.1),m,.004)
        # A quarter of a quatrefoil, picked out in old gold.
        for scale,m,r,y in [(1,teak,.048,.077),(.94,gilt,.012,.02),(.887,polish,.021,.054)]:
            pts=[(s*(1.97-.50*scale*(1-cos(a))),y,2.369-.54*scale*(1-sin(a))) for a in np.linspace(0,pi*.5,32)]
            line(pts,r,m,res=3,bev=4)
    for z,b,t,d,m in [(.09,.094,.1,.326,teak),(.03,.12,.19,.373,teak),(.147,.045,.024,.234,polish),
         (.18,.08,.019,.113,gilt),(.203,.09,.04,.107,teak),(2.397,.092,.271,.296,teak)]:
        box((0,b,z),(4.451,d,t),m,.008)
    for i,c in enumerate(('874B2E','83402C','83462B','844428','7F4228','773A24','874A32')):
        y=.03-.211*i
        box((0,y,-.066),(7.7,.211,.132),wood(c),.005,n=5)
    for d in (0,-.974,-1.02):
        box((0,d,.001),(6,.016,.005),amber,.002)

def lights():
    # A catenary with one light set into each individual socket.
    for s in [-1,1]:
        leaves=[(s*(2.315-u*1.391),-.126+.027*sin(u*pi),1.832+.71*(1-(1-u)**1.77)) for u in seqspace(36)]
        garland(leaves,.196,density=1.5,balls=True,bulbs=False,detail=2,swagdir=-1)
        for j in range(45):
            t=R(.066,.89);i=int(t*34)
            pt=V(leaves[i])+V((R(-.12,.12),R(-.25,-.139),R(-.085,.108)))
            r=R(.014,.047)
            ball(pt,r,pick([ruby,ballgold,ruby,porcelain]),q=13)
            if j%13==0:lamp(pt+V((0,-.08,0)),.72,'FFBB6D',.11)
        # Inverted pine tips emerge at the crown rather than a straight cut edge.
        for i in range(14):
            x=s*(2.114+R(0,.27))
            z=2.354-i*.079
            sprig((x,-.065,z),(-s*R(.047,.354),-.06,-R(.142,.347)),None,i%4,1160,'pine',R(-1,1))
        bow((s*1.884,-.387,2.166),.303,rot=deg(0,s*13,0),drop=1.16,border=gilt)
        for j in range(2):
            x=s*(1.46+.263*j);z=(1.666-.155*j)+.04*(s+1)
            line([(x,-.143,2.6),(x,-.143,z+.13)],.0046,gilt)
            ring((x,-.143,z+.131),.032,.0068,gilt,rot=frontal,q=26)
            if j==0:
                star((x,-.143,z),.129,gilt,rot=deg(0,7*s,0),inner=.46,depth=.217,edge=.028)
                star((x,-.163,z),.091,claret,rot=deg(0,7*s,0),inner=.41,depth=.058,edge=.023)
                ball((x,-.177,z),.016,softgold)
            else:
                ball((x,-.143,z),.096,ruby,q=36)
                T.flake((x,-.238,z),.055,None,gilt)
                cyl((x,-.143,z+.091),.027,.031,amber,.003)
        for j in range(2):
            a=s*2.38;b=s*(.975-.447*j)
            points=swag((a,-.307,1.486+.323*j),(b,-.251,2.605),.182+.131*j,58,-.045)
            line(points,.0046,bronzedark,res=3,bev=2)
            for i in range(15):
                f=.021+i*.0675;r=R(.011,.018)
                p=V(points[int(57*f)])
                beam(p,p+V((0,0,-.029)),r*.5,amber,q=9)
                center=p+V((0,0,-.038))
                ball(center,(r,r,r*1.24),pick(F.lights),q=12)
                warmspots.append(center)
    # Pine and the odd winter berry resting on the sill.
    for s in (-1,1):
        for i in range(14):
            x=s*(2.23+R(-.17,.07))
            sprig((x,-.11-R(0,.5),.104),(-s*R(.253,.554),R(-.263,.08),R(-.069,.207)),None,i%4,910,'pine',R(-1,1))
        for i in range(20):
            ball((s*R(1.851,2.149),R(-.632,-.381),R(.087,.25)),R(.022,.052),pick([ruby,ruby,ballgold]),q=12)

def pillar(p,s,red):
    root=empty(p,scale=s)
    # Turned foot and a little pool of melted wax in the dished candle top.
    lathe(zero,[(.174,0),(.191,.014),(.188,.029),(.165,.033),(.113,.066),(.112,.105),
        (.166,.117),(.171,.146),(.155,.153),(.145,.141)],amber,root,seg=88)
    ring((0,0,.026),.188,.005,gilt,root,q=72)
    col=mat('981425' if red else 'FFE4B7',.48,.013,.112,'clay')
    lathe(zero,[(.136,.119),(.138,.134),(.138,.425),(.135,.462),(.116,.47),(.074,.455),(.018,.445),(.001,.445)],col,root,seg=84)
    cyl((0,0,.451),.07,.006,mat('FFC776',.31,.1,.44),.002,root)
    for j in range(10):
        a=j*.628+.212;h=R(.013,.082)
        a0=V((.129*sin(a),.129*cos(a),.463));p0=a0+V((.007*sin(a),.007*cos(a),-h))
        line([a0,a0.lerp(p0,.4)+V((.004*sin(a),.004*cos(a),.003)),p0],.011,col,root,rad=[.93,.79,.548])
        ball(p0,.0078,col,root,q=7)
    for z in [.173,.186,.381]:
        ring((0,0,z),.138,.0036,gilt,root,q=65)
    T.flake((0,-.138,.28),.061,root,gilt)
    line([(0,0,.445),(-.003,0,.476),(.006,0,.496)],.0045,wick,root)
    lathe((0,0,.473),[(.006,0),(.02,.021),(.017,.051),(.009,.081,-.004),(.001,.117,.009)],
          glow("FF9E31",3.17),root,seg=22)
    lathe((0,-.014,.476),[(.005,0),(.012,.022),(.009,.048,-.002),(.001,.074)],glow('FFE695',7.4),root,seg=18)
    lamp((0,-.021,.535),1.959*s*s,'FFAB41',.081,par=root)
    tap.append(V(p)+V((0,-.012,.527))*s)

def sill_life():
    pillar((-1.764,-.252,.003),1.44,False)
    pillar((-1.391,-.325,.003),.936,True)
    pillar((-1.937,-.705,.003),.67,False)
    item=(-1.579,-.675,.113)
    ball(item,.113,ruby,q=36)
    T.flake((-1.581,-.784,.111),.065,None,gilt)
    for i in [-1,1]:
        ring(item,.106,.005,gilt,rot=deg(i*25,3,7),q=48)
    cyl((-1.579,-.675,.228),.032,.031,gilt,.004)
    ring((-1.579,-.675,.27),.027,.0056,gold,rot=frontal)
    # A woven linen runner along the right, and an evergreen mug on its own saucer.
    fabric=empty((1.89,-.59,.005),rot=deg(0,0,-12))
    box(zero,(1.463,.885,.013),Q.mulberry,.006,fabric)
    for pos in [-.662,-.641,-.603,.213,.241,.616]:
        box((pos,0,.008),(.012,.884,.004),Q.cloth2,.001,fabric)
    for h in [-.411,-.366,.369]:
        box((0,h,.009),(1.461,.013,.004),Q.cloth2,.001,fabric)
    for j in range(54):
        line([((j-26.5)*.0262,-.44,.005),((j-26.5)*.0262+R(-.01,.01),-.495,.001)],.0059,Q.cloth1,fabric)
    tray=(1.528,-.456,.02)
    lathe(tray,[(.236,0),(.299,.013),(.384,.044),(.391,.058),(.383,.063),(.322,.049),(.236,.043),(.0,.043)],porcelain,seg=96)
    ring((1.528,-.456,.076),.381,.0065,gilt,q=96)
    m=K.cocoa((1.528,-.456,.066),1.963,deg(0,0,-8))
    # A little baked star, orange slice and cloves.
    K.snowcookie((1.205,-.861,.055),.19,rot=deg(-83,0,-7))
    K.satsuma((1.358,-.938,.028),.143,deg(5,-9,-33))
    K.mint_disc((-1.167,-.556,.025),.109,None,deg(-90,0,-18))
    K.snowcookie((-1.257,-.724,.061),.152,rot=deg(-84,0,9))
    for x,y,z in [(1.168,-.607,.034),(1.05,-.764,.02),(-1.152,-.943,.019)]:
        for i in range(7):
            a=tau*i/7
            ball((x+.036*sin(a),y+.036*cos(a),z),(.015,.043,.014),K.darkbake,rot=deg(0,0,-i*360/7),q=12)
            ball((x+.042*sin(a),y+.042*cos(a),z+.009),(.008,.015,.007),K.toast,rot=deg(0,0,-i*360/7),q=12)
        ball((x,y,z),.014,K.toast,q=9)
    for j in range(134):
        x=R(1.043,1.763)*(-1 if j%2 else 1);y=R(-.998,-.701);z=.018 if x>1.201 else .005
        ball((x,y,z),R(.0012,.0055),pick([K.crisp,K.toast,K.icing]),q=5)
    return m

def build():
    rng.seed(272701)
    expose('84A4DA',.31,.244)
    alpha()
    jamb();lights();m=sill_life()
    lamp((1.37,-2.163,2.98),69,'FFE9CB',2.827,(1.514,-.307,.275))
    lamp((-2.35,-1.774,1.25),37,'FFC184',1.803,(-1.093,.26,.7))
    lamp((0,2.752,3.45),219,'729FEB',3.3,(0,0,.22))
    lamp((2.26,.89,1.257),42,'F9DECA',1.733,(1.56,-.32,.113))
    for s in (-1,1):
        lamp((1.649*s,-1.081,2.18),16,'FFB972',1.12,(1.876*s,0,2.07))
    camera((0,-6.92,1.93),(0,0,1.024),52,3.861,(0,-.349,.528))
    B.context.view_layer.update()
    record=dict(tea=px(m.matrix_world@V((0,0,.244))),candles=[px(p) for p in tap],
                lamps=[px(p) for p in warmspots])
    save_meta('casement',record)
    plate('casement')

