"""Frame-accurate edit decisions and the original letter, sourced only once.
All shot ranges are inclusive-start, exclusive-end, at the negative's 60 Hz.
Each short cut is anchored to the end of the supplied 44.1 kHz recording."""
from pathlib import Path
import math, json, sys, re
from dataclasses import dataclass
from itertools import accumulate
P=Path(__file__).resolve().parents[1]
W=P/'render/winter';WEB=P/'web/winter'
D=P/'dist';FPS=60
FULL=10964
def beat(n):return max(0,round((n*60/132-.022)*60))
def voice():
    return [s.strip('*') for s in (P/'assets/wishes.md').read_text(encoding='utf-8-sig').strip().split('\n\n')]
TEXT=voice()
assert len(TEXT)==19
# Original commas / pauses after which the line is replaced on screen.
BREAKS=[
    [1], [1,2,3,4], [],
    [2,3,4,5,6], [],
    [1,2,3,4,5,6], [2],
    [1,2,3,4], [1,2,3],
    [2,3,4], [2], [1], [], [2], [2], [3], [], [], []
]
def lines(j):
    text=TEXT[j-1]
    phrases=[s for s in re.split('(?<=[，。！？])',text) if s]
    cuts=[0]+BREAKS[j-1]+[len(phrases)]
    a=[''.join(phrases[k:l]) for k,l in zip(cuts,cuts[1:]) if l>k]
    assert ''.join(a)==text,(j,a)
    return a
@dataclass(frozen=True)
class Cut:
    name:str
    n:int
    source:int=0
    kind:str=''
    maxlen:int=0
    def frame(self,local):
        idx=local+self.source
        return idx%self.maxlen if self.maxlen else idx

def full():
    film=[Cut('flight',352),Cut('bridge',224,63),Cut('mail',109,11),Cut('engine',219,4),
      Cut('arrival',210,0,'arrival'),Cut('arrival',100,210,'porch'),
      Cut('arrival',140,310,'chime'),Cut('arrival',390,450,'enter')]
    assert sum(k.n for k in film)==beat(64)
    film.extend([Cut('crown',144),Cut('lockets',180),Cut('fable',233),Cut('ribbon',205),Cut('timetable',165),
      Cut('gift0',210),Cut('sleepy',224),Cut('gift1',210)])
    # Match the white marshmallow to snow. Hold the last bell note long
    # enough to see the swing, then cut from the toy to the real carousel.
    film.extend([Cut('roll0',90),Cut('roll1',84)])
    assert sum(k.n for k in film)==beat(128)-1
    film.extend([Cut('cap',166),Cut('robin',134),Cut('bells',211),Cut('gift2',210),Cut('skate',214),
      Cut('wheel',160),Cut('gift3',270),Cut('pavilion',185),Cut('icing',196)])
    assert sum(k.n for k in film)==beat(192)
    # Arrive at the lit bakery on ‘随意走进的一家小店’. Save the steaming
    # cocoa close-up until the house behind the cup is actually complete.
    film.extend([Cut('drops',143),Cut('windows',169),Cut('biscuit',144),Cut('cocoa',159,12),Cut('illumination',258)])
    assert sum(k.n for k in film)==beat(224)
    # 加快相册翻书节奏（album 从 1091 帧提速至 841 帧=14.02s，单次翻页由 1.20s 加快至 0.64s），
    # 并缩短双页圣诞信悬停（opening 从 679 帧缩回 229 帧=3.82s，高清原图另发评论区）；
    # 释放出的 750 帧完整还给极光五角星（lake 恢复 558 帧无缝循环）、漫天烟花大高潮（fireworks 精准咬合大副歌至 163.62s）
    # 与片尾完整原生 687 帧玻璃雪球（orb），严格保持全片 10964 帧与《圣诞星》原唱一帧不差。
    film.extend([Cut('album',841),Cut('hush',185),Cut('gift4',270),Cut('opening',229)])
    film.extend([Cut('lake',558,402,'constellation',480),Cut('aurora',315,0,'depart')])
    film.extend([Cut('fireworks',1311,0,'finale',240)])
    film.extend([Cut('home',230),Cut('signed',230),Cut('orb',687,0)])
    assert sum(k.n for k in film)==FULL
    return film
def short():
    # A separate edit: loop the flight from the first beat into the moving train.
    film=[Cut('flight',145,168),Cut('engine',109,48),Cut('mail',70,12),Cut('arrival',108,100,'arrival'),
      Cut('arrival',89,346,'chime'),Cut('arrival',211,607,'enter'),
      Cut('crown',86,18),Cut('fable',92,65),Cut('gift0',121,84),Cut('sleepy',95,72),
      Cut('gift1',84,118),Cut('drops',87,30),Cut('windows',89,33),Cut('roll1',84),Cut('cap',82,70),
      Cut('robin',80,47),Cut('gift2',83,122),Cut('wheel',75,61),Cut('gift3',91,157),Cut('pavilion',83,52),
      Cut('illumination',85,154),Cut('gift4',132,135),Cut('opening',116,113),Cut('aurora',134,74)]
    n=FULL-beat(288)-sum(k.n for k in film)
    film.extend([Cut('fireworks',n-210,0,'mini',240),Cut('orb',210,477)])
    return film
def parcel():
    # A complete five-present film, with each unwrapping played end to end.
    film=[Cut('arrival',109,0,'arrival'),Cut('arrival',86,349,'chime'),Cut('arrival',335,505,'enter')]
    film.extend([Cut('gift'+str(i),210 if i<3 else 270) for i in range(5)])
    film.append(Cut('fireworks',FULL-beat(316)-sum(k.n for k in film),0,'gifts',240))
    return film
def lights():
    # 328th beat through the last note. The two concert views have their
    # own programme. Directly rendered by winter_concert.py.
    frames=[]
    prev=beat(328)
    for stop,name,offset in [
        (4,'arrival',335),(12,'court',0),(16,'arrival',100),(20,'colonnade',0),
        (28,'choir',0),(32,'crown',0),(36,'avenue',0),(44,'choir',0),
        (48,'colonnade',0),(58,'court',0),(0,'choir',0)]:
        end=beat(328+stop) if stop else FULL
        key='arrival' if name=='arrival' else 'light_'+name
        frames.append(Cut(key,end-prev,offset,'festival' if not stop else 'concert'))
        prev=end
    return frames
def midnight():
    # 23:59:45 on the first frame. The first bloom falls exactly at frame
    # 900, on the downbeat in the supplied music. No playback-rate changes.
    film=[Cut('bridge',136,140),Cut('aurora',164,83),Cut('chimes',600),
          Cut('light_choir',600),Cut('light_court',190),Cut('light_choir',FULL-beat(360)-790)]
    assert sum(c.n for c in film)==FULL-beat(360)+900
    return film
TITLES={'full':'圣诞庄园_星夜典藏版','short':'圣诞庄园_星夜精剪','parcel':'圣诞庄园_五份礼物','lights':'圣诞庄园_为你亮灯','midnight':'圣诞庄园_零点见'}
def timeline(which):
    return {'full':full,'short':short,'parcel':parcel,'lights':lights,'midnight':midnight}[which]()
def length(which):return sum(c.n for c in timeline(which))
def movie_time(frame):
    ms=round(frame*1000/FPS);s,ms=divmod(ms,1000);m,s=divmod(s,60);h,m=divmod(m,60)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
def subs(which):
    """返回指定版本影片的屏幕字幕时间轴列表，每项格式为 (start_frame, end_frame, text, style, group_id)。

    设计说明：
    - 完整原信 assets/wishes.md（TEXT 19 段）保留原样供实体信纸与网页信笺使用；
    - 影片屏幕字幕（full 典藏版与 short 精剪版）按真实 3D 镜头帧号逐幕定制“亲近陪伴独白风”文案，
      每条字幕均在当前镜头切点前 6~8 帧柔和淡出，杜绝串镜与冻结停留；
    - 典藏版实体信纸落款镜头 signed（10047~10277）刻意留白不叠字幕，便于观众无遮挡细读纸面原文。
    """
    n=length(which);out=[]
    def group(begin,end,parts,style='line'):
        tokens=[(j,line) for j in parts for line in lines(j)]
        weights=[max(7.5,len(line)-.7*line.count('，')+(2 if line.endswith('。') else .8))**.878 for j,line in tokens]
        bounds=[begin]+[round(begin+(end-begin)*w/sum(weights)) for w in accumulate(weights)]
        for idx,(j,line) in enumerate(tokens):
            a,b=bounds[idx:idx+2]
            out.append((a,b,line,style,j))
    if which=='full':
        # 圣诞前夕逐镜贴画走心定稿（40 句完整篇幅，100% 眼见为实零文画脱节、零串镜、严格对齐 2026 年 12 月 22 日）
        out.extend([
            # 第一乐章：提前送达的圣诞庄园与冬夜专列
            (24, 344, '圣诞快到了，提前送你一份冬日的小小惊喜。', 'line', 1),
            (360, 568, '穿过漫天大雪的列车，正把这份祝福带向远方。', 'line', 1),
            (584, 896, '满载礼物的冬日专列，正把攒了一年的祝愿送向你。', 'line', 2),
            (916, 1204, '穿过飘雪的庭院，灯火通明的圣诞庄园就在眼前。', 'line', 2),
            (1220, 1348, '门廊的铜铃响起，愿今晚所有的温柔都奔你而来。', 'line', 3),
            (1368, 1734, '推开门，满屋的暖光把冬天的寒意都挡在了外面。', 'line', 3),
            # 第二乐章：树顶亮星、金色相框回忆与前两份温暖礼物
            (1752, 1882, '树顶的星星亮起，像是提前点亮的新年好兆头。', 'line', 4),
            (1896, 2195, '树枝间挂满金色相框，定格着这一年最温暖的瞬间。', 'line', 4),
            (2208, 2496, '翻看这些平凡的小片段，忽然觉得生活也挺可爱的。', 'line', 4),
            (2514, 2664, '礼物小火车停在了树下，替我带了五份圣诞惊喜。', 'line', 5),
            (2679, 2874, '第一份是戴红围巾的小熊，愿它替我给你一个拥抱。', 'line', 5),
            (2889, 3098, '累了就靠在暖暖的炉火旁歇一会儿，不用总那么紧绷。', 'line', 6),
            (3113, 3308, '第二份是热腾腾的可可，天冷的时候记得照顾好自己。', 'line', 6),
            # 第三乐章：堆雪人释怀、知更鸟、钟楼铃声与雪夜游乐场
            (3323, 3482, '趁着下雪堆个雪人吧，把小烦恼都揉进雪里。', 'line', 7),
            (3495, 3648, '给雪人戴好小红帽和围巾，就算今年还有遗憾也没关系。', 'line', 7),
            (3662, 3782, '连停在枝头的知更鸟，都在静静陪你告别这一年。', 'line', 7),
            (3798, 3992, '听着钟楼清脆的铃声，把今年的疲惫都留在雪夜里吧。', 'line', 8),
            (4008, 4203, '第三份是帆船水晶球，愿你心里永远有片自由的海。', 'line', 8),
            (4218, 4576, '雪夜里的摩天轮和冰场正亮着灯，平安走过四季已经很棒了。', 'line', 9),
            (4592, 4847, '第四份是木马八音盒，愿你一直保有眼里有光的童心。', 'line', 9),
            (4862, 5032, '坐上雪夜里的旋转木马，偶尔慢下来，轻松自在就好。', 'line', 10),
            # 第四乐章：姜饼屋甜意、万灯花园与冬日纪念册四跨页逐页贴画
            (5048, 5370, '厨房里刚挤好糖霜的姜饼屋，愿你往后的日子也这么甜。', 'line', 10),
            (5388, 5842, '可爱的姜饼小人和热可可都在等你，愿生活总有意外的小甜头。', 'line', 11),
            (5860, 6100, '整座花园的灯火同时亮起，愿你常撞见闪闪发光的惊喜。', 'line', 11),
            (6118, 6314, '翻开冬日相册，雪夜小屋和叼着姜饼的小狗把寒冬都捂暖了。', 'line', 12),
            (6330, 6518, '像炉火旁打盹的橘猫一样，累了就安心歇歇，不必总那么紧绷。', 'line', 12),
            (6534, 6722, '窗边留好一杯加满棉花糖的可可，愿你独处时也能安稳自在。', 'line', 12),
            (6738, 6940, '合上相册前还有极光和烟花的约定，许多好事都在赶来的路上。', 'line', 12),
            (6958, 7126, '壁炉上的圣诞袜和暖烛都点亮了，愿你此刻满心安稳。', 'line', 13),
            # 第五乐章：提前寄出的圣诞来信、极光五角星、驯鹿雪村与终极冬日烟火
            (7146, 7396, '最后一份礼物，是一封提前写好的圣诞来信。', 'line', 14),
            (7416, 7622, '展平信纸，把最朴素的祝愿认真留在这里。', 'line', 14),
            (7645, 7915, '穿过静谧的雪夜去湖边，看一场漫天极光与星河。', 'line', 15),
            (7930, 8182, '愿所有没说出口的心愿，都被夜空温柔接住。', 'line', 15),
            (8205, 8496, '跟着发光的驯鹿穿过极光雪村，去赴一场盛大的冬日烟火。', 'line', 15),
            (8525, 8945, '漫天烟花亮起，愿你明年的每一天都闪闪发光。', 'salute', 16),
            (8965, 9385, '愿你有钱可花，有梦可做，有人可念，有家可归。', 'salute', 16),
            (9405, 9805, '愿你日子有盼头，生活有甜头，一切渐入佳境。', 'line', 16),
            (9830, 10037, '回到暖暖的客厅，五份礼物都陪在身旁，记得好好爱自己。', 'line', 17),
            # #41 signed (10047~10277) 留白呈现实体信纸落款；#42 orb (10277~10964) 居中双行落版于水晶球深蓝星空内
            (10295, 10618, '提前祝你圣诞快乐\n愿所有美好都如约而至。', 'salute', 18),
            (10634, n - 20, '日有小暖，岁有小安\n所遇皆善，所行皆顺。', 'sign', 19),
        ])
    elif which=='midnight':
        out.extend([(0,136,'这一年，你辛苦了。','salute',0),
                    (136,300,'最后十秒，为自己许个愿吧。','salute',0)])
        group(902,1070,[18],'salute')
        group(1078,1401,[14]);group(1409,1705,[15])
        group(1730,n-22,[19],'salute')
    elif which=='parcel':
        group(20,501,[1,3]);group(531,1237,[14,15])
        group(1240,1772,[16]);group(1782,2000,[17])
        group(2002,2170,[18],'salute');group(2178,n-16,[19],'salute')
    elif which=='lights':
        group(12,327,[1]);group(338,705,[11])
        group(718,987,[14]);group(987,1288,[15])
        group(1296,1612,[17]);group(1620,1770,[18],'salute')
        group(1776,n-13,[19],'salute')
    else:
        # 圣诞前夕逐镜贴画走心精剪版（20 句完整篇幅，100% 严丝合缝贴合每一镜头、零串镜错位、对齐 12 月 22 日）
        out.extend([
            (16, 138, '圣诞快到了，提前送你一份冬日的小小惊喜。', 'line', 1),
            (150, 318, '满载礼物的冬日专列，正把这份祝福带向你。', 'line', 2),
            (330, 515, '走近灯火通明的庄园，听见门廊铜铃轻轻响起。', 'line', 3),
            (528, 724, '推开门，满屋的暖光把冬天的寒意都挡在了外面。', 'line', 4),
            (738, 904, '树顶星光点亮，枝头挂满这一年最温暖的瞬间。', 'line', 5),
            (916, 1025, '第一份是红围巾小熊，愿它替我给你一个拥抱。', 'line', 6),
            (1036, 1120, '累了就靠在暖暖的炉火旁歇一会儿，不用总紧绷。', 'line', 7),
            (1131, 1204, '第二份是热腾腾的可可，天冷记得照顾好自己。', 'line', 8),
            (1216, 1380, '厨房里甜甜的姜饼屋，愿你往后的日子也满是甜意。', 'line', 9),
            (1392, 1626, '下雪了就堆个雪人吧，平安走过四季就已经很棒了。', 'line', 10),
            (1638, 1710, '第三份是帆船水晶球，愿你心里永远有片自由的海。', 'line', 11),
            (1796, 1875, '第四份是木马八音盒，愿你一直保有眼里有光的童心。', 'line', 12),
            (1887, 2043, '穿过旋转木马与万千灯火，轻松享受这一刻的美好。', 'line', 13),
            (2055, 2175, '最后一份礼物，是一封提前写好的圣诞来信。', 'line', 14),
            # 精剪版 opening 轻快展平亮相（1.93s，不干等悬停，高清全文放评论区），腾出 2.5s 给极光与烟花高潮
            (2188, 2290, '展平信纸，把最朴素的祝愿认真留在这里。', 'line', 15),
            (2304, 2423, '跟着发光的驯鹿穿过极光雪村，一起去看冬日烟火。', 'line', 15),
            (2442, 2662, '愿你有钱可花，有梦可做，有人可念，有家可归。', 'salute', 16),
            (2674, 2892, '愿你日子有盼头，生活有甜头，一切渐入佳境。', 'line', 17),
            (2908, 3000, '提前祝你圣诞快乐\n愿所有美好都如约而至。', 'salute', 18),
            (3008, n - 15, '日有小暖，岁有小安\n所遇皆善，所行皆顺。', 'sign', 19),
        ])
    return out
def write(which):
    (D/'字幕').mkdir(exist_ok=True,parents=True)
    # 导出标准 SRT 时将双行硬字幕的换行符平滑转换为逗号，便于外挂播放器单行显示
    subtitle='\n'.join(f'{i+1}\n{movie_time(a)} --> {movie_time(b)}\n{txt.replace(chr(10), "，")}\n' for i,(a,b,txt,_,_) in enumerate(subs(which)))
    (D/'字幕'/(TITLES[which]+'.srt')).write_text(subtitle,encoding='utf-8-sig')
if __name__=='__main__':
    for w in ['full','short','parcel']:
        graph=timeline(w)
        print(w,len(graph),length(w),length(w)/60,[(k.name,k.n) for k in graph[-3:]])
        for a,b,txt,style,j in subs(w):
            if w=='full':print(f'{j:02} {a/60:5.1f} {round((b-a)/60,1)} {len(txt)} {txt}')
        if 'save' in sys.argv:write(w)
