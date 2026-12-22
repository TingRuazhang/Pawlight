"""生成高清精修的封面卡片与 3D 烟花结尾卡片（dist/封面.png、dist/许愿结尾.png）。

统一采用 Blender 真 3D 建模的欧式圣诞庄园雪夜画面与固定正面居中 3D 烟花画面，
搭配底部磨砂玻璃细金双框礼牌，确保文字清晰锐利且上半屏漫天烟花与庄园尖塔完整无遮挡。
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
DIST.mkdir(exist_ok=True)


def load_font(names: list[str], size: int) -> ImageFont.FreeTypeFont:
    """按优先级加载中文字体，缺省回退微软雅黑。"""
    for name in names:
        p = Path("C:/Windows/Fonts") / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", size)


def draw_bottom_glass_plaque(
    im: Image.Image,
    title: str,
    subtitle: str,
    kicker: str = "",
    plaque_w: int = 1020,
    plaque_h: int = 248,
    bottom_margin: int = 44,
) -> Image.Image:
    """在画面底部绘制与网页首尾呼应的半透明磨砂细金双框玻璃礼牌，绝不遮挡庄园与漫天烟花。"""
    w, h = im.size
    x0 = (w - plaque_w) // 2
    y0 = h - bottom_margin - plaque_h
    x1, y1 = x0 + plaque_w, y0 + plaque_h

    # 局部柔和磨砂底色
    crop_blur = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(radius=14))
    mask = Image.new("L", (plaque_w, plaque_h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, plaque_w - 1, plaque_h - 1), radius=22, fill=255)
    im.paste(crop_blur, (x0, y0), mask)

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((x0, y0, x1, y1), radius=22, fill=(14, 24, 42, 186), outline=(242, 204, 132, 200), width=2)
    d.rounded_rectangle((x0 + 8, y0 + 8, x1 - 8, y1 - 8), radius=16, outline=(242, 204, 132, 95), width=1)

    f_kick = load_font(["GARA.TTF", "georgia.ttf"], 17)
    f_title = load_font(["STKAITI.TTF", "simkai.ttf"], 54)
    f_sub = load_font(["STKAITI.TTF", "STSONG.TTF", "msyh.ttc"], 30)

    if kicker:
        kw = d.textlength(kicker, font=f_kick)
        d.text(((w - kw) * 0.5, y0 + 26), kicker, font=f_kick, fill=(242, 204, 132, 225))

    tw = d.textlength(title, font=f_title)
    d.text(((w - tw) * 0.5, y0 + 66), title, font=f_title, fill=(255, 242, 206, 255), stroke_width=1, stroke_fill=(20, 12, 14, 200))

    # 装饰细金分隔线
    ly = y0 + 148
    d.line((w // 2 - 260, ly, w // 2 - 18, ly), fill=(238, 196, 118, 195), width=2)
    d.line((w // 2 + 18, ly, w // 2 + 260, ly), fill=(238, 196, 118, 195), width=2)
    d.polygon([(w // 2, ly - 6), (w // 2 + 6, ly), (w // 2, ly + 6), (w // 2 - 6, ly)], fill=(255, 234, 174, 235))

    sw = d.textlength(subtitle, font=f_sub)
    d.text(((w - sw) * 0.5, y0 + 172), subtitle, font=f_sub, fill=(248, 224, 178, 250))

    return Image.alpha_composite(im, ov)


def make_cover() -> Image.Image:
    im = Image.open(ROOT / "raw" / "outside_0000.png").convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    im = draw_bottom_glass_plaque(
        im,
        title="圣诞庄园 · 写给素未谋面的你",
        subtitle="里面有五份礼物，也有一封写给你的信",
        kicker="PAWLIGHT · 2027 CHRISTMAS MANOR",
        plaque_w=920,
        plaque_h=236,
    )
    return im.convert("RGB")


def make_finale() -> Image.Image:
    src = ROOT / "raw" / "fireworks3d_loop_0036.png"
    if not src.exists():
        src = ROOT / "raw" / "fireworks3d_0068.png"
    im = Image.open(src).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    im = draw_bottom_glass_plaque(
        im,
        title="祝你2027年，平安喜乐，万事胜意",
        subtitle="新年快乐，陌生人 · 愿你我皆是这人间的幸运儿",
        kicker="PAWLIGHT · 2027 NEW YEAR FIREWORKS",
        plaque_w=1040,
        plaque_h=242,
    )
    return im.convert("RGB")


if __name__ == "__main__":
    make_cover().save(DIST / "封面.png")
    make_finale().save(DIST / "许愿结尾.png")
    print("Updated dist/封面.png and dist/许愿结尾.png")
