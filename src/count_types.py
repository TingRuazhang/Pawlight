"""Produce the ten original enamel leaves for the flip clock. Regenerate
before the 'chimes' camera negative. No stills are used for animation."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]
OUT=P/'render/winter/flaps'
def draw(n):
    w,h=1024,1136
    y,x=np.ogrid[:h,:w]
    z=np.clip(1-((x-.51*w)/w)**2-((y-.371*h)/h)**2,0,1)
    canvas=np.empty((h,w,3),dtype='uint8')
    for j,(a,b) in enumerate([(14,34),(14,59),(26,65)]):canvas[:,:,j]=a+(b-a)*z*z
    im=Image.fromarray(canvas)
    line=ImageDraw.Draw(im)
    color='#e8b660';pale='#fff3c9'
    for k in (19,30,44):line.rounded_rectangle((k,k,w-k,h-k),66-k*.5,outline=color if k==30 else '#936e40',width=4 if k==30 else 2)
    for sx in (-1,1):
        for sy in (-1,1):
            cx=w*.5+sx*(w*.5-95);cy=h*.5+sy*(h*.5-95)
            for L in range(2):
                xy=[(cx+sin(i*pi/4)*s,cy+cos(i*pi/4)*s) for i in range(8) for s in [(.22 if i%2 else 1)*(42-L*12)]]
                line.polygon(xy,fill=color if L==0 else pale)
            for j in range(3):
                r=6-j*1.533
                for k in (-1,1):
                    a,b=(cx-sx*(67+j*24),cy) if k<0 else (cx,cy-sy*(67+j*24))
                    line.ellipse((a-r,b-r,a+r,b+r),fill=color)
    mask=Image.new('L',(w,h))
    face=ImageFont.truetype('C:/Windows/Fonts/times.ttf',868 if n==10 else 1044)
    d=ImageDraw.Draw(mask)
    a,b,c,f=d.textbbox((0,0),str(n),font=face)
    xx=(w-a-c)*.5;yy=(h-b-f)*.5-2
    line.text((xx+4,yy+11),str(n),fill='#140f15',font=face,stroke_width=7,stroke_fill='#140f15')
    line.text((xx,yy),str(n),fill='#ffffde',font=face,stroke_width=6,stroke_fill=color)
    d.text((xx,yy),str(n),fill=255,font=face)
    # Gold edges and fine pearlescent highlights, printed on both sides.
    for j,(low,hi) in enumerate([(241,255),(191,244),(117,211)]):
        canvas[:,:,j]=low+(hi-low)*np.clip(.654+.379*np.cos(y*.014+.71+x*.0012),0,1)
    im.paste(Image.fromarray(canvas),mask=mask)
    im.save(OUT/f'{n:02d}.png')
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for i in range(1,11):draw(i)

