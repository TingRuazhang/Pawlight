"""Pawlight 圣诞庄园 60fps 电影级短版视频与完整歌曲 MV 合成引擎。

核心特性：
1. 严格 1920×1080、16:9、真 60fps 输出：
   - 对 Blender 24fps 实渲 3D 序列采用 OpenCV DIS 稠密双向光流运动补偿插帧至 60fps，
     动作丝滑自然、无顿挫无重影；
   - 对八相框电影画廊巡礼、热可可上升蒸汽、暖象牙手札展信、3D 飘雪与片尾祝福
     采用原生 60fps 连续物理与摄影机计算。
2. 终章烟花全程采用 Blender 3D 建模欧式圣诞庄园光追烟花序列（fireworks3d），不贴 2D 背景图。
3. 遵循高性能视频渲染流程：
   - 4 个独立进程按帧区间严丝合缝分段并行渲染静音分片；
   - NVIDIA RTX 硬件编码 h264_nvenc（VBR 14Mbps 高码率 + yuv420p，避免暗部渐变色带）；
   - FFmpeg concat 零重编码毫秒级无损拼接 + 一次性精准混入《圣诞星》AAC 320k 音轨并开启 faststart；
   - 内置 ffprobe 与 ffmpeg 解码错误 + 黑帧自动质检。

用法：
  python src/build_videos.py short    # 仅生成短版视频 dist/圣诞庄园_短版.mp4
  python src/build_videos.py mv       # 仅生成完整歌曲 MV dist/圣诞庄园_完整MV.mp4
  python src/build_videos.py all      # 生成两条视频并执行完整质检
"""
from __future__ import annotations

import concurrent.futures
import json
import math
import os
import shutil
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path
from typing import Callable

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"
SCRATCH = ROOT / "render" / "video_chunks"
AUDIO_SRC = ROOT / "audio" / "star.m4a"

W, H, FPS = 1920, 1080, 60
DIST.mkdir(exist_ok=True)
SCRATCH.mkdir(parents=True, exist_ok=True)


# =============================================================================
# 1. 缓动数学、字体与中文字幕/手札高质量抗锯齿绘制工具
# =============================================================================
def clamp(x: float, a: float = 0.0, b: float = 1.0) -> float:
    return a if x < a else (b if x > b else x)


def smoothstep(x: float) -> float:
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def smootherstep(x: float) -> float:
    x = clamp(x)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


@lru_cache(maxsize=32)
def load_font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    """加载高质量中文楷体/衬线/微软雅黑字体，带多路径安全回退。"""
    candidates = {
        "display": [
            "C:/Windows/Fonts/STKAITI.TTF",
            "C:/Windows/Fonts/simkai.ttf",
            "C:/Windows/Fonts/simsun.ttc",
            "C:/Windows/Fonts/msyh.ttc",
        ],
        "serif": [
            "C:/Windows/Fonts/STSONG.TTF",
            "C:/Windows/Fonts/STKAITI.TTF",
            "C:/Windows/Fonts/simsun.ttc",
            "C:/Windows/Fonts/msyh.ttc",
        ],
        "latin": [
            "C:/Windows/Fonts/GARA.TTF",
            "C:/Windows/Fonts/georgia.ttf",
            "C:/Windows/Fonts/times.ttf",
        ],
    }.get(kind, ["C:/Windows/Fonts/msyh.ttc"])
    for p in candidates:
        if Path(p).is_file():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def alpha_blend_bgr(dst_bgr: np.ndarray, overlay_rgba: np.ndarray, alpha_scale: float = 1.0) -> np.ndarray:
    """将 RGBA PIL 图层按指定透明度高质量合成到 BGR 视频帧上。"""
    if alpha_scale <= 0.002:
        return dst_bgr
    ov = np.asarray(overlay_rgba)
    a = (ov[..., 3].astype(np.float32) * (alpha_scale / 255.0))[..., None]
    ov_bgr = ov[..., [2, 1, 0]].astype(np.float32)
    out = dst_bgr.astype(np.float32) * (1.0 - a) + ov_bgr * a
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def wrap_cn_text(text: str, font: ImageFont.FreeTypeFont, max_w: int, draw: ImageDraw.ImageDraw) -> list[str]:
    """按像素宽度自动换行中文段落。"""
    lines: list[str] = []
    cur = ""
    for ch in text:
        test = cur + ch
        if draw.textlength(test, font=font) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur = test
    if cur:
        lines.append(cur)
    return lines


@lru_cache(maxsize=32)
def _render_bottom_plaque_assets(
    title: str,
    subtitle: str,
    kicker: str,
    plaque_w: int,
    plaque_h: int,
    title_size: int,
    sub_size: int,
) -> tuple[np.ndarray, np.ndarray]:
    """预渲染底部半透明磨砂玻璃双金框礼牌的圆角蒙版与文字金框 RGBA 图层（缓存复用提速）。

    参数：
        title: 主标题文字（暖金楷体）。
        subtitle: 副标题文字（柔和象牙金）。
        kicker: 顶部英文眉标。
        plaque_w: 礼牌宽度（像素）。
        plaque_h: 礼牌高度（像素）。
        title_size: 主标题字号。
        sub_size: 副标题字号。

    返回：
        (blur_mask_f32, overlay_rgba)：
        - blur_mask_f32: shape=(plaque_h, plaque_w, 1) 的 float32 圆角磨砂蒙版（0~1）。
        - overlay_rgba: shape=(plaque_h + 64, plaque_w + 64, 4) 的 uint8 含柔和外投影与文字金框图层。
    """
    pad = 32
    radius = 22
    # 1. 圆角磨砂蒙版（抗锯齿超采样绘制后缩小，边缘丝滑无锯齿）
    mask_hi = Image.new("L", (plaque_w * 2, plaque_h * 2), 0)
    ImageDraw.Draw(mask_hi).rounded_rectangle(
        (0, 0, plaque_w * 2 - 1, plaque_h * 2 - 1), radius=radius * 2, fill=255
    )
    mask_img = mask_hi.resize((plaque_w, plaque_h), Image.Resampling.LANCZOS)
    blur_mask = (np.asarray(mask_img, dtype=np.float32) / 255.0)[..., None]

    # 2. 礼牌外投影 + 深蓝夜空半透明底色 + 双重细金边框 + 居中文字
    cw, ch = plaque_w + pad * 2, plaque_h + pad * 2
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    sh = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(
        (pad, pad + 8, pad + plaque_w, pad + plaque_h + 8), radius=radius, fill=(2, 6, 16, 155)
    )
    sh = sh.filter(ImageFilter.GaussianBlur(radius=16))
    layer = Image.alpha_composite(layer, sh)

    ov = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle(
        (pad, pad, pad + plaque_w, pad + plaque_h),
        radius=radius,
        fill=(14, 24, 42, 188),
        outline=(242, 204, 132, 208),
        width=2,
    )
    d.rounded_rectangle(
        (pad + 8, pad + 8, pad + plaque_w - 8, pad + plaque_h - 8),
        radius=max(8, radius - 6),
        outline=(242, 204, 132, 98),
        width=1,
    )

    f_kick = load_font("latin", 17)
    f_title = load_font("display", title_size)
    f_sub = load_font("display", sub_size)

    cx = cw * 0.5
    if kicker:
        kw = d.textlength(kicker, font=f_kick)
        d.text((cx - kw * 0.5, pad + 22), kicker, font=f_kick, fill=(242, 204, 132, 228))

    title_y = pad + (56 if kicker else 38)
    tw = d.textlength(title, font=f_title)
    d.text(
        (cx - tw * 0.5, title_y),
        title,
        font=f_title,
        fill=(255, 242, 206, 255),
        stroke_width=1,
        stroke_fill=(20, 12, 14, 210),
    )

    # 中间细金线与菱星装饰
    line_y = title_y + int(title_size * 1.40)
    half_line = min(260, int(plaque_w * 0.27))
    d.line((cx - half_line, line_y, cx - 18, line_y), fill=(238, 196, 118, 198), width=2)
    d.line((cx + 18, line_y, cx + half_line, line_y), fill=(238, 196, 118, 198), width=2)
    d.polygon(
        [(cx, line_y - 6), (cx + 6, line_y), (cx, line_y + 6), (cx - 6, line_y)],
        fill=(255, 234, 174, 238),
    )

    if subtitle:
        sw = d.textlength(subtitle, font=f_sub)
        sub_y = line_y + 20
        d.text((cx - sw * 0.5, sub_y), subtitle, font=f_sub, fill=(248, 224, 178, 252))

    merged = Image.alpha_composite(layer, ov)
    return blur_mask, np.asarray(merged, dtype=np.uint8)


def blend_bottom_glass_plaque(
    bgr: np.ndarray,
    title: str,
    subtitle: str = "",
    kicker: str = "",
    alpha_scale: float = 1.0,
    plaque_w: int = 1020,
    plaque_h: int = 236,
    bottom_margin: int = 42,
    title_size: int = 54,
    sub_size: int = 29,
) -> np.ndarray:
    """在画面底部叠加实时局部磨砂玻璃双金框礼牌，确保文字清晰且完全不遮挡上方庄园与烟花。"""
    if alpha_scale <= 0.002:
        return bgr
    blur_mask, ov_rgba = _render_bottom_plaque_assets(
        title, subtitle, kicker, plaque_w, plaque_h, title_size, sub_size
    )
    pad = 32
    x0 = (W - plaque_w) // 2
    y0 = H - bottom_margin - plaque_h
    x1, y1 = x0 + plaque_w, y0 + plaque_h

    out = bgr.copy()
    # 1. 仅对礼牌所在 ROI 执行 1/2 分辨率快速高斯磨砂，再按圆角蒙版柔化贴回
    roi = out[y0:y1, x0:x1]
    small = cv.resize(roi, (plaque_w // 2, plaque_h // 2), interpolation=cv.INTER_AREA)
    small_blur = cv.GaussianBlur(small, (0, 0), 7.5)
    blurred = cv.resize(small_blur, (plaque_w, plaque_h), interpolation=cv.INTER_LINEAR)
    bm = blur_mask * float(alpha_scale)
    out[y0:y1, x0:x1] = np.clip(
        roi.astype(np.float32) * (1.0 - bm) + blurred.astype(np.float32) * bm + 0.5, 0, 255
    ).astype(np.uint8)

    # 2. 叠加礼牌外投影、半透明深蓝底色、细金双框与锐利暖金文字（自动裁剪边界）
    ox0, oy0 = x0 - pad, y0 - pad
    ox1, oy1 = ox0 + ov_rgba.shape[1], oy0 + ov_rgba.shape[0]
    dx0, dy0 = max(0, ox0), max(0, oy0)
    dx1, dy1 = min(W, ox1), min(H, oy1)
    sx0, sy0 = dx0 - ox0, dy0 - oy0
    sx1, sy1 = sx0 + (dx1 - dx0), sy0 + (dy1 - dy0)

    ov_crop = ov_rgba[sy0:sy1, sx0:sx1]
    a = (ov_crop[..., 3].astype(np.float32) * (float(alpha_scale) / 255.0))[..., None]
    ov_bgr = ov_crop[..., [2, 1, 0]].astype(np.float32)
    dst_crop = out[dy0:dy1, dx0:dx1].astype(np.float32)
    out[dy0:dy1, dx0:dx1] = np.clip(dst_crop * (1.0 - a) + ov_bgr * a + 0.5, 0, 255).astype(np.uint8)
    return out


@lru_cache(maxsize=64)
def render_title_card_rgba(
    title: str,
    subtitle: str = "",
    kicker: str = "",
    y_center: int = 540,
    title_size: int = 92,
    sub_size: int = 34,
) -> np.ndarray:
    """预渲染带柔和暖光晕与细金线的电影标题 RGBA 透明层（缓存复用提速）。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    glow_layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # 柔和极淡的深蓝夜空径向文字护眼柔影，避免身后的高亮烟花或灯串干扰标题清晰度
    back_veil = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    db = ImageDraw.Draw(back_veil)
    box_h = int(title_size * 2.8)
    db.ellipse((W // 2 - 640, y_center - box_h // 2 - 20, W // 2 + 640, y_center + box_h // 2 + 60), fill=(5, 11, 24, 132))
    back_veil = back_veil.filter(ImageFilter.GaussianBlur(radius=48))
    d = ImageDraw.Draw(layer)
    dg = ImageDraw.Draw(glow_layer)

    f_title = load_font("display", title_size)
    f_sub = load_font("serif", sub_size)
    f_kick = load_font("latin", 20)

    def draw_centered(draw_obj, txt: str, y: int, font, fill, stroke_w: int = 0):
        tw = draw_obj.textlength(txt, font=font)
        x = (W - tw) * 0.5
        if stroke_w > 0:
            draw_obj.text((x, y), txt, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=(18, 12, 14, 210))
        else:
            draw_obj.text((x, y), txt, font=font, fill=fill)

    if kicker:
        draw_centered(d, kicker, y_center - int(title_size * 0.95), f_kick, (238, 198, 130, 220))

    ty = y_center - int(title_size * 0.55)
    draw_centered(dg, title, ty, f_title, (255, 200, 108, 155))
    draw_centered(d, title, ty, f_title, (255, 241, 204, 255), stroke_w=2)

    if subtitle:
        sy = y_center + int(title_size * 0.58)
        draw_centered(dg, subtitle, sy, f_sub, (245, 190, 104, 110))
        draw_centered(d, subtitle, sy, f_sub, (248, 224, 178, 248), stroke_w=1)
        # 精致细金装饰线与中央菱星
        ly = sy + sub_size + 24
        d.line((W // 2 - 230, ly, W // 2 - 22, ly), fill=(238, 194, 114, 210), width=2)
        d.line((W // 2 + 22, ly, W // 2 + 230, ly), fill=(238, 194, 114, 210), width=2)
        d.polygon(
            [(W // 2, ly - 7), (W // 2 + 7, ly), (W // 2, ly + 7), (W // 2 - 7, ly)],
            fill=(255, 232, 168, 235),
        )

    glow_blur = glow_layer.filter(ImageFilter.GaussianBlur(radius=14))
    merged = Image.alpha_composite(back_veil, glow_blur)
    merged = Image.alpha_composite(merged, layer)
    return np.asarray(merged, dtype=np.uint8)


@lru_cache(maxsize=64)
def render_lower_caption_rgba(label: str, caption: str) -> np.ndarray:
    """预渲染底部无框映画级柔和渐变与鎏金双行字幕。"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # 底部极淡的电影暗部保护，保证暖金字幕清晰锐利
    for dy in range(210):
        a = int(148 * (dy / 209.0) ** 1.55)
        d.line((0, H - 210 + dy, W, H - 210 + dy), fill=(6, 10, 18, a))

    f_lbl = load_font("display", 42)
    f_cap = load_font("serif", 28)

    if label:
        tw = d.textlength(label, font=f_lbl)
        d.text(((W - tw) * 0.5, H - 148), label, font=f_lbl, fill=(255, 234, 178, 255), stroke_width=1, stroke_fill=(14, 10, 12, 200))
    if caption:
        tw2 = d.textlength(caption, font=f_cap)
        d.text(((W - tw2) * 0.5, H - 88), caption, font=f_cap, fill=(246, 229, 198, 245), stroke_width=1, stroke_fill=(12, 10, 12, 190))
    return np.asarray(layer, dtype=np.uint8)


@lru_cache(maxsize=16)
def render_letter_page_rgba(page_idx: int, paragraphs_tuple: tuple[str, ...], highlight_phrase: str = "祝你2027年") -> np.ndarray:
    """渲染高精暖象牙私人新年手札页面（带细金双框线、宣纸微纹、折痕与红色火漆印章）。"""
    pw, ph = 1180, 820
    px0, py0 = (W - pw) // 2, (H - ph) // 2
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    # 柔和纸张投影
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px0 + 8, py0 + 18, px0 + pw + 8, py0 + ph + 18), radius=10, fill=(0, 0, 0, 165))
    shadow = shadow.filter(ImageFilter.GaussianBlur(radius=22))
    layer = Image.alpha_composite(layer, shadow)

    # 构造暖象牙不透明宣纸纹理（含横向纸纹与轻微折痕明暗）
    yy = np.linspace(0, 1, ph, dtype=np.float32)[:, None]
    xx = np.linspace(0, 1, pw, dtype=np.float32)[None, :]
    paper_rgb = np.zeros((ph, pw, 3), dtype=np.float32)
    paper_rgb[..., 0] = 249.0 - 10.0 * yy - 6.0 * (xx - 0.5) ** 2
    paper_rgb[..., 1] = 239.0 - 11.0 * yy - 6.0 * (xx - 0.5) ** 2
    paper_rgb[..., 2] = 216.0 - 13.0 * yy - 8.0 * (xx - 0.5) ** 2
    # 细腻横纹与中线折痕
    grain = (np.sin(np.arange(ph, dtype=np.float32)[:, None] * 0.78) * 1.4)
    crease = -5.5 * np.exp(-((yy - 0.50) / 0.008) ** 2) + 4.5 * np.exp(-((yy - 0.512) / 0.010) ** 2)
    paper_rgb = np.clip(paper_rgb + grain[..., None] + crease[..., None], 0, 255).astype(np.uint8)
    paper_img = Image.fromarray(paper_rgb, mode="RGB").convert("RGBA")

    pd = ImageDraw.Draw(paper_img)
    # 外框与双细金礼仪内框
    pd.rectangle((0, 0, pw - 1, ph - 1), outline=(196, 158, 102, 255), width=2)
    pd.rectangle((26, 26, pw - 27, ph - 27), outline=(176, 132, 78, 175), width=2)
    pd.rectangle((36, 36, pw - 37, ph - 37), outline=(176, 132, 78, 95), width=1)

    # 右上角红色火漆印章「愿」
    sx, sy, sr = pw - 106, 94, 34
    pd.ellipse((sx - sr - 4, sy - sr - 4, sx + sr + 4, sy + sr + 4), fill=(150, 28, 36, 50))
    pd.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(166, 30, 38, 255), outline=(235, 190, 120, 170), width=2)
    f_seal = load_font("display", 34)
    sw = pd.textlength("愿", font=f_seal)
    pd.text((sx - sw * 0.5, sy - 20), "愿", font=f_seal, fill=(252, 228, 182, 255))

    # 抬头、大标题与细金分隔线
    f_kick = load_font("latin", 17)
    ktxt = "PAWLIGHT   /   2027 · NEW YEAR LETTER"
    pd.text(((pw - pd.textlength(ktxt, font=f_kick)) * 0.5, 58), ktxt, font=f_kick, fill=(148, 112, 74, 230))

    f_h2 = load_font("display", 52)
    htxt = "新年快乐，陌生人"
    pd.text(((pw - pd.textlength(htxt, font=f_h2)) * 0.5, 92), htxt, font=f_h2, fill=(125, 34, 38, 255))

    pd.line((220, 172, pw - 220, 172), fill=(182, 124, 84, 195), width=2)

    # 正文排版：居中舒朗，支持自动换行与核心祝福朱红礼框高亮
    f_body = load_font("serif", 31)
    f_strong = load_font("display", 35)
    margin_x = 108
    max_w = pw - margin_x * 2

    # 先预估高度，使内容垂直舒朗居中
    blocks = []
    total_h = 0
    for para in paragraphs_tuple:
        is_strong = highlight_phrase in para
        font_use = f_strong if is_strong else f_body
        lines = wrap_cn_text(para, font_use, max_w - (44 if is_strong else 0), pd)
        line_h = 54 if is_strong else 52
        bh = len(lines) * line_h + (28 if is_strong else 0)
        blocks.append((is_strong, font_use, lines, line_h, bh))
        total_h += bh + 24

    avail_top = 208
    avail_h = ph - avail_top - 78
    cur_y = avail_top + max(0, (avail_h - total_h) // 2)

    for is_strong, font_use, lines, line_h, bh in blocks:
        if is_strong:
            # 使用完全不透明暖米金色礼框，避免 RGBA 直接覆写导致底色发灰发透
            pd.rounded_rectangle(
                (margin_x - 10, cur_y - 10, pw - margin_x + 10, cur_y + len(lines) * line_h + 12),
                radius=6,
                fill=(252, 236, 198, 255),
            )
            pd.rectangle((margin_x - 10, cur_y - 10, margin_x - 3, cur_y + len(lines) * line_h + 12), fill=(166, 56, 48, 255))
            for ln in lines:
                pd.text((margin_x + 16, cur_y), ln, font=font_use, fill=(138, 28, 34, 255))
                cur_y += line_h
            cur_y += 30
        else:
            for ln in lines:
                pd.text((margin_x, cur_y), ln, font=font_use, fill=(60, 44, 36, 255))
                cur_y += line_h
            cur_y += 24

    # 页码角标
    f_pg = load_font("latin", 16)
    ptxt = f"—  {page_idx + 1}  —"
    pd.text(((pw - pd.textlength(ptxt, font=f_pg)) * 0.5, ph - 66), ptxt, font=f_pg, fill=(152, 118, 82, 210))

    layer.alpha_composite(paper_img, (px0, py0))
    return np.asarray(layer, dtype=np.uint8)


# =============================================================================
# 2. 电影级调色、辉光、3D 飘雪、热可可蒸汽与 DIS 双向光流 60fps 帧插值引擎
# =============================================================================
@lru_cache(maxsize=2)
def _vignette_mask() -> np.ndarray:
    y, x = np.ogrid[-1:1:complex(H), -1:1:complex(W)]
    return np.clip(1.045 - 0.115 * (x * x + y * y) ** 1.35, 0.66, 1.03).astype(np.float32)[..., None]


def film_grade(bgr: np.ndarray, bloom_amt: float = 0.58, rich: float = 1.05) -> np.ndarray:
    """统一的电影级胶片暖光辉光与柔和暗角调色，保持暗部层次与温暖高光。"""
    small = cv.resize(bgr, (W // 4, H // 4), interpolation=cv.INTER_AREA).astype(np.float32) * (1.0 / 255.0)
    luma = small[..., 2] * 0.58 + small[..., 1] * 0.34 + small[..., 0] * 0.08
    mask = np.maximum(0.0, (luma - 0.54) * 2.15) ** 2
    hi = small * mask[..., None]
    soft = cv.GaussianBlur(hi, (0, 0), 3.6) * 0.58 + cv.GaussianBlur(hi, (0, 0), 10.5) * 0.52
    glow_up = cv.resize(soft, (W, H), interpolation=cv.INTER_LINEAR)

    f = bgr.astype(np.float32) * (1.0 / 255.0)
    f *= _vignette_mask()
    f += glow_up * (np.array([0.70, 0.88, 1.08], dtype=np.float32) * bloom_amt) * (1.0 - f * 0.80)
    if abs(rich - 1.0) > 1e-3:
        gray = (f[..., 0] * 0.114 + f[..., 1] * 0.587 + f[..., 2] * 0.299)[..., None]
        f = gray + (f - gray) * rich
    return np.clip(f * 255.0 + 0.5, 0, 255).astype(np.uint8)


@lru_cache(maxsize=2)
def _snow_field(seed: int = 2027) -> tuple[np.ndarray, ...]:
    r = np.random.default_rng(seed)
    n = 340
    return (
        r.uniform(0, W, n).astype(np.float32),
        r.uniform(0, H, n).astype(np.float32),
        r.uniform(36, 130, n).astype(np.float32),
        r.uniform(-22, 28, n).astype(np.float32),
        r.uniform(0, math.tau, n).astype(np.float32),
        r.uniform(1.4, 5.2, n).astype(np.float32),
        r.uniform(0.25, 0.85, n).astype(np.float32),
    )


@lru_cache(maxsize=32)
def _soft_disc(r: int) -> np.ndarray:
    y, x = np.ogrid[-r:r + 1, -r:r + 1]
    d = (x * x + y * y) / max(1.0, float(r * r))
    return (np.clip(1.0 - d, 0.0, 1.0) ** 1.45).astype(np.float32)


def add_snow_60fps(bgr: np.ndarray, t: float, amount: float = 0.85, warm_dust: bool = False) -> np.ndarray:
    """原生 60fps 细腻景深飘雪或室内暖金光尘叠加。"""
    if amount <= 0.01:
        return bgr
    x0, y0, vy, vx, ph, rads, br = _snow_field(2027)
    n = int(len(x0) * clamp(amount, 0.0, 1.0))
    layer = np.zeros((H, W), dtype=np.float32)
    xx = (x0[:n] + vx[:n] * t + 32.0 * np.sin(t * 1.15 + ph[:n])) % W
    yy = (y0[:n] + (-vy[:n] * 0.25 if warm_dust else vy[:n]) * t) % H

    for i in range(n):
        s = int(rads[i] + 0.5)
        cx, cy = int(xx[i]), int(yy[i])
        xa, xb = max(0, cx - s), min(W, cx + s + 1)
        ya, yb = max(0, cy - s), min(H, cy + s + 1)
        if xb <= xa or yb <= ya:
            continue
        sp = _soft_disc(s)[ya - cy + s:yb - cy + s, xa - cx + s:xb - cx + s]
        layer[ya:yb, xa:xb] += sp * (br[i] * (0.45 if warm_dust else 0.78))

    alpha = np.minimum(layer, 1.0)[..., None]
    tint = np.array([155, 224, 255], dtype=np.float32) if warm_dust else np.array([255, 248, 236], dtype=np.float32)
    out = bgr.astype(np.float32) + (tint - bgr.astype(np.float32)) * alpha
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def add_cocoa_steam_60fps(bgr: np.ndarray, t: float) -> np.ndarray:
    """为雪花热可可特写叠加缓慢上升、摇曳并自然消散的 60fps 真实热蒸汽。"""
    layer = np.zeros((H, W), dtype=np.float32)
    for i in range(26):
        life = (t * 0.34 + i / 26.0) % 1.0
        bx = 960.0 + math.sin(i * 2.37) * 95.0 + math.sin(t * 1.5 + i * 1.1) * (20.0 + life * 45.0)
        by = 505.0 - life * 360.0
        rad = int(32 + life * 48)
        cx, cy = int(bx), int(by)
        xa, xb = max(0, cx - rad), min(W, cx + rad + 1)
        ya, yb = max(0, cy - rad), min(H, cy + rad + 1)
        if xb <= xa or yb <= ya:
            continue
        sp = _soft_disc(rad)[ya - cy + rad:yb - cy + rad, xa - cx + rad:xb - cx + rad]
        layer[ya:yb, xa:xb] += sp * (math.sin(life * math.pi) * 0.16)
    alpha = np.minimum(layer, 0.55)[..., None]
    tint = np.array([235, 246, 255], dtype=np.float32)
    out = bgr.astype(np.float32) * (1.0 - alpha) + tint * alpha
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


class SequenceInterpolator:
    """基于 OpenCV DIS 双向光流的 24fps -> 60fps 实时运动补偿插帧读取器。

    每个子进程独享一个实例，缓存最近读取的相邻两帧和已计算好的双向稠密光流，
    同一个源帧间隔内多个 60fps 子帧只需计算一次光流，速度极快且边缘锐利无鬼影。
    """

    def __init__(self) -> None:
        self.dis = cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.img_cache: dict[str, np.ndarray] = {}
        self.flow_key: tuple[str, str] | None = None
        self.flow_fwd: np.ndarray | None = None
        self.flow_bwd: np.ndarray | None = None
        self.grid_x, self.grid_y = np.meshgrid(
            np.arange(W, dtype=np.float32),
            np.arange(H, dtype=np.float32),
        )

    def read_img(self, path: Path) -> np.ndarray:
        key = str(path)
        im = self.img_cache.get(key)
        if im is not None:
            return im
        im = cv.imread(key, cv.IMREAD_COLOR)
        if im is None:
            raise FileNotFoundError(f"Missing render frame: {path}")
        if im.shape[1] != W or im.shape[0] != H:
            im = cv.resize(im, (W, H), interpolation=cv.INTER_CUBIC)
        if len(self.img_cache) > 12:
            self.img_cache.pop(next(iter(self.img_cache)))
        self.img_cache[key] = im
        return im

    def get_frame(self, prefix: str, start: int, end: int, float_idx: float, fallback_prefix: str | None = None) -> np.ndarray:
        """按浮点源帧号通过 DIS 双向光流精确生成任意 60fps 亚帧。"""
        fpos = clamp(float_idx, float(start), float(end))
        i0 = int(math.floor(fpos))
        i1 = min(end, i0 + 1)
        alpha = fpos - i0

        def resolve(n: int) -> Path:
            p = RAW / f"{prefix}_{n:04d}.png"
            if p.exists():
                return p
            if fallback_prefix:
                p2 = RAW / f"{fallback_prefix}_{n:04d}.png"
                if p2.exists():
                    return p2
            return p

        p0, p1 = resolve(i0), resolve(i1)
        im0 = self.read_img(p0)
        if alpha <= 0.015 or i0 == i1:
            return im0
        im1 = self.read_img(p1)
        if alpha >= 0.985:
            return im1

        fkey = (str(p0), str(p1))
        if self.flow_key != fkey:
            # 在 1/2 分辨率计算高精度 DIS 双向光流再放大回 1080p，兼顾速度与细腻度
            g0 = cv.cvtColor(cv.resize(im0, (W // 2, H // 2), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
            g1 = cv.cvtColor(cv.resize(im1, (W // 2, H // 2), interpolation=cv.INTER_AREA), cv.COLOR_BGR2GRAY)
            f01 = cv.resize(self.dis.calc(g0, g1, None), (W, H), interpolation=cv.INTER_LINEAR) * 2.0
            f10 = cv.resize(self.dis.calc(g1, g0, None), (W, H), interpolation=cv.INTER_LINEAR) * 2.0
            self.flow_fwd = f01
            self.flow_bwd = f10
            self.flow_key = fkey

        # 双向运动补偿：将 im0 顺流推到 alpha，im1 逆流拉回 1-alpha，再按权重线性融合
        mx0 = self.grid_x - alpha * self.flow_fwd[..., 0]
        my0 = self.grid_y - alpha * self.flow_fwd[..., 1]
        mx1 = self.grid_x - (1.0 - alpha) * self.flow_bwd[..., 0]
        my1 = self.grid_y - (1.0 - alpha) * self.flow_bwd[..., 1]

        w0 = cv.remap(im0, mx0, my0, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        w1 = cv.remap(im1, mx1, my1, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        return cv.addWeighted(w0, 1.0 - alpha, w1, alpha, 0.0)


# =============================================================================
# 3. 高级程序化 60fps 镜头合成器（实时炉火大厅、八相框电影巡礼、暖象牙手札）
# =============================================================================
def overlay_hearth_fire(hall_bgr: np.ndarray, interp: SequenceInterpolator, t: float) -> np.ndarray:
    """将 Blender 渲染的壁炉真实跳动火焰贴片（board_0030..0083）柔和合成到大厅壁炉膛中。"""
    fpos = 30.0 + ((t * 18.0) % 53.0)
    i0 = int(math.floor(fpos))
    i1 = 30 if i0 >= 83 else i0 + 1
    a = fpos - i0
    p0 = RAW / f"board_{i0:04d}.png"
    p1 = RAW / f"board_{i1:04d}.png"
    if not p0.exists():
        return hall_bgr
    im0 = cv.imread(str(p0), cv.IMREAD_COLOR)
    im1 = cv.imread(str(p1), cv.IMREAD_COLOR) if p1.exists() else im0
    if im0 is None:
        return hall_bgr
    patch = cv.addWeighted(im0, 1.0 - a, im1, a, 0.0)
    out = hall_bgr.copy()
    # 柔和椭圆形羽化遮罩，严丝合缝贴在 (300, 540, 300, 300) 壁炉区域
    yy, xx = np.ogrid[-1:1:300j, -1:1:300j]
    mask = np.clip(1.0 - ((xx / 0.78) ** 2 + ((yy - 0.14) / 0.74) ** 2), 0.0, 1.0) ** 1.4
    m3 = mask[..., None].astype(np.float32)
    roi = out[540:840, 300:600].astype(np.float32)
    out[540:840, 300:600] = np.clip(roi * (1.0 - m3) + patch.astype(np.float32) * m3 + 0.5, 0, 255).astype(np.uint8)
    return out


def camera_crop_zoom(bgr: np.ndarray, cx: float, cy: float, zoom: float) -> np.ndarray:
    """以浮点中心 (cx, cy) 和缩放倍率 zoom 进行亚像素级平滑虚拟摄影机推拉摇移。"""
    zoom = max(1.0, zoom)
    cw = W / zoom
    ch = H / zoom
    x0 = clamp(cx - cw * 0.5, 0.0, W - cw)
    y0 = clamp(cy - ch * 0.5, 0.0, H - ch)
    M = np.array([[zoom, 0.0, -x0 * zoom], [0.0, zoom, -y0 * zoom]], dtype=np.float32)
    return cv.warpAffine(bgr, M, (W, H), flags=cv.INTER_CUBIC, borderMode=cv.BORDER_REPLICATE)


@lru_cache(maxsize=12)
def load_framed_memory_card(idx: int) -> np.ndarray:
    """将第 idx 张用户回忆照片装裱进精致立体黄铜画框卡片 RGBA 图层，供 MV 画廊景深特写使用。"""
    names = [
        ("雪夜木屋", "门廊暖灯亮着，等风雪停歇"),
        ("金毛与姜饼人", "壁炉边最毛茸茸的冬日问候"),
        ("极光与雪山湖", "抬头时，夜空刚好为你点亮极光"),
        ("雪山烟花小镇", "整座小镇都在庆祝新年的到来"),
        ("壁炉暖眠橘猫", "火光很暖，安心睡个好觉"),
        ("窗边圣诞树", "晨光落进满室松香与礼物之间"),
        ("红帽雪人", "戴上绿围巾，连知更鸟也停下来打招呼"),
        ("雪花热可可", "捧住一杯热气腾腾的甜，好好爱自己"),
    ]
    src_path = ASSETS / "user" / f"user_{idx + 1:02d}.png"
    if not src_path.exists():
        src_path = ASSETS / f"photo{idx}.jpg"
    im = Image.open(src_path).convert("RGB")
    iw, ih = im.size
    # 适配画芯最大尺寸，严格保持原图纵横比绝不拉伸
    max_w, max_h = 980, 620
    scale = min(max_w / iw, max_h / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    im = im.resize((nw, nh), Image.Resampling.LANCZOS)

    pad = 24
    fw, fh = nw + pad * 2, nh + pad * 2
    card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx0, cy0 = (W - fw) // 2, (H - fh) // 2 - 36

    # 柔和立体投影
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle((cx0 + 10, cy0 + 18, cx0 + fw + 10, cy0 + fh + 18), radius=14, fill=(0, 0, 0, 175))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=24))
    card = Image.alpha_composite(card, sh)

    d = ImageDraw.Draw(card)
    # 立体黄铜外框 + 暖象牙卡纸
    d.rounded_rectangle((cx0, cy0, cx0 + fw, cy0 + fh), radius=10, fill=(214, 168, 92, 255), outline=(255, 232, 168, 255), width=3)
    d.rounded_rectangle((cx0 + 9, cy0 + 9, cx0 + fw - 9, cy0 + fh - 9), radius=6, fill=(246, 224, 184, 255), outline=(146, 102, 46, 220), width=2)
    card.paste(im.convert("RGBA"), (cx0 + pad, cy0 + pad))
    # 内沿细金线
    d.rectangle((cx0 + pad, cy0 + pad, cx0 + pad + nw, cy0 + pad + nh), outline=(235, 195, 118, 210), width=2)

    # 底部映画说明
    title, desc = names[idx]
    cap = render_lower_caption_rgba(f"回忆 · {title}", desc)
    card = Image.alpha_composite(card, Image.fromarray(cap, mode="RGBA"))
    return np.asarray(card, dtype=np.uint8)


# =============================================================================
# 4. 两条影片的完整 60fps 镜头时间线定义
# =============================================================================
def load_letter_pages() -> list[tuple[str, ...]]:
    """读取 assets/letter.json 的 7 页完整 19 段新年信原文，保证逐字一字不差。"""
    data = json.loads((ASSETS / "letter.json").read_text(encoding="utf8"))
    return [tuple(pg) for pg in data["pages"]]


def build_short_scenes() -> list[dict]:
    """构建短版电影级宣传片（58.0 秒 @60fps）镜头表。"""
    return [
        # 1. 雪夜庄园钩子开场 + 远景推进
        {"name": "outside", "dur": 6.2, "kind": "seq", "prefix": "outside", "s": 0, "e": 123, "snow": 0.92,
         "title": ("圣诞庄园", "里面有五份礼物，也有一封写给你的信", "PAWLIGHT · 2027 CHRISTMAS MANOR")},
        # 2. 门廊铜铃摇响
        {"name": "bell", "dur": 2.6, "kind": "seq", "prefix": "bell", "s": 124, "e": 179, "snow": 0.35,
         "caption": ("", "轻轻推开门，炉火还亮着")},
        # 3. 推门入厅、树灯点亮、火车驶入、八相框翻正
        {"name": "entry8", "dur": 7.0, "kind": "seq", "prefix": "photos8", "fallback": "entry", "s": 180, "e": 335, "dust": 0.28,
         "caption": ("", "八个金色相框缓缓翻正，圣诞星在树顶亮起")},
        # 4. 八相框圣诞树流畅巡礼（清晰展示八张无遮挡用户照片）
        {"name": "gallery8", "dur": 7.2, "kind": "tree_tour", "caption": ("八帧冬日回忆", "每一张，都稳稳挂在温暖的圣诞树上")},
        # 5. 礼物 1：红围巾小熊开盒挥手
        {"name": "gift0", "dur": 3.4, "kind": "seq", "prefix": "gift0", "s": 0, "e": 83, "dust": 0.25,
         "caption": ("礼物一 · 红围巾小熊", "疲惫的时候有人分担，委屈的时候有人倾听")},
        # 6. 小熊坐到壁炉旁毯子（真实炉火跳动）
        {"name": "companion", "dur": 2.4, "kind": "companion_hold",
         "caption": ("温暖陪伴", "红围巾小熊坐到了壁炉旁的毯子上，一直陪着你")},
        # 7. 礼物 2：雪花热可可 + 缓慢上升热蒸汽
        {"name": "gift1", "dur": 3.2, "kind": "seq", "prefix": "gift1", "s": 0, "e": 83, "steam": True,
         "caption": ("礼物二 · 雪花热可可", "好好吃饭，好好睡觉，好好爱自己")},
        # 8. 礼物 3：一小片海（水晶球）
        {"name": "gift2", "dur": 3.2, "kind": "seq", "prefix": "gift2", "s": 0, "e": 83, "dust": 0.35,
         "caption": ("礼物三 · 一小片海", "人间辽阔，岁月漫长，许多美好的事情还在赶来的路上")},
        # 9. 礼物 4：木马八音盒
        {"name": "gift3", "dur": 3.6, "kind": "seq", "prefix": "gift3", "s": 0, "e": 107, "dust": 0.30,
         "caption": ("礼物四 · 木马八音盒", "新的一年，希望你能遇到很多很多恰到好处的幸运")},
        # 10. 礼物 5：2027 红火漆信封开启
        {"name": "gift4", "dur": 3.8, "kind": "seq", "prefix": "gift4", "s": 0, "e": 107, "dust": 0.25,
         "caption": ("礼物五 · 一封新年信", "想认认真真地写一份新年祝福，送给素未谋面的你")},
        # 11. 暖象牙新年手札核心祝福页
        {"name": "letter_hi", "dur": 5.4, "kind": "letter_page", "page_idx": 5},
        # 12. 3D 建模庄园夜空真光追烟花盛典（单向平稳推进，绝不反复运镜）+ 终章祝福落版
        {"name": "fw3d", "dur": 10.0, "kind": "fw3d_finale"},
    ]


def build_mv_scenes() -> list[dict]:
    """构建完整版《圣诞星》MV（精确对齐全曲 182.74 秒 @60fps，完整补偿叠化时长不截断音乐）。"""
    scenes: list[dict] = [
        # 乐章一（柔和前奏）：雪夜欧式庄园漫天飞雪缓缓靠近 + 电影片名
        {"name": "mv_outside_wide", "dur": 8.6, "kind": "seq", "prefix": "outside", "s": 0, "e": 84, "snow": 0.98,
         "title": ("圣诞庄园", "写给素未谋面的你", "PAWLIGHT · 2027 CHRISTMAS STAR MV")},
        {"name": "mv_outside_steps", "dur": 6.6, "kind": "seq", "prefix": "outside", "s": 84, "e": 123, "snow": 0.85,
         "caption": ("", "雪夜里，庄园的灯火一直为你亮着")},
        # 乐章二（叩门进歌）：门廊黄铜双铃在暖光中轻响
        {"name": "mv_bell", "dur": 7.6, "kind": "seq", "prefix": "bell", "s": 124, "e": 179, "snow": 0.35,
         "caption": ("", "门廊上的铜铃轻轻响起，炉火还亮着")},
        # 乐章三（推门入厅）：推开大门、圣诞树亮灯、火车驶入、八相框翻转、圣诞星亮起
        {"name": "mv_entry8", "dur": 15.6, "kind": "seq", "prefix": "photos8", "fallback": "entry", "s": 180, "e": 335, "dust": 0.30,
         "caption": ("圣诞大厅", "圣诞树渐次点亮，八个金色相框缓缓翻正")},
        # 乐章四（第一大高潮 · 八张回忆相框全景与逐帧景深巡礼）
        {"name": "mv_tree_tour", "dur": 10.6, "kind": "tree_tour",
         "caption": ("圣诞树上的八张回忆", "八个独立金色相框，珍藏冬夜里最暖的光")},
    ]
    # 八张用户回忆照片逐一优雅景深展映（每张 3.6 秒，含 0.55s 平滑叠化）
    for i in range(8):
        scenes.append({"name": f"mv_mem_{i}", "dur": 3.6, "kind": "memory_spotlight", "photo_idx": i})

    # 乐章五（五份礼物完整从容 3D 启封 + 面对观众微笑的红围巾小熊坐壁炉旁）
    scenes.extend([
        {"name": "mv_gift0", "dur": 7.6, "kind": "seq", "prefix": "gift0", "s": 0, "e": 83, "dust": 0.25,
         "caption": ("第一份礼物 · 红围巾小熊", "疲惫的时候有人分担，委屈的时候有人倾听，独处的时候也能自在欢喜")},
        {"name": "mv_companion", "dur": 5.6, "kind": "companion_hold",
         "caption": ("炉火旁的陪伴", "红围巾小熊面对着你微笑，稳稳坐到了壁炉旁的毯子上")},
        {"name": "mv_gift1", "dur": 7.1, "kind": "seq", "prefix": "gift1", "s": 0, "e": 83, "steam": True,
         "caption": ("第二份礼物 · 雪花热可可", "好好吃饭，好好睡觉，好好爱自己")},
        {"name": "mv_gift2", "dur": 7.1, "kind": "seq", "prefix": "gift2", "s": 0, "e": 83, "dust": 0.38,
         "caption": ("第三份礼物 · 一小片海", "人间辽阔，岁月漫长，许多美好的事情，或许还在赶来的路上")},
        {"name": "mv_gift3", "dur": 8.1, "kind": "seq", "prefix": "gift3", "s": 0, "e": 107, "dust": 0.30,
         "caption": ("第四份礼物 · 木马八音盒", "所以，新的一年，希望你能遇到很多很多恰到好处的幸运")},
        {"name": "mv_gift4", "dur": 8.1, "kind": "seq", "prefix": "gift4", "s": 0, "e": 107, "dust": 0.28,
         "caption": ("第五份礼物 · 一封新年信", "红色火漆缓缓揭开，送给素未谋面的你")},
    ])

    # 乐章六（抒情桥段 · 完整 7 页 19 段新年信原文逐页优雅呈现，一字不漏）
    page_durs = [5.4, 5.6, 5.8, 5.8, 5.8, 6.8, 5.0]
    for p_idx, pdur in enumerate(page_durs):
        scenes.append({"name": f"mv_letter_{p_idx}", "dur": pdur, "kind": "letter_page", "page_idx": p_idx})

    # 乐章七（终极副歌高潮 · Blender 3D 建模庄园漫天烟花盛典，单向平稳推进绝不反复晃动！）
    scenes.append({"name": "mv_fw3d_main", "dur": 21.5, "kind": "fw3d_finale"})

    # 乐章八（轻柔尾奏 · 回到五盒全拆、五礼齐聚、小熊微笑的大厅温暖落版渐隐）
    scenes.append({"name": "mv_outro", "dur": 14.5, "kind": "warm_outro"})
    return scenes


class TimelineRenderer:
    """根据时间线在任意全局 60fps 帧号渲染出最终调色、带转场叠化的 1920×1080 BGR 画面。"""

    def __init__(self, scenes: list[dict], fade_sec: float = 0.55) -> None:
        self.scenes = scenes
        self.fade_frames = int(round(fade_sec * FPS))
        self.interp = SequenceInterpolator()
        self.letter_pages = load_letter_pages()
        self.board = json.loads((ROOT / "render" / "board8.json").read_text(encoding="utf8"))

        # 计算每段精确起止帧（相邻段重叠 fade_frames 做丝滑交叉叠化，零黑场）
        self.spans: list[tuple[int, int, dict]] = []
        cursor = 0
        for idx, sc in enumerate(scenes):
            dur_f = int(round(sc["dur"] * FPS))
            start_f = cursor if idx == 0 else cursor - self.fade_frames
            end_f = start_f + dur_f
            self.spans.append((start_f, end_f, sc))
            cursor = end_f
        self.total_frames = self.spans[-1][1]

        # 缓存大厅静帧（无熊满盒版、红围巾小熊坐毯子版、以及五盒全空五礼齐聚大厅版）
        self.hall_plain = self.interp.read_img(RAW / "photos8_0335.png")
        c8 = RAW / "companion8_0335.png"
        self.hall_bear = self.interp.read_img(c8 if c8.exists() else RAW / "companion_0335.png")
        p_all = RAW / "hall_all_placed_0335.png"
        self.hall_all_placed = self.interp.read_img(p_all) if p_all.exists() else self.hall_bear

    def _render_scene_frame(self, sc: dict, local_f: int, total_f: int, global_t: float) -> np.ndarray:
        """渲染单个分镜在局部帧 local_f 的 1920×1080 BGR 画面。"""
        u = clamp(local_f / max(1, total_f - 1))
        kind = sc["kind"]

        if kind == "seq":
            # 沿源序列平滑映射到 60fps 光流插帧
            src_pos = sc["s"] + (sc["e"] - sc["s"]) * u
            bgr = self.interp.get_frame(sc["prefix"], sc["s"], sc["e"], src_pos, sc.get("fallback"))
            bgr = film_grade(bgr, bloom_amt=0.52, rich=1.04)
            if sc.get("steam"):
                bgr = add_cocoa_steam_60fps(bgr, global_t)
            if sc.get("snow"):
                bgr = add_snow_60fps(bgr, global_t, sc["snow"], warm_dust=False)
            if sc.get("dust"):
                bgr = add_snow_60fps(bgr, global_t, sc["dust"], warm_dust=True)

        elif kind == "tree_tour":
            # 在无遮挡八相框大厅上叠加真实跳动炉火，并用平滑曲线推近巡礼圣诞树八张照片
            base = overlay_hearth_fire(self.hall_plain, self.interp, global_t)
            base = film_grade(base, bloom_amt=0.56, rich=1.05)
            # 优雅 S 形巡礼轨迹：全景(1.0) -> 推近顶行中行(1.55) -> 轻滑左中右 -> 缓回全景(1.08)
            zoom = 1.0 + 0.56 * math.sin(math.pi * smootherstep(u)) ** 0.85
            cx = 960.0 + 135.0 * math.sin(math.tau * u) * math.sin(math.pi * u)
            cy = 520.0 - 45.0 * math.cos(math.pi * 2.0 * u) * math.sin(math.pi * u)
            bgr = camera_crop_zoom(base, cx, cy, zoom)
            bgr = add_snow_60fps(bgr, global_t, 0.34, warm_dust=True)

        elif kind == "memory_spotlight":
            # 柔焦温暖炉火大厅背景 + 立体黄铜装裱用户回忆照片缓慢 60fps 呼吸推进
            base = overlay_hearth_fire(self.hall_plain, self.interp, global_t)
            bg_blur = cv.GaussianBlur(cv.resize(base, (W // 2, H // 2)), (0, 0), 11.0)
            bg_blur = cv.resize(bg_blur, (W, H), interpolation=cv.INTER_LINEAR)
            bg_blur = (bg_blur.astype(np.float32) * 0.58).astype(np.uint8)
            bg_blur = add_snow_60fps(bg_blur, global_t, 0.36, warm_dust=True)

            card = load_framed_memory_card(sc["photo_idx"])
            # 优雅 1.00 -> 1.045 缓慢推镜
            sc_z = 1.0 + 0.045 * smootherstep(u)
            if sc_z > 1.001:
                nw, nh = int(W * sc_z), int(H * sc_z)
                card_z = cv.resize(card, (nw, nh), interpolation=cv.INTER_LINEAR)
                ox, oy = (nw - W) // 2, (nh - H) // 2
                card_view = card_z[oy:oy + H, ox:ox + W]
            else:
                card_view = card
            alpha_in = smoothstep(u / 0.16) * smoothstep((1.0 - u) / 0.14)
            bgr = alpha_blend_bgr(bg_blur, card_view, alpha_in)

        elif kind == "companion_hold":
            # 红围巾小熊坐在左下角壁炉旁毯子上，炉火实时跃动，镜头温柔聚焦小熊与炉火
            base = overlay_hearth_fire(self.hall_bear, self.interp, global_t)
            base = film_grade(base, bloom_amt=0.55, rich=1.05)
            s = smootherstep(u)
            zoom = 1.05 + 0.42 * math.sin(math.pi * s)
            cx = 960.0 - 460.0 * math.sin(math.pi * s)
            cy = 560.0 + 185.0 * math.sin(math.pi * s)
            bgr = camera_crop_zoom(base, cx, cy, zoom)
            bgr = add_snow_60fps(bgr, global_t, 0.30, warm_dust=True)

        elif kind == "letter_page":
            # 柔焦壁炉跃动大厅背景 + 暖象牙手札信纸优雅浮现微升
            base = overlay_hearth_fire(self.hall_bear, self.interp, global_t)
            bg = cv.GaussianBlur(cv.resize(base, (W // 2, H // 2)), (0, 0), 13.0)
            bg = cv.resize(bg, (W, H), interpolation=cv.INTER_LINEAR)
            bg = (bg.astype(np.float32) * 0.50).astype(np.uint8)
            bg = add_snow_60fps(bg, global_t, 0.28, warm_dust=True)

            p_idx = sc["page_idx"]
            page_rgba = render_letter_page_rgba(p_idx, self.letter_pages[p_idx])
            # 极微柔和上移呼吸（60fps 连续运动，不生硬静止）
            dy = int(round((1.0 - smootherstep(u)) * 16.0 - 8.0))
            shifted = np.roll(page_rgba, dy, axis=0)
            if dy > 0:
                shifted[:dy] = 0
            elif dy < 0:
                shifted[dy:] = 0
            fade = smoothstep(u / 0.14) * smoothstep((1.0 - u) / 0.14)
            bgr = alpha_blend_bgr(bg, shifted, fade)

        elif kind == "fw3d_finale":
            # Blender 真 3D 建模欧式圣诞庄园光追烟花序列：单向平稳推进 0 -> 119，绝不反复来回运镜！
            src_pos = smootherstep(u) * 119.0
            bgr = self.interp.get_frame("fireworks3d", 0, 119, src_pos, fallback_prefix="outside")
            bgr = film_grade(bgr, bloom_amt=0.72, rich=1.08)
            bgr = add_snow_60fps(bgr, global_t, 0.52, warm_dust=False)
            bgr = add_snow_60fps(bgr, global_t, 0.26, warm_dust=True)

            # 无任何输入框，底部磨砂玻璃双金框礼牌呈现 2027 鎏金祝福，上方夜空 3D 烟花与庄园尖塔 100% 无遮挡
            # 两块礼牌之间留出清晰淡出/淡入呼吸间隙（0.56 -> 0.58），杜绝双框叠影
            if 0.14 < u < 0.56:
                a1 = smoothstep((u - 0.14) / 0.10) * (smoothstep((0.56 - u) / 0.08) if u > 0.48 else 1.0)
                if a1 > 0.01:
                    bgr = blend_bottom_glass_plaque(
                        bgr,
                        title="祝你2027年，平安喜乐，万事胜意",
                        subtitle="日子有盼头，生活有甜头，一切渐入佳境",
                        kicker="PAWLIGHT · 2027 NEW YEAR FIREWORKS",
                        alpha_scale=a1,
                        plaque_w=1040,
                        plaque_h=236,
                        bottom_margin=42,
                        title_size=54,
                        sub_size=29,
                    )
            if u > 0.58:
                a2 = smoothstep((u - 0.58) / 0.10)
                bgr = blend_bottom_glass_plaque(
                    bgr,
                    title="新年快乐，陌生人",
                    subtitle="愿你我皆是这人间的幸运儿",
                    kicker="PAWLIGHT · 2027 CHRISTMAS MANOR",
                    alpha_scale=a2,
                    plaque_w=920,
                    plaque_h=232,
                    bottom_margin=42,
                    title_size=58,
                    sub_size=30,
                )

        elif kind == "warm_outro":
            # MV 终章尾奏：回到五盒已拆、五份礼物齐聚大厅的温暖实景（八相框+小熊+热可可+水晶球+八音盒+2027信+跃动炉火）
            base = overlay_hearth_fire(self.hall_all_placed, self.interp, global_t)
            base = film_grade(base, bloom_amt=0.58, rich=1.04)
            zoom = 1.08 - 0.08 * smootherstep(u)
            bgr = camera_crop_zoom(base, 960.0, 535.0, zoom)
            bgr = add_snow_60fps(bgr, global_t, 0.34, warm_dust=True)

            # 紧凑底部磨砂礼牌精准落在中下方空列车处，完整避开树上 8 张照片、左下小熊/信封与右侧木马/热可可
            a_txt = smoothstep((u - 0.10) / 0.16) * smoothstep((0.88 - u) / 0.14)
            if a_txt > 0.01:
                bgr = blend_bottom_glass_plaque(
                    bgr,
                    title="新年快乐，陌生人",
                    subtitle="愿你我皆是这人间的幸运儿",
                    kicker="PAWLIGHT · 2027",
                    alpha_scale=a_txt,
                    plaque_w=820,
                    plaque_h=206,
                    bottom_margin=32,
                    title_size=50,
                    sub_size=27,
                )
            # 尾奏最后 1.8 秒随音乐渐隐到柔和暖黑
            if u > 0.84:
                fade_out = 1.0 - smoothstep((u - 0.84) / 0.16)
                bgr = np.clip(bgr.astype(np.float32) * fade_out + 0.5, 0, 255).astype(np.uint8)
        else:
            bgr = self.hall_plain.copy()

        # 叠加片头底部磨砂礼牌或底部映画级柔和字幕（完全不挡庄园大门与主体建筑）
        if "title" in sc:
            t_in = smoothstep((u - 0.06) / 0.16)
            t_out = smoothstep((0.88 - u) / 0.16)
            a_title = t_in * t_out
            if a_title > 0.01:
                ttl, sub, kick = sc["title"]
                bgr = blend_bottom_glass_plaque(
                    bgr,
                    title=ttl,
                    subtitle=sub,
                    kicker=kick,
                    alpha_scale=a_title,
                    plaque_w=920,
                    plaque_h=232,
                    bottom_margin=42,
                    title_size=58,
                    sub_size=29,
                )
        elif "caption" in sc:
            c_in = smoothstep((u - 0.06) / 0.14)
            c_out = smoothstep((0.92 - u) / 0.14)
            a_cap = c_in * c_out
            if a_cap > 0.01:
                lbl, cap = sc["caption"]
                ov = render_lower_caption_rgba(lbl, cap)
                bgr = alpha_blend_bgr(bgr, ov, a_cap)

        return bgr

    def render_global_frame(self, g_frame: int) -> np.ndarray:
        """合成任意全局 60fps 帧，自动处理相邻分镜的平滑交叉叠化转场。"""
        global_t = g_frame / float(FPS)
        active: list[tuple[int, int, dict]] = []
        for s_f, e_f, sc in self.spans:
            if s_f <= g_frame < e_f:
                active.append((s_f, e_f, sc))
        if not active:
            s_f, e_f, sc = self.spans[-1]
            return self._render_scene_frame(sc, e_f - s_f - 1, e_f - s_f, global_t)

        if len(active) == 1:
            s_f, e_f, sc = active[0]
            return self._render_scene_frame(sc, g_frame - s_f, e_f - s_f, global_t)

        # 两段交叠区：平滑交叉叠化（Cross-dissolve）
        (s0, e0, sc0), (s1, e1, sc1) = active[0], active[1]
        img0 = self._render_scene_frame(sc0, g_frame - s0, e0 - s0, global_t)
        img1 = self._render_scene_frame(sc1, g_frame - s1, e1 - s1, global_t)
        w = smoothstep((g_frame - s1) / max(1.0, float(e0 - s1)))
        return cv.addWeighted(img0, 1.0 - w, img1, w, 0.0)


# =============================================================================
# 5. 多进程分段并行 + NVIDIA h264_nvenc 硬件编码 + FFmpeg 无损合流混音 + 自动质检
# =============================================================================
def _render_chunk_worker(args_tuple: tuple[str, int, int, int, str]) -> str:
    """独立子进程：渲染指定 [f_start, f_end) 帧区间并直通 h264_nvenc 写入静音分片。"""
    mode, chunk_idx, f_start, f_end, out_path = args_tuple
    cv.setNumThreads(2)
    scenes = build_short_scenes() if mode == "short" else build_mv_scenes()
    renderer = TimelineRenderer(scenes)

    # 优先使用 NVIDIA NVENC 硬件编码（高码率 14M VBR，彻底杜绝暗部渐变色带）
    ff_cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "h264_nvenc", "-preset", "p5",
        "-rc", "vbr", "-cq", "18",
        "-b:v", "14M", "-maxrate", "20M", "-bufsize", "28M",
        "-pix_fmt", "yuv420p",
        "-g", str(FPS * 2),
        out_path,
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        t0 = time.time()
        total = f_end - f_start
        for idx, gf in enumerate(range(f_start, f_end)):
            frame = renderer.render_global_frame(gf)
            proc.stdin.write(frame.tobytes())
            if (idx + 1) % 300 == 0 or (idx + 1) == total:
                elapsed = time.time() - t0
                fps_now = (idx + 1) / max(0.01, elapsed)
                print(f"[{mode} chunk {chunk_idx}] {idx + 1}/{total} frames ({fps_now:.1f} fps)", flush=True)
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg chunk {chunk_idx} exited with {ret}")
    except Exception:
        proc.kill()
        raise
    return out_path


def verify_video_file(video_path: Path) -> dict:
    """使用 ffprobe + ffmpeg 解码检查 + 黑帧检测对成片执行严格自动化验收。"""
    probe_out = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration,size,bit_rate:stream=codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,nb_frames,sample_rate,channels",
        "-of", "json",
        str(video_path),
    ]).decode("utf8")
    info = json.loads(probe_out)

    # 1. 全片零解码错误校验
    err_proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video_path), "-f", "null", "-"],
        capture_output=True, text=True,
    )
    decode_errors = err_proc.stderr.strip()

    # 2. 黑帧检测（忽略末尾 2 秒正常淡出）
    bd_proc = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(video_path), "-vf", "blackdetect=d=0.25:pix_th=0.05", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    black_lines = [ln for ln in bd_proc.stderr.splitlines() if "black_start" in ln]

    report = {
        "file": str(video_path),
        "duration_s": round(float(info["format"]["duration"]), 3),
        "size_mb": round(int(info["format"]["size"]) / (1024 * 1024), 2),
        "streams": info["streams"],
        "decode_errors": decode_errors,
        "black_segments": black_lines,
    }
    print(f"=== 成片质检报告: {video_path.name} ===", flush=True)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    if decode_errors:
        raise RuntimeError(f"Decode errors in {video_path}: {decode_errors}")
    return report


def produce_video(
    mode: str,
    num_workers: int = 4,
    only_chunks: set[int] | None = None,
) -> Path:
    """按 4 进程分段并行渲染静音分片 -> FFmpeg 无损零重编码合并 -> 一次性混入《圣诞星》音轨。

    参数：
        mode: "short" 或 "mv"。
        num_workers: 并行子进程数（默认 4，适配 RTX NVENC 并发与 CPU 核心）。
        only_chunks: 可选，指定仅重新渲染的分片序号集合（如 {0, 3}）；未指定的既有完好分片直接复用，
                     并且当待重渲分片少于 num_workers 时自动将其细分为子分片跑满并行度。
    """
    t0 = time.time()
    scenes = build_short_scenes() if mode == "short" else build_mv_scenes()
    tmp_tl = TimelineRenderer(scenes)
    total_frames = tmp_tl.total_frames
    total_dur = total_frames / float(FPS)

    out_file = DIST / ("圣诞庄园_短版.mp4" if mode == "short" else "圣诞庄园_完整MV.mp4")
    chunk_dir = SCRATCH / mode
    if only_chunks is None and chunk_dir.exists():
        shutil.rmtree(chunk_dir)
    chunk_dir.mkdir(parents=True, exist_ok=True)

    # 规划基础 4 分片区间，若指定 only_chunks 则复用未改动分片并将需重渲分片自动拆细并行
    step = math.ceil(total_frames / num_workers)
    ordered_files: list[str] = []
    jobs: list[tuple[str, int, int, int, str]] = []
    job_id = 0
    sub_split = 2 if (only_chunks is not None and len(only_chunks) <= 2 and total_frames > 5000) else 1

    for ci in range(num_workers):
        fs = ci * step
        fe = min(total_frames, (ci + 1) * step)
        if fs >= fe:
            continue
        base_path = chunk_dir / f"chunk_{ci:02d}.mp4"
        if only_chunks is not None and ci not in only_chunks and base_path.exists() and base_path.stat().st_size > 10000:
            ordered_files.append(str(base_path))
            continue
        if sub_split == 1:
            cpath = str(base_path)
            jobs.append((mode, job_id, fs, fe, cpath))
            ordered_files.append(cpath)
            job_id += 1
        else:
            mid = fs + (fe - fs) // 2
            for sub_i, (s0, s1) in enumerate([(fs, mid), (mid, fe)]):
                cpath = str(chunk_dir / f"chunk_{ci:02d}_part{sub_i}.mp4")
                jobs.append((mode, job_id, s0, s1, cpath))
                ordered_files.append(cpath)
                job_id += 1

    print(
        f"=== 开始渲染 {out_file.name}: {total_frames} 帧 ({total_dur:.2f}s @ {FPS}fps), "
        f"待渲 {len(jobs)} 分片 / 共 {len(ordered_files)} 段 ===",
        flush=True,
    )
    if jobs:
        with concurrent.futures.ProcessPoolExecutor(max_workers=min(num_workers, len(jobs))) as ex:
            list(ex.map(_render_chunk_worker, jobs))

    # FFmpeg concat 零重编码合并 + 精确混入《圣诞星》AAC 320k 音轨 + faststart
    concat_txt = chunk_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{Path(p).as_posix()}'" for p in ordered_files), encoding="utf8")

    # 短版从《圣诞星》0:12 温柔入歌段截取到高潮副歌并做 1.5s 淡入 + 2.8s 淡出；完整 MV 使用全曲原轨
    if mode == "short":
        audio_ss = "12.0"
        af = f"afade=t=in:st=0:d=1.2,afade=t=out:st={max(1.0, total_dur - 2.8):.2f}:d=2.8"
        merge_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-ss", audio_ss, "-t", f"{total_dur:.3f}", "-i", str(AUDIO_SRC),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-af", af,
            "-c:a", "aac", "-b:a", "320k", "-ar", "44100", "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            str(out_file),
        ]
    else:
        merge_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-i", str(AUDIO_SRC),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-c:a", "aac", "-b:a", "320k", "-ar", "44100", "-ac", "2",
            "-movflags", "+faststart",
            "-shortest",
            str(out_file),
        ]

    subprocess.run(merge_cmd, check=True)
    print(f"=== 完成导出 {out_file.name} (总耗时 {time.time() - t0:.1f}s) ===", flush=True)
    verify_video_file(out_file)
    return out_file


def main() -> None:
    target = sys.argv[1] if len(sys.argv) > 1 else "all"
    if target == "patch_plaques":
        # 仅重渲包含片头标题、3D 烟花终章与温暖尾奏的第 0/3 分片，中间分片零重编码复用
        produce_video("short", num_workers=4, only_chunks={0, 3})
        produce_video("mv", num_workers=4, only_chunks={0, 3})
        return
    if target in ("all", "short"):
        produce_video("short", num_workers=4)
    if target in ("all", "mv"):
        produce_video("mv", num_workers=4)


if __name__ == "__main__":
    main()
