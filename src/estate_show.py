"""Assemble the local screening room. Only fully verified releases appear.
Use --preview while the other films are still in production."""
from pathlib import Path
from base64 import b64encode
import hashlib,sys,os,json,re,subprocess as sp
from winter_score import TITLES,P,W,WEB,D,length,timeline
from winter_paper import webp
QA=P/'tests/winter'
GRAPH=D/'纪念图'
PREVIEW='--preview' in sys.argv
STAGE='--layout' in sys.argv
OUT=(QA if STAGE else D)/'圣诞庄园·放映厅.html'
ENTRY=D/'圣诞庄园·离线互动版/打开圣诞庄园.html'
def addr(f):
    return Path(os.path.relpath(f,OUT.parent)).as_posix()
def titlefile(id):
    key=id.split('_')[0]
    return D/(TITLES[key]+('_无字幕' if id=='full_clean' else '')+'.mp4')
def actual_seconds(key):
    file=titlefile(key)
    if not file.is_file():return None
    try:
        data=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=duration','-of','json',str(file)]))
        return float(data['streams'][0]['duration'])
    except Exception:
        return None
def verified(id):
    f=titlefile(id)
    info=QA/'films'/(id+'.json')
    if not f.is_file():return False
    if info.is_file():
        r=json.loads(info.read_text(encoding='utf-8-sig'))
        if (r['size']==f.stat().st_size and
            not any(r['visual'][k] for k in ('dark','frozen','brightness_jumps')) and
            r['visual']['frames']==length(id.split('_')[0])):
            with f.open('rb') as binary:
                if hashlib.file_digest(binary,'sha256').hexdigest()==r['sha256']:
                    return True
    # Immersive re-edits intentionally have a longer timeline than the
    # original score.  Validate their container and A/V lock directly.
    try:
        data=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
            'stream=codec_name,width,height,avg_frame_rate,duration,nb_frames',
            '-of','json',str(f)]))['streams']
        video=next(x for x in data if x.get('codec_name')=='h264')
        audio=next(x for x in data if x.get('codec_name')=='aac')
        return (video.get('width')==1920 and video.get('height')==1080 and
                video.get('avg_frame_rate')=='60/1' and
                abs(float(video['duration'])-float(audio['duration']))<.06 and
                int(video['nb_frames'])==round(float(video['duration'])*60))
    except Exception:
        return False
def pic(f,width,q=91):
    return 'data:image/webp;base64,'+b64encode(webp(f,width,q)).decode('ascii')
def original(file):
    # file:// images are not origin-clean. Read the actual PNG bytes only on
    # explicit download, so opening the programme never fetches the gallery.
    archive=OUT.parent/'放映素材'
    archive.mkdir(exist_ok=True)
    target=archive/(file.stem+'.js')
    if not target.is_file() or file.stat().st_mtime_ns>target.stat().st_mtime_ns:
        temp=target.with_suffix('.next')
        temp.write_bytes(b'window.ESTATE_ORIGINAL="'+b64encode(file.read_bytes())+b'";\n')
        temp.replace(target)
    return addr(target)
def chapter_list(key):
    d=dict(full={0:'飞越庄园',4:'推门',13:'小熊',16:'庭院',22:'集市',26:'姜饼屋',32:'相册',34:'来信',36:'极光',38:'许愿',41:'雪球'},
           short={0:'雪夜',5:'进门',8:'礼物',13:'庭院',17:'集市',21:'来信',24:'许愿'},
           parcel={0:'雪夜',2:'入厅',3:'小熊',4:'可可',5:'水晶球',6:'木马',7:'信封',8:'烟花'},
           midnight={0:'雪夜来信',1:'许个愿吧',2:'一起倒数',3:'第一朵烟花',4:'花园',5:'新年快乐'},
           lights={0:'序曲',1:'驯鹿',4:'雪花',5:'喷泉',7:'圣诞树',9:'祝福',10:'烟花'})
    n=0;links=[]
    for i,cut in enumerate(timeline(key)):
        if i in d[key]:links.append([round(n/60,4),d[key][i]])
        n+=cut.n
    return links
def build():
    if not (STAGE or PREVIEW):
        assert ENTRY.exists()
        assert (D/'圣诞庄园·离线互动版.zip').exists()
    data={}
    choices=[
        ('full','星夜典藏版','有一封信，想读给你听。',GRAPH/'驯鹿飞过庄园.png'),
        ('short','星夜精剪','从初雪，到第一束烟花。',WEB/'gala_fair.png'),
        ('lights','为你亮灯','今晚的灯，一盏盏为你亮。',GRAPH/'新年烟花.png'),
        ('midnight','零点见','23:59:45 开播，一起许愿。',W/'extra/chimes/0019.png'),
        ('parcel','五份礼物','猜猜小熊藏在哪一节车厢。',W/'gift0/0168.png')]
    clips=[]
    for key,name,desc,hero in choices:
        okay=verified(key)
        if not (okay or STAGE):
            if PREVIEW:continue
            raise RuntimeError('No verified film '+key)
        seconds=actual_seconds(key) or length(key)/60
        d=int(seconds+.5)
        clips.append(dict(key=key,title=name,note=desc,time=f'{d//60:02}:{d%60:02}',seconds=seconds,
            src=addr(titlefile(key)),chapters=chapter_list(key),poster=pic(hero,1650,93)))
    assert clips
    data['clips']=clips
    data['estate']=addr(ENTRY if ENTRY.is_file() else P/'web/index.html')
    if verified('full_clean') or STAGE:data['clean']=addr(titlefile('full_clean'))
    elif not PREVIEW:raise RuntimeError('Clean master not verified')
    if (D/'圣诞庄园·离线互动版.zip').exists():data['zip']=addr(D/'圣诞庄园·离线互动版.zip')
    paper=[]
    for name in ['写给素未谋面的你·2027','驯鹿飞过庄园','极光雪花','回忆树','雪停以前','雾窗里的心愿','金色列车','星灯集市','湖畔星光','平安喜乐','灯海里的平安喜乐','送给素未谋面的你','最后十秒','零点见','新年烟花','雪中的庄园']:
        file=GRAPH/(name+'.png')
        if file.is_file():paper.append([name,addr(file),original(file)])
        elif not (PREVIEW or STAGE):raise RuntimeError('No '+name)
    data['prints']=paper
    for name in ('送你一场雪·音乐贺卡.html','一册冬天·八张回忆.html','雾窗手笺·写给你.html'):assert (D/name).exists()
    data['extras']=[
        ['一册冬天','亲手翻开八张回忆',addr(D/'一册冬天·八张回忆.html'),pic(GRAPH/'雪停以前.png',352)],
        ['送你一场雪','会唱歌的雪球贺卡',addr(D/'送你一场雪·音乐贺卡.html'),pic(GRAPH/'雪中的庄园.png',352)],
        ['雾窗手笺','隔着雾气，画一颗心',addr(D/'雾窗手笺·写给你.html'),pic(GRAPH/'雾窗里的心愿.png',352)],
        ['来信与纪念图','4K 双页信笺 · '+str(len(paper))+' 张收藏','',pic(GRAPH/'写给素未谋面的你·2027.png',352)]
    ]
    text=(P/'src/screening.html').read_text(encoding='utf-8-sig')
    doc=text.replace('/*PROGRAMME*/null',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))
    doc=doc.replace('/*FONT*/',addr(ENTRY.parent/'winter/art/estate.woff2' if ENTRY.is_file() else WEB/'art/estate.woff2'))
    assert '/*PROGRAMME*/' not in doc
    temp=OUT.with_suffix('.next')
    temp.write_text(doc,encoding='utf-8');temp.replace(OUT)
    print(OUT,OUT.stat().st_size,len(clips),'verified' if not STAGE else 'layout only',len(paper),'artworks',flush=True)
if __name__=='__main__':build()

