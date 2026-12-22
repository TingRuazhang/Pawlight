"""Prepare the typographic stock that is physically bound into the 3-D photo album.
Every image is placed at its native aspect ratio, retaining its full perimeter.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
base=Path(__file__).resolve().parents[1]
out=base/'render/winter/pages'
out.mkdir(parents=True,exist_ok=True)
art=(base/'web/winter/art').as_uri()
photos=(base/'assets/user').as_uri()
captions=[
('雪停以前','在窗台给你留一盏灯。','THE FIRST SNOW'),
('姜饼香','它一听见纸袋响，就跑来了。','A SWEET ENCOUNTER'),
('橘子色的梦','炉火还没熄，猫先睡了。','FIRESIDE'),
('圣诞树下','最后一颗星，我们一起挂。','CHRISTMAS EVE'),
('初雪见面','它的围巾，明天还给你。','A WINTER FRIEND'),
('留一杯给你','你的那一杯，多加了棉花糖。','TWO CUPS'),
('一起看过的光','那一晚，湖里也有一片天。','NORTHERN LIGHTS'),
('零点的约定','下次看烟花，记得许愿。','AFTER MIDNIGHT')
]
order=[1,2,5,6,7,8,3,4]
html='''<!doctype html><meta charset="UTF-8"><style>
* { margin:0;box-sizing:border-box }
body{position:relative;width:2000px;height:2000px;color:#7a491e;text-align:center;background:#f8ecd0;overflow:hidden;font-family:"Noto Serif SC","SimSun",serif}
main{position:absolute;inset:49px;box-shadow:inset 0 0 0 3px #be8f48, inset 0 0 0 12px #fff1d2, inset 0 0 0 13px #d19b54;z-index:2}
body:before{content:'';position:absolute;inset:0;background:linear-gradient(164deg,#fffdf12b,#e0a0541e),url("ART/grain.svg") center/312px;opacity:.82}
.spray{position:absolute;top:17px;width:426px;z-index:2}
.left .spray {left:15px}
.right .spray {right:15px;transform:scaleX(-1)}
.card{position:absolute;left:50%;top:48.6%;transform:translate(-50%,-50%) rotate(-2.2deg);width:1628px;background:#fffcf0;padding:27px 27px 31px;outline:1.9px solid #bf8d50;box-shadow:9px 16px 21px #50321250}
.right .card{transform:translate(-50%,-50%) rotate(2.2deg)}
.photo{width:100%;height:auto;display:block}
.portrait .card{width:948px}.square .card{width:1330px}
header{position:absolute;top:119px;left:0;right:0;font:500 49px Georgia;letter-spacing:16px;text-transform:uppercase;color:#80502d}
header:before,header:after{content:'';display:inline-block;background:linear-gradient(90deg,transparent,#966a32);width:129px;height:3px;vertical-align:middle;margin:0 40px}
header:after{transform:rotate(180deg)}
h2{position:absolute;top:1665px;left:0;right:0;color:#7d1520;font:400 128px/1.1 'STXingkai','STKaiti',serif;letter-spacing:18px}
p{position:absolute;top:1820px;left:0;right:0;color:#574124;font:600 52px/1.15 "Noto Serif SC",SimSun,serif;letter-spacing:4px}
.portrait h2,.square h2{top:1711px;font-size:98px}
.portrait p,.square p{top:1825px;font-size:46px}
.num{position:absolute;bottom:112px;right:123px;font:italic 59px Georgia;color:#91642a}
.left .num{right:auto;left:123px}
.copper{position:absolute;left:97px;right:97px;top:218px;height:1600px;z-index:-1;overflow:hidden}
.star{position:absolute;font-family:Georgia;line-height:1;color:#b2863e}
.a{left:0;top:12%;border-top:5px solid #cca366;border-left:5px solid #cca366}
.clip{position:absolute;width:72px;height:72px;display:block;box-shadow:0 1px 5px #43301482;border-radius:4px}
.tl{left:-6px;top:-6px;background:linear-gradient(135deg,#815623,#edc876 34%,#976735 49%,transparent 50%);clip-path:polygon(0 0,0 100%,100% 0)}
.tr{right:-6px;top:-6px;background:linear-gradient(225deg,#815623,#edc876 34%,#976735 49%,transparent 50%);clip-path:polygon(0 0,100% 100%,100% 0)}
.bl{left:-6px;bottom:-6px;background:linear-gradient(45deg,#815623,#edc876 34%,#976735 49%,transparent 50%);clip-path:polygon(0 0,0 100%,100% 100%)}
.br{right:-6px;bottom:-6px;background:linear-gradient(315deg,#815623,#edc876 34%,#976735 49%,transparent 50%);clip-path:polygon(100% 100%,100% 0,0 100%)}
</style><body><main></main><img class="spray" src="ART/spray.svg"><header></header>
<div class="copper"></div><div class="card"><img class="photo">
<i class="clip tl"></i><i class="clip tr"></i><i class="clip bl"></i><i class="clip br"></i></div>
<h2></h2><p></p><div class="num"></div>
<script>
const $=q=>document.querySelector(q);
for(let i=0;i<41;i++){
  const n=document.createElement('span');n.className='star';
  const x=(i*19.455+2.7)%100,y=(i*3.746+19.2)%100;
  const w=(17*i%52)+24;
  n.textContent='✦';n.style.cssText='top:'+y+'%;left:'+x+'%;font-size:'+w+'px;opacity:'+(i%5*.063+.26);
  $('.copper').append(n);
}
window.stock=async([i,n,caption])=>{
  $('body').className=(i%2?'right ':'left ')+(n>4?(n===8?'square':'portrait'):'wide');
  $('header').textContent=caption[2];$('h2').textContent=caption[0];$('p').textContent=caption[1];
  $('.num').textContent='0'+(i+1);
  $('.photo').src="PHOTOS/user_0"+n+'.png';
  await Promise.all([...document.images].map(x=>x.decode()));await document.fonts.ready;
}
</script>'''.replace('ART/',art+'/').replace('PHOTOS/',photos+'/')
(out/'stock.html').write_text(html,encoding='utf8')
with sync_playwright() as pp:
    b=pp.chromium.launch(channel='chrome',headless=True)
    p=b.new_page(viewport=dict(width=2000,height=2000),device_scale_factor=1)
    p.goto((out/'stock.html').as_uri())
    for i,num in enumerate(order):
        p.evaluate('([idx,id,cap])=>window.stock([idx,id,cap])',[i,num,captions[i]])
        p.screenshot(path=str(out/f'{i}.png'))
        print(i,order[i],captions[i][0])
    b.close()
(out/'layout.json').write_text(json.dumps({'order':order,'captions':captions},ensure_ascii=False,indent=2),encoding='utf8')

