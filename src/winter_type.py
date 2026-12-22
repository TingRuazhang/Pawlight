"""Small offline serif for original UI strings and personal wishes."""
from fontTools import subset
from fontTools.ttLib import TTFont
from pathlib import Path
import os,re
p=Path(__file__).resolve().parents[1]
folder=p/'web/winter'
content=[p/'web/index.html',p/'src/screening.html',p/'src/estate_show.py',
         *folder.glob('*.css'),*(k for k in folder.glob('*.js') if k.stat().st_size<160000)]
text=''.join(k.read_text(encoding='utf-8-sig') for k in content)
chars=set(''.join(re.findall('[\u3000-\u9fa5\uff00-\uffef]',text))+'夜游纪念圣诞星温暖愿望岁月烟花绚烂童话列车雪地脚印风景紫色礼物冰河湖畔天空夜灯放大阅读关闭返回保存手札陌生人亲爱的圣诞快乐点亮树树枝冬季相逢重见再会')
chars.update(map(chr,range(32,127)))
chars.update('·’“”‘’～—、，。？！…✦' )
opt=subset.Options()
opt.name_IDs=[0,1,2,3,4,5,6,13,14,16,17]
opt.layout_features=['kern','locl','ccmp','liga']
font=TTFont('C:/Windows/Fonts/NotoSerifSC-VF.ttf')
sub=subset.Subsetter(options=opt)
sub.populate(text=''.join(chars))
sub.subset(font)
for n in font['name'].names:
    if n.nameID in (1,3,4,6,16):
        n.string=('PawlightSerif-Book' if n.nameID==6 else 'Pawlight Serif').encode(n.getEncoding())
font.flavor='woff2'
f=folder/'art/estate.woff2'
font.save(f)
# 优先从环境变量 BLENDER_OFL_PATH 或既有 art/OFL.txt 读取 SIL OFL 1.1 许可证全文
spdx_env=os.environ.get('BLENDER_OFL_PATH')
ofl_fallback=folder/'art/OFL.txt'
if spdx_env and Path(spdx_env).is_file():
    (folder/'art/OFL.txt').write_text('Pawlight Serif · subset of Noto Serif SC. © 2017-2023 Adobe (http://www.adobe.com/).\n\n'+Path(spdx_env).read_text(encoding='utf8'),encoding='utf8')
elif not ofl_fallback.is_file():
    ofl_fallback.write_text('Pawlight Serif · subset of Noto Serif SC (SIL Open Font License 1.1).\n',encoding='utf8')
print('Glyphs:',len(font.getGlyphOrder()),'size:',f.stat().st_size)

