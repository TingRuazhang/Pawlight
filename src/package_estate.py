"""Build the portable version without 3-D source frames or absolute paths.
python src/package_estate.py --test         partial QA on the first clips
python src/package_estate.py                strict archive and checksum
"""
from pathlib import Path
import sys,shutil,hashlib,zipfile,json,os,time,re
from web_media import SHOTS
from winter_paper import webp
P=Path(__file__).resolve().parents[1]
W=P/'render/winter';WEB=P/'web'
QA=P/'tests/winter'
NAME='圣诞庄园·离线互动版'
ENTRY='打开圣诞庄园.html'
def sha(file):
    with file.open('rb') as binary:return hashlib.file_digest(binary,'sha256').hexdigest()
def listed(file):
    return json.loads(file.read_text(encoding='utf-8-sig').split('=',1)[1].strip().rstrip(';'))
def pack(test=False):
    ready=listed(WEB/'winter/media.js')
    vp9=listed(WEB/'winter/compat.js')
    if not test:
        assert set(ready)==set(SHOTS),(set(SHOTS)-set(ready),set(ready)-set(SHOTS))
        assert set(vp9)==set(SHOTS),set(SHOTS)-set(vp9)
        assert len(listed(WEB/'winter/rail.js'))==720
    dest=QA/'portable' if test else P/'dist'/NAME
    dest.mkdir(exist_ok=True,parents=True)
    records=set()
    def target(path):
        fp=dest/path
        assert fp.resolve().is_relative_to(dest.resolve()),path
        fp.parent.mkdir(exist_ok=True,parents=True);records.add(fp);return fp
    def add(src,path):
        dst=target(path)
        if dst.is_file() and src.stat().st_size==dst.stat().st_size and src.stat().st_mtime_ns==dst.stat().st_mtime_ns:return
        shutil.copy2(src,dst)
    for src in sorted((WEB/'winter').rglob('*')):
        if src.is_file() and src.suffix in ('.js','.css','.png','.woff2','.txt','.svg','.webp','.mp4','.webm'):
            if src.suffix=='.mp4' and src.stem not in ready:continue
            if src.suffix=='.webm' and src.stem not in vp9 and src.stem!='star':continue
            add(src,src.relative_to(WEB))
    for k in ('photos8_0335','outside_0000','hall_empty_boxes_0335','hall_all_placed_0335'):
        add(P/'raw'/(k+'.png'),'scenes/'+k+'.png')
    for j,last in enumerate([58,58,58,78,93]):
        name=f'gift{j}'
        add(W/name/'0000.png',f'scenes/{name}_0000.png')
        add(W/name/('%04d.png'%(SHOTS[name]-1)),f'scenes/{name}_{last:04}.png')
    add(W/'fireworks/0000.png','scenes/fireworks3d_loop_0000.png')
    for i in [0,147,284,379,479,551,624,741,839]:
        src=W/f'arrival/{i:04}.png'
        dst=target(f'winter/stills/arrival_{i}.webp')
        if not dst.exists() or src.stat().st_mtime>dst.stat().st_mtime:dst.write_bytes(webp(src,1920,86))
    for j in range(8):
        name='user_%02d.png'%(j+1)
        add(P/'assets/user'/name,'pictures/'+name)
    add(P/'audio/star.m4a','audio/star.m4a')
    # The same entry point runs unmodified offline. The only path changes
    # move three parent folders into this directory and redirect last-resort
    # backups to actual, packaged sources.
    doc=(WEB/'index.html').read_text(encoding='utf-8-sig')
    doc=doc.replace('<html lang="zh-CN">','<html lang="zh-CN" data-edition="portable">')
    doc=re.sub(r'\s*<source src="\.\./audio/star\.wav"[^>]+>','',doc)
    doc=doc.replace('../audio/','./audio/').replace('../assets/user/','./pictures/').replace('../assets/cinematic_60fps.mp4','./winter/arrival.mp4')
    doc=doc.replace('../raw/','./scenes/').replace('../dist/封面.png','./winter/stills/arrival_0.webp').replace('./scenes/outside_0001.png','./winter/stills/arrival_147.webp')
    doc=doc.replace('./scenes/entry_0335.png','./winter/stills/arrival_839.webp').replace('./scenes/outside_0123.png','./winter/stills/arrival_284.webp')
    doc=doc.replace('./scenes/fireworks3d_0000.png','./winter/clear.png')
    doc=doc.replace('./scenes/companion8_0335.png','./scenes/hall_all_placed_0335.png').replace('./scenes/companion_0335.png','./scenes/photos8_0335.png')
    for i in range(8):doc=doc.replace(f'../assets/photo{i}.jpg',f'./winter/art/print{i}.webp')
    doc=doc.replace('../tests/postC_0093.png','./scenes/gift4_0093.png').replace('../tests/postC_0051.png','./scenes/gift4_0000.png')
    assert '../' not in doc and 'data-edition=' in doc
    target(ENTRY).write_text(doc,encoding='utf8')
    readme=WEB/'离线版说明.txt'
    if readme.exists():add(readme,readme.name)
    elif not test:raise FileNotFoundError(readme)
    report=QA/('portable_test.json' if test else 'portable_manifest.json')
    manifest={f.relative_to(dest).as_posix():dict(size=f.stat().st_size,sha256=sha(f)) for f in sorted(records)}
    report.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
    print(dest/ENTRY,len(records),'files',round(sum(k['size'] for k in manifest.values())/1e6,1),'MB',flush=True)
    if test:return
    output=P/'dist'/(NAME+'.zip')
    tmp=W/'estate-archive.inprogress'
    with zipfile.ZipFile(tmp,'w') as archive:
        for f in sorted(records):
            ext=f.suffix
            compress=zipfile.ZIP_DEFLATED if ext in ['.css','.js','.svg','.html','.txt'] else zipfile.ZIP_STORED
            archive.write(f,NAME+'/'+f.relative_to(dest).as_posix(),compress_type=compress)
    with zipfile.ZipFile(tmp,'r') as archive:
        assert len(archive.namelist())==len(records)
        assert archive.testzip() is None
        for path,info in manifest.items():
            entry=archive.getinfo(NAME+'/'+path)
            assert not Path(entry.filename).is_absolute() and '..' not in entry.filename
            assert entry.file_size==info['size']
            with archive.open(entry) as h:assert hashlib.file_digest(h,'sha256').hexdigest()==info['sha256']
    tmp.replace(output)
    print('ZIP verified',output,output.stat().st_size,sha(output))
if __name__=='__main__':pack('--test' in sys.argv)

