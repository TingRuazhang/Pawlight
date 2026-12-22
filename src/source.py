from pathlib import Path
import sys, subprocess, concurrent.futures, math, json, os, re
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def grab(url,p):
    if p.exists() and p.stat().st_size>1000:return True
    p.parent.mkdir(parents=True,exist_ok=True)
    r=subprocess.run(['curl.exe','--max-time','100','-fLsS','--retry','1','-o',str(p),url],capture_output=True)
    return r.returncode==0
def thumb(i):
    dest=Path('assets/index')/(i+'.jpg')
    for s in ['pexels-photo-','pexels-video-','free-video-']:
        if grab('https://images.pexels.com/videos/'+i+'/'+s+i+'.jpeg?auto=compress&cs=tinysrgb&w=544&h=306&fit=crop',dest):
            return dest
    return None
def getvideo(i):
    url='https://www.pexels.com/download/video/'+i+'/'
    dest=Path('assets/footage')/(i+'.mp4')
    r=subprocess.run(['curl.exe','-IsS','--max-time','14',url],capture_output=True)
    loc=next((l.split(': ',1)[1] for l in r.stdout.decode('utf8','ignore').splitlines() if l.lower().startswith('location: ')),url)
    print(i,loc,flush=True)
    if grab(loc,dest):print(dest,dest.stat().st_size,flush=True)
    else:print('ERROR',i)
def sheet(ilst,key):
    n=4;w,h=358,204
    canvas=Image.new('RGB',(n*w,math.ceil(len(ilst)/n)*h),'#161718')
    d=ImageDraw.Draw(canvas);font=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',16)
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for j,(i,file) in enumerate(zip(ilst,pool.map(thumb,ilst))):
            x=j%n*w;y=j//n*h
            if file:
                try:
                    im=Image.open(file);im.thumbnail((w-3,h-3))
                    canvas.paste(im,(x+(w-im.width)//2,y))
                except:pass
            d.rectangle((x,y+h-24,x+94,y+h),fill='black')
            d.text((x+3,y+h-21),i,fill='white',font=font)
    canvas.save('tests/'+key+'.jpg',quality=91)
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='get':
        with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(getvideo,a[1:]))
    elif a[0]=='view':
        for i in a[1:]:
            p='assets/footage/'+i+'.mp4'
            probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration,width,height,avg_frame_rate','-of','json',p]))['streams'][0]
            print(i,probe)
            f=float(probe['duration'])
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',p,'-vf','fps='+str(6/f)+',scale=416:234:force_original_aspect_ratio=decrease,pad=416:234:(ow-iw)/2:(oh-ih)/2,tile=3x2','-frames:v','1','-q:v','2','tests/clip_'+i+'.jpg'])
    else:sheet(a[1:],a[0])
