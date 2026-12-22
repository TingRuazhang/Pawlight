"""Original winter stationery. Parametric fir boughs, etchings and copperplate."""
from pathlib import Path
import math,random,base64,json
OUT=Path(__file__).resolve().parents[1]/'web/winter/art'
random.seed(527110);R=random.uniform; pick=random.choice
g=[];add=g.append
paper='#fcf5e1';tint='#e8d4af';pine='#26524e';teal='#3b625a';copper='#a3723e';gold='#be8b44';scarlet='#932d32';light='#e0b15d'
def begin(w,h):
    g.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" stroke-linecap="round" stroke-linejoin="round">')
def end(file):
    add('</svg>')
    (OUT/(file+'.svg')).write_text(''.join(g),encoding='utf8')
def path(d,f='none',s=copper,w=.88,op=1):
    add(f'<path d="{d}" fill="{f}" stroke="{s}" stroke-width="{w}" opacity="{op}"/>')
def line(a,b,c=gold,w=1,o=1):
    path('M%.1f %.1fL%.1f %.1f'%(*a,*b),'none',c,w,o)
def circle(x,y,r,f,s='none',w=1):
    add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')
def tr(x,y,s=1,angle=0,mirror=False):
    add(f'<g transform="translate({x:.2f},{y:.2f}) rotate({angle:.2f}) scale({(-s if mirror else s):.3f},{s:.3f})">')
def pop(): add('</g>')
def asterisk(x,y,size,c=gold):
    tr(x,y,size*.05)
    path('M0-20Q2-2 14 0Q2 2 0 20Q-2 2-14 0Q-2-2 0-20Z',c,'none')
    pop()
def crystal(x,y,s):
    tr(x,y,s)
    for k in range(6):
        tr(0,0,1,60*k)
        path('M0 0V-28M-6-21L0-16 6-21M-3.5-13L0-10 3.5-13','none',gold,1.3)
        circle(0,-29,1.51,copper);pop()
    pop()
def needle(a,b,r):
    ax,ay=a;bx,by=b;D=(bx-ax,by-ay);p=math.atan2(D[1],D[0])
    tr(ax,ay,r,math.degrees(p))
    L=math.hypot(*D)/r
    path(f'M0 0Q{L*.52:.1f} -2.4 {L:.1f} 0','none',copper,1.33)
    for i in range(19):
        t=i/19.0;x=t*L;y=-4.8*t*(1-t)
        for k in [-1,1]:
            k1=k*R(6,13)*(1-t*.54);dx=R(5,15)
            path('M%.1f %.1fq%.1f %.1f %.1f %.1f'% (x,y,dx*.32,k1*.49,dx,k1), 'none',pick([teal,teal,pine,pine,'#5e7854',gold]),R(.85,1.55))
    pop()
def branch(x,y,scale,ang=0):
    tr(x,y,scale,ang)
    path('M0 0C31-3 83-6 164 5','none',gold,2.13)
    for k,(a,b) in enumerate([((24,-2),(72,-21)),((43,-2),(93,13)),((61,-3),(117,-16)),((78,-2),(141,14)),((102,-1),(155,-7)),((141,2),(182,10))]):
        needle(a,b,1-k*.062)
    pop()
def holly(x,y,ang,s):
    tr(x,y,s,ang)
    path('M0 0Q8-5 5-15Q13-13 18-21Q25-16 37-21Q36-9 47-5Q31-4 30 6Q22 1 14 9Q10 1 0 0Z',pine,'#b3894d',1.23)
    path('M0 0Q18-6 37-21M12-4L7-13M19-8L18-18M22-10L29 3M30-15L42-6','none','#c4a265',.86)
    pop()
def berries(x,y,scale):
    tr(x,y,scale)
    for a,b,r in [(2,-6,5),(12,-4,5.3),(7,4,5.72),(-3,4,4.27)]:
        circle(a,b,r,'#952531','#682421',.8);circle(a-1,b-1,r*.69,'#b83732');circle(a-1.6,b-2,1.23,'#f3bf80');circle(a+2,b+1,.89,'#571925')
    pop()
def spray():
    begin(262,174)
    path('M15 157V24Q15 15 24 15H252M22 124V28Q22 22 28 22H198','none',gold,1)
    for x,y,a,s in [(44,46,-7,1),(42,43,70,.623),(47,37,24,.602)]:branch(x,y,s,a)
    for a,s in [(-12,1.08),(34,.91),(96,.93),(124,.76)]:holly(46,45,a,s)
    berries(39,44,1.42);berries(94,31,.81);berries(71,83,.73)
    for x,y,h in [(139,81,8),(214,49,6),(26,153,5),(165,48,3),(240,17,5)]:asterisk(x,y,h)
    crystal(122,57,.418);crystal(38,121,.365)
    end('spray')
def tree(x,y,s,c,ornament=False):
    tr(x,y,s)
    path('M-1 0V-48H1V0Z',c,c,.6)
    for j in range(6):
        y=-57+j*7.54;w=4.2+j*1.72;z=y+15.2
        path('M0 %.2fQ%.2f %.2f %.2f %.2fL%.2f %.2fQ0 %.2f %.2f %.2fL%.2f %.2fQ%.2f %.2f 0 %.2fZ'%(y,w*.23,z-4,w,z,w*.55,z-.6,z+3.8,-w*.49,z-.93,-w,z,-w*.33,z-5,y),c,c,.82)
        path('M%.2f %.2fQ0 %.2f %.2f %.2f'%(-w*.8,z-.62,z+1.6,w*.618,z-1.53),'none',paper,.66,.97)
        if ornament:
            circle(w*(-1)**j*.59,z-2,1.27,light);circle(-w*(-1)**j*.25,z-4,.88,light)
    if ornament:asterisk(0,-56,6,light)
    pop()
def lit(x,y,w,h,acc=teal):
    tr(x,y)
    path(f'M0 0V-{h-2}Q{w/2}-{h+3} {w}-{h-2}V0Z',light,acc,1)
    line((w/2,-h+.25),(w/2,0),acc,.74);line((0,-h*.59),(w,-h*.59),acc,.74);pop()
def town(x,y,s,c=teal,spire=False):
    tr(x,y,s)
    path('M-21 0V-25L-5-41 13-27H31V0Z',paper,c,1.22)
    path('M-25-23L-6-45H16L35-23H11L-6-41Z',c,c,1.2)
    for k in range(5):line((k*3-3,-43),(k*3+13,-24),paper,.73)
    path('M-26-23L-6-46H16L34-25','none',paper,2.12)
    path('M-26-25L-6-48H16L34-28','none',c,1.26)
    for j in range(2):
        for i in range(4):lit(-17+i*12,-4-j*11,5.39,7.23,c)
    lit(-8,-27,5,6,c);line((10.4,-23),(10.4,0),c,1)
    if spire:
        tr(-4,-2)
        path('M-8 0V-57H8V0Z',paper,c,1.25)
        path('M-11-55L0-94L11-55Z',c,c,1.24)
        path('M-7-58L0-91L1-57Z',paper,paper,.64)
        circle(0,-43,5.43,paper,gold,1.61)
        path('M-3-41L0-43V-46','none',c,1)
        for j in range(2):lit(-3,-8-j*15,6,11,c)
        asterisk(0,-94,8);pop()
    pop()
def panorama():
    begin(1800,194)
    add('<defs><linearGradient id="slopes" x1="0%" y1="0%" x2="0%" y2="100%"><stop stop-color="#b99c6b" stop-opacity=".42"/><stop offset="1" stop-color="#b99c6b" stop-opacity="0"/></linearGradient></defs>')
    for i in range(141):
        x=R(7,1790);y=R(14,136)
        if i%7==3:asterisk(x,y,R(2.14,6.43))
        else:circle(x,y,R(.56,1.49),pick([tint,'#cfa770','#ebd9b2']))
    for x,y,s in [(526,38,.382),(1210,41,.39),(837,61,.38),(1693,37,.48)]:crystal(x,y,s)
    for z in range(3):
        points=[]
        for i in range(133):
            x=i*14
            y=92+z*13+17*math.sin(i*.18+z*1.6)+R(-4,4)-10*math.cos(i*.39-z*2)
            points.append((x,y))
        path('M'+'L'.join('%.0f %.1f'%p for p in points)+'V171H0Z','url(#slopes)',tint,.94)
        for x,y in points[::2]:
            for j in range(3): line((x+1+j*3,y+4+j*.48),(x+R(3,10)+j*3,y+R(8,15)),'#bc9658',.48,.61)
    for i in range(85):
        x=R(1,1800);y=127+12*math.sin(x/107)+R(0,9);tree(x,y,R(.21,.64),'#ad9c76')
    path('M0 132Q148 102 279 119T613 123T1018 142T1469 106T1810 129V169H0Z',paper,gold,.78)
    for x,y,s,tower in [(165,122,.78,0),(208,129,.96,1),(241,126,.86,0),(295,132,1.01,0),(342,133,.77,0),(654,138,.62,0),(689,140,.96,0),(732,144,.74,0),(767,138,.82,1),(808,146,.66,0),(983,137,.78,0),(1021,134,.86,1),(1058,139,.75,0),(1090,126,.64,0),(1322,116,.83,0),(1365,117,.81,0),(1405,112,.93,1),(1441,114,.85,0),(1492,112,.73,0)]:
        town(x,y,s,teal if tower else copper,tower)
    for k in [108,288,387,641,719,804,979,1093,1284,1478,1551]:
        for i in range(4):tree(k+i*R(5,16),R(135,148),R(.46,1.03),pick(['#85937a',teal,'#b2935f']))
    path('M-4 153Q125 121 341 145T699 154T1011 157T1327 130T1817 138V201H-4Z',paper,gold,1.16)
    for i in range(180):
        x=R(1,1789);y=R(159,190);line((x,y),(x+R(2,27),y-R(0,2)),pick([tint,'#c09b63']),R(.48,1.03),.66)
    for x,y,s in [(503,160,.86),(556,163,.58),(1203,156,1.07)]:
        tr(x,y,s,0,x>900)
        path('M-24-25L-31-32Q-27-33-21-30C-13-40-4-34 7-35Q15-36 19-48L25-57L22-61Q28-62 29-56L36-54L42-48L39-46L30-48Q24-42 23-33Q23-28 15-24L12-15 17-2 14 0 8-14 6-22Q-3-19-13-21L-19-11-16-2-19 0-24-12-20-19Q-25-22-24-25Z',copper,copper,.86)
        path('M-14-23Q-10-19-14-14L-11-2M14-24L17-17 23-13 21-7M28-56Q30-66 23-73M26-66L17-70 14-78M24-72L24-79M27-60Q17-61 16-66L8-74M33-55Q41-65 36-72M38-66L43-72M37-63L44-64','none',copper,2.01)
        path('M18-44L25-39','none',scarlet,3.8)
        circle(25,-38,1.61,gold);circle(34,-51,1.04,paper);pop()
    for x in [9,40,70,95,129,153,410,609,844,864,936,959,1114,1523,1558,1580,1621,1653,1686,1726,1752,1789]:
        h=R(.79,2.68) if x<120 or x>1581 else R(.56,1.32)
        tree(x,R(155,191),h,pick([pine,teal,'#497464']),x%3==0)
    end('panorama')
def stamp():
    begin(220,220);tr(110,110)
    pts=[]
    for j in range(280):
        a=j/280*math.tau;r=97+math.sin(5*a+1)*2.1+math.sin(11*a+.8)*2.2+math.cos(3*a)*3+math.sin(8*a)*2.2+math.cos(18*a)*.71
        pts.append((r*math.cos(a),r*math.sin(a)))
    add('<defs><radialGradient id="lac" cx=".28" cy=".2" r="1"><stop stop-color="#da6652"/><stop offset=".34" stop-color="#b43233"/><stop offset=".72" stop-color="#821724"/><stop offset="1" stop-color="#560f1a"/></radialGradient></defs>')
    path('M'+'L'.join('%.2f %.2f'%p for p in pts)+'Z','url(#lac)','#69101c',2)
    circle(0,0,83,'none','#ec7e5d',2);circle(0,2,80,'none','#66121a',5)
    circle(0,0,70,'none','#f8c587',1.71)
    for i in range(50):circle(62*math.cos(i*math.tau/50),62*math.sin(i*math.tau/50),1.25,'#fbc789')
    for i in range(6):
        tr(0,0,1,i*60)
        path('M0-12V-50M-12-37L0-25 12-37M-7-45L0-39 7-45M0-12L8-15 10-6Z','none','#ffda91',3.31)
        circle(0,-51,2.5,'#ffdea2');pop()
    asterisk(0,0,10,'#ffe9b5');pop();end('seal')
spray();panorama();stamp()
for k in ('spray','panorama','seal'):
    print(k,(OUT/(k+'.svg')).stat().st_size)

