"""Pack a self-contained audience copy of the theatre, free of work files.
The web edition appears once as an unpacked directory. Build only after
the separate interactive release has passed file, browser and movie checks.
--test packs only a verified in-production selection under tests/winter.
"""
import json,sys,hashlib,zipfile,os,subprocess as sp,shutil
from pathlib import Path
from winter_score import P,W,D,TITLES
from package_estate import sha,NAME,ENTRY
import estate_show as show

QA=P/'tests/winter'
STUDY='--test' in sys.argv
ROOT='圣诞庄园·冬夜典藏'
HOME='圣诞庄园·放映厅.html'
FOLDER=QA/('collection-study' if STUDY else 'collection')
FOLDER.mkdir(parents=True,exist_ok=True)
READ='''圣诞庄园　·　冬夜典藏
送给素未谋面的你

请将整个压缩包解压到本地，双击「圣诞庄园·放映厅.html」。
用电脑上的 Chrome 或 Edge 打开，画面与音乐都放在这份礼物里。

想看电影
点右边的片名开始播放。可以从画面下方的章节进入，也可以直接打开 MP4。
《星夜典藏版》保留了整首《圣诞星》和一封完整的信。
《星夜精剪》把庄园里的一晚剪进了五十二秒。
《为你亮灯》送你一座会变色的花园。天上有驯鹿、雪花和圣诞树。
《五份礼物》从一声门铃开始，跟着小火车去拆礼物。
《零点见》是跨年的约定。先打开文件，在 23:59:45 开始播放。
前五秒留给许愿，接着一起倒数十秒。第一束烟花在第 15 秒亮起。
播放器和音响可能有延迟，想和现场钟声对齐可以提前试放。

想推门进去
点右上角「进入互动庄园」，也可以单独打开「圣诞庄园·离线互动版」。
点照片、礼物、树顶星星、壁炉上的座钟，或在右边的雾窗上写下祝福。
玩法和保存方式写在互动版文件夹中的「离线版说明.txt」。

想带走一份祝福
《一册冬天》可以亲手翻页，《送你一场雪》可以摇雪，敲一段自己的旋律。
《雾窗手笺》里有一杯留给你的热可可，还有一颗会自己画出来的心。
三个网页都可以单独打开。在庄园里换照片、录钟声或在玻璃上写几个字，
就能把相册和贺卡换成自己的版本。
长片有单独的无字幕版。五份 SRT 字幕与影片分开放，以免重叠。
「纪念图」里有一张 3840 × 2160 的双页信笺。

这些文件只在本地打开。转交之前，请留意其中包含的照片和音乐。
移动整套作品时，请保留目录结构。

新年快乐，陌生人。
愿你我皆是这人间的幸运儿。
'''
def checked(name):
    assert isinstance(name,str) and name and '\\' not in name
    assert not Path(name).is_absolute() and not Path(name).drive and '..' not in Path(name).parts,name
    assert not name.startswith(('http:','https:','file:','//')),name
    return name

def prepare():
    if not STUDY:
        release=json.loads((QA/'release/latest.json').read_text(encoding='utf8'))
        assert release['sha256']==sha(D/(NAME+'.zip'))
        qc=json.loads((QA/'release'/release['sha256'][:15]/'check.json').read_text(encoding='utf8'))
        assert qc['media']['decoded_tracks']==44 and len(qc['browser'])>=20 and 'window' in qc['browser'] and not any(item['exit_code'] for item in qc['browser'].values())
    source=QA/'portable' if STUDY else D/NAME
    manifest=json.loads((QA/('portable_test.json' if STUDY else 'portable_manifest.json')).read_text(encoding='utf8'))
    paths={}
    for name,item in manifest.items():
        path=source/checked(name)
        assert path.stat().st_size==item['size'] and sha(path)==item['sha256'],name
        paths[NAME+'/'+name]=path
    assert NAME+'/'+ENTRY in paths
    html=(D/HOME).read_text(encoding='utf8')
    at=html.index('const data=')+len('const data=')
    data,extent=json.JSONDecoder().raw_decode(html,at)
    data.pop('zip',None)
    if STUDY:
        data['estate']=NAME+'/'+ENTRY
        html=html.replace('../web/winter/art/estate.woff2',NAME+'/winter/art/estate.woff2')
        # The font replacement can precede the programme.
        at=html.index('const data=')+len('const data=')
        _,extent=json.JSONDecoder().raw_decode(html,at)
    assert data['estate']==NAME+'/'+ENTRY
    doc=html[:at]+json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+html[extent:]
    assert '../' not in doc and (NAME+'/winter/art/estate.woff2') in doc
    home=FOLDER/HOME
    home.write_text(doc,encoding='utf8');paths[HOME]=home
    def select(k):
        key=checked(k)
        assert (D/key).is_file(),key
        paths[key]=D/key
    for clip in data['clips']:
        name=clip['key'];assert show.verified(name),name
        assert clip['src']==show.titlefile(name).name
        select(clip['src']);select('字幕/'+TITLES[name]+'.srt')
    if 'clean' in data:
        assert show.verified('full_clean')
        select(data['clean'])
    for _,img,js in data['prints']:
        select(img);select(js)
    for _,_,link,_ in data['extras']:
        if link:select(link)
    if not STUDY:
        assert len(data['clips'])==5 and len(data['prints'])==16 and 'clean' in data and len(data['extras'])==4
        guide=FOLDER/'开始观看.txt'
        guide.write_text(READ,encoding='utf-8-sig')
        paths[guide.name]=guide
        paths['纪念图/新年信原文.md']=P/'assets/wishes.md'
    return paths

def collect():
    paths=prepare()
    archive=(FOLDER if STUDY else D)/(ROOT+'.zip')
    tmp=FOLDER/'packed.partial'
    report={}
    with zipfile.ZipFile(tmp,'w',allowZip64=True) as z:
        for name,f in sorted(paths.items()):
            checked(name)
            digest=sha(f)
            report[name]=[f.stat().st_size,digest]
            method=zipfile.ZIP_DEFLATED if f.suffix in ('.js','.css','.txt','.srt','.svg','.md','.html') else zipfile.ZIP_STORED
            z.write(f,ROOT+'/'+name,compress_type=method)
    stamp=sha(tmp);root=FOLDER/stamp[:15]
    root.mkdir(exist_ok=True,parents=True)
    total=0
    with zipfile.ZipFile(tmp) as z:
        assert len(z.infolist())==len(paths)
        assert {k.filename for k in z.infolist()}=={ROOT+'/'+name for name in paths}
        for item in z.infolist():
            dst=(root/item.filename).resolve()
            assert dst.is_relative_to((root/ROOT).resolve())
            name=item.filename[len(ROOT)+1:]
            size,digest=report[name]
            assert size==item.file_size
            dst.parent.mkdir(exist_ok=True,parents=True)
            with z.open(item) as src,dst.open('wb') as out:
                shutil.copyfileobj(src,out,length=1024*1024)
            assert sha(dst)==digest and dst.stat().st_size==size,name
            total+=size
    entry=root/ROOT/HOME
    print('Extracted and matched',len(paths),'files',total,'bytes',flush=True)
    sp.run([sys.executable,'-u',QA/'screening.py',entry.as_uri(),'sample' if STUDY else 'collection'],check=True,cwd=P)
    tmp.replace(archive)
    result={'sha256':stamp,'bytes':archive.stat().st_size,'count':len(paths),'uncompressed_bytes':total,
            'file':archive.name,'entry':entry.as_uri(),'files':report}
    (FOLDER/'checked.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(archive,archive.stat().st_size,stamp,flush=True)
if __name__=='__main__':collect()

