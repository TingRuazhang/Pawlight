from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from craft import *
import craft as C
motion=[]
def anim(fn):
    motion.append(fn);return fn
def cloth(a,b,r,m,par,tip=None):
    v=V(b)-V(a);h=v.length;r2=tip or r*.9
    return lathe(a,[(r*.44,-.54*r),(r*.85,-.37*r),(r*.97,0),(r*1.03,h*.36),(r2,h*.85),(r2,h*.98),(r2*.75,h+.04)],m,par,v.to_track_quat('Z','Y'),24)
def figure(p,girl,season,tilt,turn=0,pose='stand',size=1):
    g=girl
    seated=pose=='sit'
    person=empty(p,rot=deg(0,0,turn),name='June' if g else 'Rowan',scale=size)
    foot=.0;hip=.53 if seated else .78
    body=empty((0,0,hip),person,deg(-4 if seated else 0,tilt*.28,0))
    red=wool('C11B28');milk=wool('FFF1D1');skin=mat('FFB789',.68,kind='soft')
    dark=mat('432630',.43,kind='clay');sole=mat('9C6444',.52)
    hair=felt('51272B' if g else '211B25');hair2=felt('723631' if g else '33222A')
    coat=wool((('D93238','17455B'),('FFF0C4','2A6377'),('A52D23','103949'),('B71E2E','114359'))[season][0 if g else 1])
    pants=felt('73402A' if g else '263549')
    trim=mat(('FFBF83' if g else '94BDB8'),.59,kind='felt')
    for s in (-1,1):
        a=(s*.151,0.,hip);k=(s*.157,.47 if seated else (.07 if s==1 else -.012),hip-.015 if seated else hip*.52)
        f=(s*.17,.50 if seated else (.12 if s==1 else -.05),.145)
        cloth(a,k,.139,pants,person,.12);cloth(k,f,.12,pants,person,.098)
        shoe=empty(f,person,deg(0,0,(-12 if g else -8)*s))
        ball((0,.041,-.013),(.123,.177,.118),dark,shoe)
        box((0,.047,-.093),(.247,.36,.078),sole,.036,shoe)
        cyl((0,0,.048),.118,.16,dark,.034,shoe)
        ring((0,0,.105),.116,.012,sole,shoe)
        box((0,-.116,.035),(.028,.016,.079),sole,.006,shoe)
    # tailored coat, taper to a turned placket
    hem= -.26 if g and season!=1 else -.125
    if seated:hem=-.099
    w=.335 if g else .36
    prof=[(w*.82,hem-.01,0,0,.21),(w*.98,hem+.018,0,0,.257),(w,hem+.08,0,0,.264),(.31,.28,0,0,.228),(w,.53,0,0,.242),(.337,.61,0,0,.205),(.287,.675,0,0,.185),(.192,.712,0,0,.14)]
    lathe(zero,prof,coat,body,seg=48)
    ring((0,0,hem+.049),w*.977,.012,trim,body,sc=(1,.76,1))
    line([(0,-.258,hem+.046),(0,-.234,.29),(0,-.246,.52),(0,-.204,.637)],.005,trim,body)
    if g and not seated:
        ring((0,0,.18),.325,.024,coat,body,sc=(1,.75,1))
        for s in [-1,1]:line([(0,-.25,.18),(.14*s,-.247,.185),(.127*s,-.277,.127),(0,-.28,.182),(.066*s,-.287,.008),(.115*s,-.284,-.055)],.027,coat,body)
    # hands and sleeves
    for s in (-1,1):
        a=(.287*s,0,.53);e=(.392*s,.027,.265);h=(.39*s,.096,-.003)
        if seated:
            e=(.386*s,.028,.22);h=(.29*s,.32,.101)
            if (not g and s==-1):e=(-.443,-.255,.435);h=(-.786,-.267,.403)
        if season==0 and not g and s==-1:e=(-.422,.035,.28);h=(-.467,.309,.5)
        if season==2 and ((not g and s==-1) or (g and s==1)):
            e=(s*.407,-.025,.27);h=(s*.516,-.022,.083 if g else .025)
        if season==3:
            if (not g and s==-1):e=(-.425,-.297,.347);h=(-.816,-.279,.194)
            if g and s==1:e=(.469,.05,.26);h=(.627,.233,.22)
            if g and s==-1:e=(-.48,.083,.46);h=(-.63,.233,.815)
        sh=ball(a,(.14,.161,.148),coat,body)
        cloth(a,e,.146,coat,body,.122);ball(e,.125,coat,body)
        v=V(h)-V(e)
        cloth(e,V(h)-v.normalized()*.06,.126,coat,body,.112)
        cyl(V(h)-v.normalized()*.069,.115,.076,milk if season==3 else trim,.014,body,v.to_track_quat('Z','Y'),24)
        mitt=milk if season==3 and g else (red if season==3 else skin)
        ball(h,(.087,.093,.108),mitt,body,v.to_track_quat('Z','Y'))
        ball(add(h,(-s*.041,.06,.02)),.046,mitt,body)
    # head and individual locks of wool
    cyl((0,0,.736),.13,.205,skin,.019,body)
    neck=empty((0,0,.715),body,deg(0,tilt,0),'Neck')
    head=empty((0,0,.331),neck)
    ball((0,.026,-.018),(.382,.354,.386),skin,head,q=30)
    ball((0,.363,-.026),(.056,.067,.046),skin,head)
    for s in [-1,1]:
        ball((s*.36,.032,-.041),(.084,.083,.104),skin,head)
        ball((s*.152,.343,-.015),(.03,.022,.042),'261322',head)
        if g:ball((s*.397,.04,-.118),.034,metal(),head)
    ball((0,-.052,.065),(.416,.389,.395),hair,head,q=28)
    for i in range(-5,6):
        a=i*.274
        end=-.31 if g else -.158
        x=sin(a)*.37;y=-cos(a)*.365
        line([(.22*sin(a-.68),-.192*cos(a-.68)-.04,.341),(.37*sin(a-.18),-.375*cos(a-.18)-.042,.157),(x*1.04,y*1.07-.047,-.061),(x*.91+.016,y*.83-.053,end+R(-.025,.057))],.086,pick([hair,hair,hair2]),head,rad=[.62,1,.92,.35])
    if g:
        # wavy bob with a ribbon
        for i in range(-5,6):
            a=i*.266;x=.35*sin(a);y=-.314*cos(a)
            line([(x*1.036,y-.062,.061),(x*1.12,y-.044,-.177),(x*1.053+.008,y-.049,-.341),(x*1.18+.055,y-.059,-.45+R(-.054,.04))],.103,hair2 if i in [-5,-1,2] else hair,head,rad=[.98,1,.88,.17])
        if season!=3:
            bow=empty((.194,-.464,.038),head,deg(0,13,16))
            for s in [-1,1]:
                ball((.09*s,0,.015),(.116,.055,.076),red,bow,deg(0,-s*13,0))
                line([(0,-.015,0),(.082*s,-.03,-.138),(.102*s+.036,-.007,-.233)],.036,red,bow)
            ball((0,-.049,0),.058,red,bow)
    else:
        for i in range(7):
            a=(i-3)*.080
            line([(a,.12,.32),(a+.039,.17,.399-.8*a*a),(a+.098,.193,.426-.94*a*a)],.071,hair,head,rad=[1,.94,.06])
    if season in (2,3) or (season==0 and g):
        scarf=red if not g else wool('FFF0C7')
        for j in range(3):ring((0,0,.682+j*.064),.33,.092,scarf,body,deg(j*5,(-1)**j*6,0),sc=(1,.88,1))
        if not g:
            tail=empty((.231,-.312,.73),body,deg(3,-21,-8))
            box((.012,-.038,-.271),(.221,.088,.56),red,.04,tail)
            for x in range(-4,5):line([(x*.021,-.078,-.059),(x*.021+.012,-.084,-.53),(x*.023+.012,-.081,-.615+R(-.01,.021))],.007,wool('E34135'),tail)
            for z in (-.424,-.462):box((.011,-.085,z),(.211,.012,.014),milk,.004,tail)
            @anim
            def swing(t):tail.rotation_euler.y=radians(-20+4*cos(tau*t))
    if season==3:
        hat=empty((0,-.027,.1),head,deg(3,8 if g else -6,0))
        cap=milk if g else felt('226869')
        ball((0,0,.109),(.45,.452,.367),cap,hat)
        for i in range(42):
            a=tau*i/42
            line([(.447*cos(a),.447*sin(a),.067),(.446*cos(a),.446*sin(a),.17),(.367*cos(a),.367*sin(a),.32),(.151*cos(a),.151*sin(a),.454)],.019,cap,hat)
        cyl((0,0,.046),.486,.183,cap,.078,hat,q=64)
        for i in range(72):
            a=tau*i/72
            ball((.469*cos(a),.469*sin(a),.042),(.025,.025,.085),cap,hat,q=7)
        if g:ball((0,0,.514),.149,cap,hat)
    if season==2 and g:
        strap=mat('9A5730',.46,kind='clay')
        line([(.31,-.125,.61),(.153,-.26,.345),(-.191,-.263,.08),(-.344,-.207,-.05)],.029,strap,body)
        box((-.287,-.285,-.062),(.36,.146,.271),strap,.053,body,deg(0,-9,0))
        box((-.285,-.355,-.011),(.362,.056,.158),wood('BB7031'),.026,body,deg(0,-9,0))
        ball((-.28,-.391,-.041),.037,metal(),body)
    base=neck.rotation_euler.copy()
    @anim
    def move(t):
        k=sin(t*tau+.3 if g else t*tau+1.4)
        neck.rotation_euler=(base.x+.039*k,base.y+(.051 if g else .028)*sin(t*tau+1.55),base.z+.063*k)
        body.scale.z=1+.006*cos(t*tau)
    return person

def sky(c1,c2,brightness=1.3,mid=None,z=-3,ht=17,y=26):
    return invisible(box((0,y,z+ht*.5),(95,.055,ht),gradient(c1,c2,brightness,mid=mid)))
def fairyrope(a,b,h,num,par=None,sz=.05,colors=None):
    colors=colors or [glow('FFD182',5.5),glow('FFE1A8',7),glow('FFAC57',4)]
    def at(t):return V(a).lerp(V(b),t)-V((0,0,h*4*t*(1-t)))
    line([at(i/12) for i in range(13)],sz*.175,'402737',par)
    for i in range(num):
        p=at((i+.5)/num)
        cyl(p-V((0,0,.57*sz)),sz*.56,sz*1.3,metal('946032'),0,par,q=10)
        ball(p-V((0,0,sz*1.78)),(sz,sz,sz*1.29),pick(colors),par,q=8)
def drifting(count,bounds,colors,kind='petal',vel=2,seed=10):
    rand=randommod.Random(seed)
    el=[];a,b,c,d,e,f=bounds
    for i in range(count):
        x=rand.uniform(a,b);y=rand.uniform(c,d);z=rand.uniform(e,f);s=rand.uniform(.012,.036);m=rand.choice(colors);v=rand.uniform(.6,1.3);k=rand.uniform(0,tau)
        shape={'petal':(.72,.18,1.24),'snow':(.7,.7,.83),'leaf':(1.63,.2,1.46),'rain':(.124,.116,3.8)}[kind]
        o=ball((x,y,z),tuple(s*t for t in shape),m,q=6)
        o.visible_shadow=False
        el.append((o,x,y,z,v,k))
    @anim
    def wind(t):
        for o,x,y,z,v,k in el:
            l=t*tau+k
            o.location=(x+(.023 if kind=='rain' else .5)*sin(l),y+.21*cos(l),e+((z-e-(f-e)*t*vel)%(f-e)))
            o.rotation_euler=(l*.023,.094,.1) if kind=='rain' else (l,2*l,l+.4)
def sun(x,y,z,r,c='FFEFAB',power=5):
    m=glow(c,power);return invisible(ball((x,y,z),r,m,q=36))
def clouds(x,y,z,w,c):
    for i in range(9):
        r=R(.13,.25)*w
        invisible(ball((x+(i-4)*w*.19,y+R(-.4,.4),z+sin(pi*i/8)*r*.69),(r*1.51,r*.5,r*R(.31,.7)),c,q=10))

def summer():
    setup('FFCCAB',.58,.22)
    sky('FF9356','5754AE',1.45,(.37,'FFBA7E'),-1.42,14,32)
    sun(6.7,24,3.54,1.63,'FFF4AA',5)
    for i in range(13):
        y=R(18,23);x=R(-18,19);z=R(3.2,10.8)
        if abs(x-6)<5 and z<6:continue
        clouds(x,y,z,R(1,3.6),gradient('F3827B','FFE3B1',1.16))
    for j in range(15):
        x=pick([-1,1])*R(7,25)
        ball((x,25+j*.2,-1.69),(R(2.5,6),2,R(1,3.4)),mat('594768',.6,0,.34),q=12)
    # sea surface made of overlapping carved swells
    sea=mat('267E8A',.28,.31,.08)
    x,y=np.meshgrid(np.linspace(-28,28,351),np.linspace(-2,33,420))
    z=-.60+.026*np.sin(y*12+x*.65+1.6*np.cos(x*2.7+y*1.03))+.021*np.sin(y*16+x*2.3)+.015*np.sin(y*22+.71*np.sin(3*x))
    v=np.stack([x,y,z],axis=-1).reshape(-1,3)
    ix=(np.arange(419)[:,None]*351+np.arange(350)[None,:]).flatten()
    f=np.stack([ix,ix+1,ix+352,ix+351],axis=1)
    water=mesh(v.tolist(),f.tolist(),sea,smooth=True,name='Tide')
    @anim
    def wave(t):water.location.y=.076*cos(tau*t)
    # many slivers of peach light on the waves
    glints=[]
    for j in range(4):
        sc=Scatter([glow('FFAC51',2.4),glow('FFD985',4.5),glow('FFE59C',6),glow('FFA359',1.45)])
        for k in range(300):
            y=R(1.5,24);x=.221*(y+6.6)+rng.gauss(0,.61+.064*y)
            sc.dot((x,y,-.55+R(.012,.08)),(R(.045,.222),R(.014,.047),R(.003,.012)),pick([0,1,1,2,3,3]))
        glints.append(sc.obj(smooth=True))
    @anim
    def glitter(t):
        for i,o in enumerate(glints):o.location=(.128*sin(2*tau*t+i),.08*sin(tau*t+i*2),-.078-.075*cos(tau*t*2+i*1.57))
    # distant little sailing boat
    boat=empty((-4.64,9.3,-.56),scale=.87)
    panel((0,0,.081),[(-.91,.222),(-.59,0),(.557,0),(.84,.24)],.3,wood('724034'),.03,boat)
    beam((0,0,.185),(0,0,2.27),.027,wood('67433C'),boat)
    panel((0,0,.296),[(-.085,0),(-.09,1.852),(-.761,.024)],.022,'FFF2C6',.007,boat)
    panel((0,0,.296),[(.045,0),(.046,1.52),(.678,.035)],.022,'DD4432',.007,boat)
    @anim
    def boats(t):boat.rotation_euler.y=.044*cos(tau*t);boat.location.z=-.582+.049*cos(2*tau*t)
    for i in range(5):
        gull=empty((R(-5.65,2.34),R(7,16),R(2.76,4.19)),scale=R(.35,.76))
        for s in (-1,1):
            wing=line([(0,0,0),(.198*s,-.022,.127),(.421*s,.034,.152)],.031,mat('553142',.6),gull,rad=[.97,1,.08])
            @anim
            def flap(t,o=wing,i=i,s=s):o.rotation_euler.y=.33*s*cos(tau*t*2+i*1.6)
        @anim
        def fly(t,o=gull,pos=gull.location.copy(),i=i):o.location=pos+V((sin(tau*t+i)*.76,0,.099*cos(tau*t+i)))
    # wood pier
    boards=[wood(c) for c in ('A75531','AD603E','9D5538','B76442','AA5732')]
    for j in range(14):
        y=.65-.356*j;box((0,y,-.067),(10,.35,.134),pick(boards),.017)
        for x in [-2.4,-1.01,1.01,2.4]:cyl((x,y,.0),.018,.012,metal('513935'),.003,q=10)
    for x in (-2.62,2.52):
        cyl((x,.37,-.081),.161,1.33,bark('643836'),.026)
        for i in range(5):ring((x,.37,.277+i*.045),.172,.023,felt('B99464'))
    # green painted bench
    for j in range(5):box((0,.091*j-.153,.454),(2.17,.085,.077),wood('975130'),.014)
    for x in [-.879,.879]:
        for y in [-.121,.173]:bar((x,y*1.42,.015),(x,y,.435),.073,.1,metal('274247'),.021)
        box((x,0,.386),(.113,.43,.09),metal('345059'),.021)
    figure((-.523,.097,.015),1,1,14,6,'sit',.935)
    figure((.197,.143,.0),0,1,-7,-5,'sit',1.018)
    # a pair of bottled orange sodas
    for j in range(2):
        x=.824+j*.159
        lathe((x,-.052,.5),[(.051,0),(.061,.017),(.061,.176),(.034,.224),(.029,.315)],gloss('D24A13' if j else '06756C'),seg=20)
        ring((x,-.052,.811),.033,.008,gloss('B9E0B8'))
        cyl((x,-.052,.602),.0625,.09,'FFE0A4',.003)
        ball((x,-.111,.604),(.024,.012,.024),'DC3724',q=10)
        beam((x,-.052,.784),(x+.025,-.054,.912),.008,'ECE0C0')
    # wildflowers edge
    for side in (-1,1):
        for i in range(44):
            x=side*R(1.72,3.8);y=R(-1.68,-.6);h=R(.09,.75)
            a=R(-.2,.2)
            line([(x,y,-.18),(x,y,.1),(x+a,y+.055,h)],.006,'406240')
            for z in [h*.5,h*.75]:
                ball((x+a*z/h,y,z),(.031,.024,.094),pick(['526D35','6F8F46']),rot=deg(7,R(-76,65),0),q=6)
            if i%2==0:
                ball((x+a,y+.055,h),R(.021,.055),pick(['FFE796','FE693F','FFFAAE']),q=8)
    lamp((3.91,3.4,4.2),1250,'FFAD5B',3.3,(0,0,1))
    lamp((-3.64,-3.36,5.1),317,'FFD9CC',4,(0,0,1))
    suns((5,21,6),'FFC277',2.8,.18)
    @anim
    def shot(t):
        camera((-.9+.55*t,-6.12+.32*t,2.22-.16*t),(.055,.34,1.46+.039*t),45.5,.87,(0,.07,1.51))
def run():
    a=args();job,frames,width,samples=a[:4];first=time.time()
    globals()[job]();print('MODELS',len(B.data.objects),time.time()-first,flush=True)
    for f in seq(frames):
        t=f/95
        for fn in motion:fn(t)
        out=P/(a[4] if len(a)>4 else 'tests')/(job+'_%03d.png'%f)
        if len(a)>5 and a[5]=='resume' and out.exists():continue
        render(out,int(width),int(samples))
if __name__=='__main__':run()
