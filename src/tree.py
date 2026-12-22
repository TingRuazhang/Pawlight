from forest import *
import forest as F
import craft as C
from mathutils import Vector
CT=2.58
frames=[];lamps=[];bulbs=[];toppers=[]
dressed=[]
def newstar(p,r,par,m,back=True):
    root=empty(p,par,scale=r,name='Moravian five-point star')
    outline=[(sin(i*pi/5)*(.46 if i%2 else 1),0,cos(i*pi/5)*(.46 if i%2 else 1)) for i in range(10)]
    faces=[(10,(i+1)%10,i) for i in range(10)]
    mesh(outline+[(0,-.309,0)],faces,m,par=root,name='Star crystal')
    if back:mesh(outline+[(0,.2,0)],[q[::-1] for q in faces],brass,par=root)
    line(outline,.037,gold,root,False,loop=True)
    for i in range(5):line([(0,-.319,0),outline[2*i]],.0125,gold,root,False)
    return root
def topper():
    m=mat('F7A626',.274,.62,.03,name='Top light',emitcolor='FFE591')
    caps=mat('FFF2C2',.26,.33,.2,name='Pearls',emitcolor='FFF4B7')
    at=(0,CT-.025,4.236)
    crown=newstar(at,.417,None,m)
    for i in range(5):
        d=tau*i/5
        for j in range(5):
            k=.192+j*.162
            ball((sin(d)*k,-.327*(1-k)-.019,cos(d)*k),.026,caps,crown,q=8)
        d+=pi/5
        beam((.394*sin(d),0,.394*cos(d)),(.703*sin(d),0,.703*cos(d)),.012,gold,crown,q=8)
        ball((.712*sin(d),0,.712*cos(d)),.033,caps,crown,q=9)
    for i in range(5):
        ring((0,CT,3.988-.035*i),.053+.008*i,.008,gold)
    light=lamp((0,CT-.42,4.26),4,'FFAE45',.29)
    rim=lamp((0,CT+.22,4.67),11,'FFAD3F',.26)
    toppers.extend([m,caps,light,rim,crown])
def lightstar(v):
    m,c,l,r,top=toppers
    setlight(m,.036+v*2.83);setlight(c,.62+v*10)
    l.data.energy=3.1+v*27;r.data.energy=4+v*68;top.rotation_euler.z=.125*sin(pi*v)
def tradius(z):
    return .046+1.689*max(.002,1-(z-.693)/3.361)**.851
def polar(a,r,z):
    return V((r*sin(a),CT-r*cos(a),z))
def pinebody():
    # grown by whorls. Each twig carries a full radial fan of needles.
    beam((0,CT,.18),(0,CT,4.071),.142,barkM,r2=.017,q=26)
    cyl((0,CT,.294),.5,.202,bronzedark,.035)
    for i in range(21):
        u=i/20;z=.711+u*3.247
        r=tradius(z);count=int(8+9*(1-u))
        for j in range(count):
            a=tau*(j+(.5 if i%2 else 0))/count+R(-.094,.094)+i*.173
            l=r*R(.823,1.012)
            heading=V((sin(a),-cos(a),0));side=V((cos(a),sin(a),0))
            top=V((0,CT,z+min(.21,l*.079)+R(-.048,.053)))
            tip=top+heading*l+V((0,0,-.119*l+R(-.037,.04)))
            beam(top,tip,.022*l+.008,barkM,r2=.004,q=7)
            hq=(cos(a)>.048)
            for k in range(8 if hq else 4):
                t=.117+k/(10.2 if hq else 5.19)
                here=top.lerp(tip,t)+V((0,0,-.084*l*sin(pi*t)))
                length=min(.616,l*(1.297-t))*R(.71,1.03)
                vec=heading*length*R(.56,.865)+side*length*R(.26,.65)*((-1)**k)
                vec.z=(.038+.182*u+R(-.154,.26))*length
                sprig(here,vec,None,rng.randrange(5),960 if hq else 450,'pine',R(-.78,.78),R(1.09,1.44))
                if hq and u<.7 and k in [3,5,7]:
                    v2=heading*length*.569+side*length*R(-.38,.26);v2.z=length*R(.19,.62)
                    sprig(here,v2,None,k%3,620,'pine',R(-.81,.81),1.2)
            here=top.lerp(tip,.64)
            sprig(here,tip-here+V((0,0,.097+.061*u)),None,j%4,1160 if hq else 520,'pine',R(-.7,.7),1.45)
    for j in range(14):
        d=j*2.39
        sprig((0,CT,R(3.71,3.836)),(sin(d)*.129,cos(d)*.129,R(.122,.276)),None,j%2,920,roll=d)
def branch_light():
    for k,c in enumerate(['FFB13D','FFE19F','FFCE6B','FFDB8F']):
        bulbs.append(mat(c,.24,.14,4.2,name='Fairy light '+str(k)))
    for i in range(12):
        points=[];n=int(64+(11-i)*7.5)
        for j in range(n+1):
            t=j/n;a=(t-.5)*3.94
            z=.783+i*.26+.077*sin(4*a+i*1.41)+.073*sin(a*7+i*.288)-.24*(t-.5)
            r=tradius(z)*.946+.045+.036*cos(a*3.72+i*.949)
            p=polar(a,r,z)
            points.append(p)
            if j%3==0:
                x,y,z=p
                off=R(-.025,.036)
                b=R(.014,.029)
                ball((x+off,y-.029,z-.022),b,pick(bulbs),q=8)
            if j%23==9 and abs(a)<1.65:
                l=lamp(p+V((0,-.062,0)),R(1.4,3.19),pick(['FF8F27','FFB84B','FFA827']),.083)
                lamps.append((l,l.data.energy))
        line(points,.0073,'38412A',smooth=False,bev=1)
    for i in range(3):
        pts=[]
        for j in range(121):
            t=j/120;a=(t-.5)*3.98
            z=1.056+i*.964+.139*sn(3*a+1.6*i)+.283*(t-.5)
            p=polar(a,tradius(z)*.993+.053,z);pts.append(p)
            if j%2==0:
                ball(p,.022 if j%8 else .039,ballgold,q=7)
        line(pts,.006,brass,smooth=False,bev=1)
def treeon(v):
    for k,b in enumerate(bulbs):setlight(b,.013+v*(3.7+k*.61))
    for l,e in lamps:l.data.energy=e*v
def bauble(p,r,m,style=0,par=None):
    root=empty(p,par,scale=r)
    ball(zero,1,m,root,q=16 if r>=.079 else 10)
    cyl((0,0,1.015),.229,.177,brass,.036,root,q=16)
    ring((0,0,1.19),.116,.028,bronze,root,frontal,14)
    line([(0,0,1.287),(0,.278,1.721),(0,.715,1.949)],.017,brass,root,bev=1)
    if style==1:
        for i in (-1,1):
            for h in [.15,.242]:ring((0,0,h*i),sqrt(1-h*h),.021,gold,root,q=36,sides=7)
        for i in range(9):ball((sin(tau*i/9),-cos(tau*i/9),0),.052,gold,root,q=6)
    if style==2:
        for k in range(6):
            a=k*.52
            ring(zero,.996,.016,gold,root,(pi*.5,0,a),q=28,sides=6)
    return root
def flake(p,r,par=None,m=None):
    m=m or ivory
    root=empty(p,par,scale=r)
    for i in range(6):
        a=tau*i/6;d=V((sin(a),0,cos(a)));side=V((cos(a),0,-sin(a)))
        beam(zero,d,.044,m,root,q=7)
        for j in [-1,1]:
            for l in [.49,.719]:beam(d*l,d*(l+.234)+side*j*.192,.032,m,root,q=7)
        ball(d,.059,m,root,q=6)
    ring((0,0,0),.268,.038,m,root,frontal,6)
    ball((0,-.037,0),.128,gold,root,q=8)
    return root
def adorn():
    loc=[]
    for i in range(15):
        z=.765+i*.221
        num=int(12*(1-i*.053)+2)
        for j in range(num):
            a=((j+.31*(i%2)+R(-.22,.25))/num-.5)*3.93
            h=z+R(-.085,.085);r=tradius(h)*R(.909,1.021)+.062
            p=polar(a,r,h);size=R(.061,.154)*(1-.18*(i/15))
            if any((v-p).length<.982*(size+q) for v,q in loc):continue
            if any(abs(p.x-t[0])<.535 and abs(h-t[2])<.477 and p.y<t[1]+.31 for t in anchors):continue
            loc.append((p,size))
            j1=rng.randrange(18)
            if j1 in (1,6) and size>.106:
                bow(p,size*1.96,rot=deg(R(-9,6),R(-14,18),math.degrees(a)*.58),drop=1.224,border=gold)
            elif j1==3:flake(p,size,m=pick([metal('F9CF80'),ivory]))
            elif j1==8:star(p,size*1.1,gold,rot=deg(0,R(-28,17),R(-33,33)))
            elif j1==13:bell(p+V((0,0,-.081)),size*.827,rot=deg(16,R(-19,18),0),m=ballgold)
            else:
                bauble(p,size,pick([ruby,ruby,ruby,ballgold,ballgold,copper,mat('FBDAA8',.337,.38,kind='glaze'),gloss('B50D21')]),pick([0,0,0,1,1,2]))
    for i in range(160):
        a=R(-1.72,1.72);z=R(.741,3.783)
        p=polar(a,tradius(z)*R(.8,1.055),z)
        ball(p,R(.014,.048),pick([ruby,ruby,ballgold,gold]),q=7)
    for i in range(7):
        a=R(-1.53,1.53);z=R(.734,3.16)
        p=polar(a,tradius(z)*1.03,z)
        sprig(p,V((sin(a)*.114,-cos(a)*.114,.237)),None,0,480)
# 八个用户纪念相框的树面锚点配置（2-3-3 金字塔无遮挡布局）
# 格式：(x, y, z, ry倾角, rz偏转角, 整体缩放, 画芯宽w, 画芯高h)
# 依据八张用户原图比例定制画框：0~3 为 3:2 横图，4~6 为 2:3 竖图，7 为 1:1 方图，避免画面拉伸变形
anchors=[
    # 中行左：user_01 雪夜木屋 (3:2 横图)
    (-.84, 1.30, 2.42, -6,  7, .82, .74, .495),
    # 中行右：user_02 金毛与姜饼人 (3:2 横图)
    ( .84, 1.29, 2.39,  5, -7, .82, .74, .495),
    # 底行左：user_03 极光雪山 (3:2 横图)
    (-1.08, .92, 1.62,  6,  9, .86, .74, .495),
    # 底行右：user_04 雪山烟花小镇 (3:2 横图)
    ( 1.08, .91, 1.60, -5, -9, .86, .74, .495),
    # 顶行左：user_05 壁炉橘猫 (2:3 竖图)
    (-.38, 1.62, 3.22, -4,  5, .74, .48, .68),
    # 顶行右：user_06 落地窗圣诞树 (2:3 竖图)
    ( .38, 1.61, 3.18,  4, -5, .74, .48, .68),
    # 中行中：user_07 红帽雪人 (2:3 竖图)
    ( .00, 1.24, 2.38,  3,  2, .72, .48, .68),
    # 底行中：user_08 窗边热可可 (1:1 方图)
    ( .00, .86, 1.57, -3, -2, .78, .56, .56),
]
pw=.738;ph=.5535
def seasonal(par,idx,fw=.878,fh=.719):
    """生成相框背面的四季立体金饰浮雕，支持按相框尺寸自适应缩放。"""
    pivot=empty((0,.078,.016),par,deg(0,0,180))
    sc=min(fw/.878,fh/.719)
    pivot.scale=(sc,1,sc)
    kind=idx%4
    if kind==0:
        for j in range(5):
            a=tau*j/5
            ball((.087*sin(a),0,.087*cos(a)),(.06,.018,.078),mat('FFD2B4',.33,.23),pivot,(0,a,0),q=12)
        ball((0,-.024,0),.036,gold,pivot)
    elif kind==1:
        cyl(zero,.073,.031,ballgold,.009,pivot,frontal)
        for j in range(12):
            d=V((sin(j*pi/6),0,cos(j*pi/6)))
            beam(d*.092,d*(.166 if j%2 else .142),.009,gold,pivot,q=8)
    elif kind==2:
        pts=[(0,-.131),(-.024,-.063),(-.11,-.071),(-.083,-.033),(-.169,.049),(-.091,.028),(-.097,.101),(-.042,.079),(0,.179)]
        panel(zero,pts+[(-x,y) for x,y in pts[-2:0:-1]],.016,ballgold,.003,pivot)
    else:flake(zero,.155,pivot,ivory)
    for j in (-1,1):
        star((.239*j,0,0),.042,softgold,pivot,inner=.26,arms=4)
        line([(.051*j,0,-.185),(.18*j,0,-.18),(.25*j,0,-.099)],.005,bronze,pivot)
    return pivot
def locket(idx,info):
    """构建单个带厚度黄铜边框、卡纸、挂绳、红丝带和真实照片贴图的立体相框。"""
    x,y,z,ry,rz=info[:5]
    size=info[5] if len(info)>5 else 1.0
    w_img=info[6] if len(info)>6 else pw
    h_img=info[7] if len(info)>7 else ph
    # 外框尺寸相对画芯留出统一的卡纸与金属倒角边框余量
    fw=w_img+.140
    fh=h_img+.1655
    half_h=fh*.5
    hang_top=half_h+.182
    lower_knot=.052 if idx in (2,3,7) else 0
    base=.92
    pivot=empty((x,y,z+hang_top*base*size),name='Hanger '+str(idx),scale=base*size)
    swivel=empty((0,0,-hang_top),pivot,(0,radians(ry),radians(rz)),name='Keepsake '+str(idx))
    # 金属挂链与顶部红丝带蝴蝶结
    for side in (-1,1):
        ax=fw*.25
        line([(side*ax,.003,half_h),(side*ax*.5,.014,half_h+.108-.47*lower_knot),(0,.019,hang_top-lower_knot)],.0078,brass,swivel)
        ball((ax*side,.0,half_h+.002),.022,gold,swivel,q=9)
    # Tie the two lower tiers to slightly downturned boughs. The support
    # follows the stem all the way to its root, under the pine needles.
    flank=.15*(-1 if idx%2 else 1)
    tuck=.117 if idx in (0,1) else .201 if idx in (2,3,6,7) else 0
    if tuck:
        line([(0,0,-.03-lower_knot),(0,.074,-.028-lower_knot),(.25*flank,.339,.062-.72*tuck),
              (flank,.896,.048-.72*tuck)],.0087,bronze,pivot)
    else:
        line([(0,0,-.03),(0,.153,.049),(0,.432,.115),(0,.685,.084)],.011,bronze,pivot)
    for k in range(3):
        if tuck:
            start=V((flank,.805+k*.091,.025+k*.023-.72*tuck))
            aim=V((.097*(k-1),.072,.053-tuck))
            trim=sprig(start,aim-start,pivot,k,980,'pine',.27*(k-1),.75)
            trim.scale.z*=.84
        else:
            start=V((flank,.719+k*.091,.025+k*.023))
            trim=sprig(start,V((.089*(k-1),.016,.053))-start,pivot,k,980,'pine',(-.4+.4*k),.84)
        trim['hanger_sprig']=k
    bow((0,-.037,.001-lower_knot),.205,pivot,drop=.436 if lower_knot else .77,border=gold)
    # 立体青铜背框、拉丝黄铜外框、暖象牙卡纸与祖母绿背板
    box(zero,(fw,.091,fh),bronzedark,.034,swivel,n=5)
    box((0,-.038,.001),(fw-.023,.042,fh-.022),gold,.018,swivel)
    box((0,-.059,.001),(fw-.056,.021,fh-.057),mat('F5D6A3',.52,.07),.01,swivel)
    box((0,.043,0),(fw-.050,.027,fh-.051),green,.012,swivel)
    # 精细双层金属线脚、四角珠饰和沿边铆钉
    for y0 in [-.073,.067]:
        for side in [-1,1]:
            for d in [0,1]:
                W=(fw*.5-.025) if d else (fw*.5-.010)
                H=(fh*.5-.025) if d else (fh*.5-.013)
                box((W*side,y0,0),(.009,.013,2*H),gold,.004,swivel)
                box((0,y0,H*side),(W*2,.013,.01),gold,.004,swivel)
            for h_s in [-1,1]:
                ball((side*(fw*.5-.048),y0,h_s*(fh*.5-.048)),(.017,.011,.017),ballgold,swivel,q=10)
        n_dots=max(8,int(round(fw*18)))
        for i in range(n_dots):
            px_dot=(i-(n_dots-1)*.5)*(fw-.13)/max(1,n_dots-1)
            for s in [-1,1]:ball((px_dot,y0,(fh*.5-.043)*s),.0072,brass,swivel,q=5)
    seasonal(swivel,idx,fw,fh)
    pic=P/'assets'/('photo%d.jpg'%idx)
    if not pic.exists():
        m=gradient(*[('FFD29E','D87F77'),('C3692F','FFC86A'),('6F3128','E5AD42'),('143661','6292BE')][idx%4])
    else:m=material_img(pic,1.02)
    surf=picture((0,-.072,.002),w_img,h_img,m,swivel)
    if not pic.exists():
        surf.data.materials[0]=mat("173A33",.62)
    # 保存画芯宽高，供 board.py 导出精确四角屏幕坐标
    surf['pw']=w_img;surf['ph']=h_img;surf['fw']=fw;surf['fh']=fh
    frames.append((pivot,swivel,ry,rz,surf))
def setphotos(values,tm=0):
    """控制八个相框的翻转进度与真实阻尼微摆动。"""
    for i,(piv,sw,ry,rz,surf) in enumerate(frames):
        v=values[i] if i<len(values) else 0
        # 停稳后保留极轻柔的自然摆动阻尼
        piv.rotation_euler.y=sin(tm*2.14+i*1.29)*.014
        sw.rotation_euler.y=radians(ry)*(.82+.18*cos(tau*v))
        sw.rotation_euler.z=radians(rz)+pi*(1-v)
        # 翻转过程中向前微移避免卡进树枝，停稳时归位贴合树面
        sw.location.y=-.32*sin(pi*v)
def arriving_photos(f):
    """Same wave for the 60 Hz film and the guest's own picture layers."""
    delay=(12,22,29,39,0,6,17,34)
    setphotos([prog(f,266+d,295+d) for d in delay],min(f,335)/24)

def tree():
    rng.seed(12924)
    pinebody();branch_light();topper();adorn()
    for i,k in enumerate(anchors):locket(i,k)
    treeon(1);lightstar(1)
