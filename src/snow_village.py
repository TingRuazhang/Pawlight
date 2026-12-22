"""Snowy Tyrolean town architecture shared by the belfry and the railway viaduct."""
from winter_sets import *
import lodge as L

butter=mat("FFE4AD",.719,kind='clay')
warmbrick=mat("A0463D",.692,kind='clay')
slateblue=mat("43658C",.748,kind='clay')
straw=mat("E5A76A",.64,kind='clay')
sage=mat("4C766F",.73,kind='clay')
chocolate=wood("542E22")
shingle=wood("3A2732")
plaster=[warmbrick,straw,sage,butter,slateblue,wood('824635')]
darkglass=gloss('263B61')
honey=glow('FFC267',3.42)
goldglass=glow('FFAC50',2.791)
ambers=[glow("FFDA79",3.42),honey,goldglass,glow("FF932D",2.55)]
lanterns={}
def northern_sky(moon,dist=52,skyhigh=36,starcount=644):
    sky=gradient("6A8BBC","030B27",.97,mid=(.455,"15457A"))
    invisible(box((0,dist,skyhigh*.5-5),(172,.38,skyhigh+10),sky))
    scatter=Scatter([glow("ADD6FF",1.24),glow("F3FEFF",1.683),glow("FFF9D1",3.55)])
    for i in range(starcount):
        z=R(0,skyhigh+1)
        x=R(-50,50)
        scatter.dot((x,dist-1,z),R(.014,.049),rng.randrange(3))
    invisible(scatter.obj(smooth=True))
    for k in range(14):
        x=R(-28,28);z=R(4,skyhigh*.674)
        invisible(star((x,dist-1.6,z),R(.064,.142),glow("CDD9EB",3.18),inner=.21,arms=4))
    x,y,z,r=moon
    m=mat("FFF9DE",.801,emit=2.49,name="Winter Moon")
    n,link=nodes(m)
    ns=n.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value=5.8
    ns.inputs['Detail'].default_value=7
    ramp=n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color=rgb('ADB8CF');ramp.color_ramp.elements[1].color=rgb("FFF7DF")
    link(ns.outputs[0],ramp.inputs[0]);link(ramp.outputs[0],shader(m).inputs['Emission Color'])
    invisible(ball((x,y,z),r,m,q=56))
    return (x,y,z)

def make_window(p,r,h,par,lit=True,turn=0,arched=False,detail=1,cl=None):
    f=empty(p,par,deg(0,0,turn))
    m=cl or (pick(ambers) if lit else darkglass)
    if arched:
        S.archm(zero,r+.064,h,.073,walnut,f,.022)
        S.archm((0,-.041,.033),r,h-.023,.041,m,f,0)
        S.vous((0,-.078,0),r,h,par=f,rad=.029,m=chocolate)
        beam((0,-.089,h),(0,-.089,h+r),.023,trim,f,q=8)
        for t in [-.73,.73]:
            beam((0,-.083,h),(r*sin(t),-.083,h+r*cos(t)),.015,trim,f,q=6)
    else:
        box((0,0,h*.5),(r*2+.123,.069,h+.138),trim,.026,f)
        box((0,-.056,h*.5),(r*2,.044,h),m,.014,f)
    for t in [.49,1]:
        box((0,-.081,h*t),(2*r+.076,.036,.039),walnut,.006,f)
    box((0,-.081,h*.5),(.041,.032,h),walnut,.006,f)
    if detail:
        box((0,-.047,-.059),(2*r+.299,.263,.077),walnut,.016,f)
        box((0,-.069,-.01),(2*r+.303,.248,.072),snow,.032,f)
        if not arched:
            for s in [-1,1]:
                box((s*(r+.119),-.041,.5*h),(.143,.046,h+.098),Q.shade,.012,f)
                for k in range(5):box((s*(r+.118),-.073,h*(.12+k*.193)),(.145,.033,.031),green,.004,f)
    return f

def house(pos,scale=1,rot=0,color=0,lit=True,detail=0,kind=0,custom=None):
    root=empty(pos,rot=deg(0,0,rot),scale=scale,name='Chalet')
    h=1.514 if kind==0 else 2.309
    base=plaster[color%len(plaster)]
    g=[(-1.22,0),(1.22,0),(1.22,h),(0,h+1.388),(-1.22,h)]
    panel(zero,g,1.966,base,.024,root)
    for sg in (-1,1):
        for y in [-.993,.993]:box((sg*1.173,y,h*.501),(.092,.096,h),chocolate,.009,root)
        for y in [-.391,.398]:
            make_window((1.219*sg,y,.572),.193,.571,root,lit,90*sg,detail=0,cl=custom)
        for m,wid,thick,up,dep in [(shingle,2.067,.162,-.032,2.433),(snow,2.093,.165,.132,2.444)]:
            box((.686*sg,0,h+.64+up),(wid,dep,thick),m,.071,root,deg(0,sg*48.6,0))
        for y in [-1.216,1.216]:
            bar((0,y,h+1.412),(sg*1.409,y,h-.133),.098,.097,trim,.022,root)
        if detail>0:
            for j in range(10):
                a=j*.147
                ball((sg*a,-1.194,h+1.557-1.13*a),(.169,.117,.112),snow,root,q=10)
            fairy([(0,-1.285,h+1.437),(sg*.722,-1.285,h+.622),(sg*1.399,-1.285,h-.136)],13,.033,root,drop=.027,sockets=False)
        make_window((sg*.726,-.994,.543),.237,.625,root,lit,arched=(detail>=2),detail=detail,cl=custom)
        if kind:make_window((sg*.696,-.994,1.593),.219,.541,root,lit,detail=0,cl=custom)
        beam((sg*.122,-1.049,h+1.064),(sg*.961,-1.049,h+.083),.055,walnut,root,q=8)
    for z in [.208,h+.024]:
        box((0,-.996,z),(2.419,.121,.092),chocolate,.009,root)
    if kind:box((0,-.991,1.393),(2.49,.18,.107),trim,.016,root)
    cyl((0,-1.014,h+.546),.324,.114,chocolate,.016,root,frontal,36)
    cyl((0,-1.079,h+.546),.269,.052,custom or (honey if lit else darkglass),.023,root,frontal,36)
    ring((0,-1.113,h+.546),.27,.024,brass,root,frontal,q=38)
    for a in range(4):
        t=a*pi*.25
        bar((.268*cos(t),-1.106,h+.546+.268*sin(t)),(-.268*cos(t),-1.106,h+.546-.268*sin(t)),.025,.032,trim,.006,root)
    S.archm((0,-1.019,.025),.325,.826,.091,trim,root,.021)
    S.archm((0,-1.084,.034),.264,.8,.076,cran if color!=0 else green,root,.023)
    box((0,-1.146,.681),(.306,.057,.414),custom or (goldglass if lit else darkglass),.021,root)
    for j in range(2):
        box((0,-1.184,.681),(.027,.041,.417) if j==0 else (.319,.041,.025),walnut,.008,root)
    ball((.205,-1.137,.389),.04,brass,root,q=9)
    box((.68,.364,h+.955),(.298,.358,1.279),warmbrick,.018,root)
    for up,c in [(1.543,trim),(1.618,snow)]:box((.68,.364,h+up),(.386,.431,.11),c,.047,root)
    if detail>=1:
        for i in [-1,1]:
            box((0,-1.21,.106+i*.059),(.764-.074*i,.529-.154*i,.117),S.shale,.013,root)
        bow((0,-1.197,1.055),.229,root,border=gold,drop=.533)
        garland(swag((-1.193,-1.17,h+.083),(1.194,-1.17,h+.083),.292),.072,root,density=.706,detail=0)
        for x in [-1,1]:lampion((x*.982,-1.221,.121),.337,root,False)
        if lit:lamp((0,-1.601,.946),25*scale*scale,"FF9A4E",.651,par=root)
    return root

def church(p,scale=1,rot=0):
    root=empty(p,rot=deg(0,0,rot),scale=scale,name="Saint Nicholas chapel")
    box((0,.395,1.547),(3.615,3.588,3.06),butter,.05,root)
    for s in [-1,1]:
        for y in [-.789,.447,1.681]:
            make_window((s*1.811,y,.971),.323,1.118,root,True,s*90,True,0)
        panel((0,.444,3.025),[(-1.814,0),(0,1.987),(1.814,0)],3.77,sage,.034,root)
        for m,dx in [(S.slate,0),(snow,.169)]:
            box((s*1.038,.386,3.947+dx),(3.026,4.52,.184),m,.047,root,deg(0,sgn_angle(s),0))
        make_window((s*1.279,-1.436,.883),.318,1.251,root,True,0,True,1)
    box((0,-1.623,2.739),(1.544,1.464,5.511),butter,.028,root)
    for i,m in enumerate([walnut,green,snow]):box((0,-1.623,5.324+i*.139),(1.86+i*.093,1.895+i*.08,.176),m,.035,root)
    for i in [-1,1]:
        make_window((i*.335,-2.374,3.91),.179,.851,root,True,0,True,0)
        make_window((i*.778,-1.628,3.91),.251,.712,root,True,i*90,True,0)
    S.archm((0,-2.384,.088),.556,1.221,.138,trim,root,.042)
    S.archm((0,-2.476,.087),.468,1.183,.121,green,root,.035)
    S.vous((0,-2.566,.079),.524,1.216,par=root,rad=.037,m=honey)
    clock=Q.clock((0,-2.403,2.754),.493,root)
    for m,h,r in [(S.slate,0,1.401),(snow,.115,1.35)]:
        lathe((0,-1.623,5.611+h),[(r,0),(.884,.292),(.216,2.225),(.023,2.924)],m,root,deg(0,0,45),4,smooth=False)
    for i in range(4):
        a=tau*i/4+.785
        fairy([(1.281*cos(a),-1.623+1.281*sin(a),5.769),(.82*cos(a),-1.623+.82*sin(a),6.098),(0,-1.623,8.678)],17,.039,root,drop=.009,sockets=False)
    ball((0,-1.623,8.66),.097,gold,root)
    star((0,-1.623,8.856),.218,pick(lights),root)
    return root
def sgn_angle(s):return 47.8*s

