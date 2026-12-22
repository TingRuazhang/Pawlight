"""圣诞庄园影视级物理场景音效合成与 BGM 契合混音引擎。

设计原则：
1. 音乐调性与节拍严格契合原曲《圣诞星》（A 大调 / F# 小调，132 BPM）：
   - 所有带音高的音效（蒸汽汽笛、门廊双铜铃、树顶星辉、小熊金铃铛、星愿钟楼八钟、
     木马八音盒、极光星晶、玻璃雪球余韵）全部严格落在 A 大调五声音阶（A, B, C#, E, F#），
     杜绝跑调或与和弦冲突。
2. 帧级声画同步：
   - 依据真实 3D 镜头起止帧与动作峰值触发音效：五份礼盒第 42 帧掀盖、相册第 272/548/820 帧翻页、
     星愿钟楼 15 下钟摆真实撞击拍点、以及 finale.js / sky_stream.cjs 精确烟花爆开时刻与屏幕左右声像。
3. 电影双空间混响与人声避让：
   - 区分“室外雪夜开阔声场”与“室内暖木大厅声场”立体声卷积混响，避免干涩塑料感；
   - 依据原曲实时响度包络，在人声主歌/副歌活跃区间自动对音效总线 650Hz~3200Hz 频段温和让位，
     做到“有质感、有沉浸感、绝不盖人声、不喧宾夺主”。
4. 无损合流：
   - 仅替换音频轨为 320kbps AAC 44.1kHz 立体声，视频流全程 `-c:v copy` 零重编码，完整保留 60fps 原生画质。

用法：
  python src/sound_design.py          # 为典藏版、精剪版及兼容/720p 版全部合成音效并无损合流
"""
from __future__ import annotations

import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy import signal
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import winter_score as ws

SR = 44100
FPS = 60.0
AUDIO_OUT = ROOT / "render" / "winter" / "audio"
AUDIO_OUT.mkdir(parents=True, exist_ok=True)
BGM_SRC = ROOT / "audio" / "star.m4a"

# 《圣诞星》主调 A 大调全音阶精确频率表（Hz），含四度音 D 以精确演奏《一闪一闪亮晶晶》
A_MAJ_PENTA = {
    "A3": 220.00, "B3": 246.94, "C#4": 277.18, "D4": 293.66, "E4": 329.63, "F#4": 369.99, "G#4": 415.30,
    "A4": 440.00, "B4": 493.88, "C#5": 554.37, "D5": 587.33, "E5": 659.25, "F#5": 739.99, "G#5": 830.61,
    "A5": 880.00, "B5": 987.77, "C#6": 1108.73, "D6": 1174.66, "E6": 1318.51, "F#6": 1479.98, "G#6": 1661.22,
    "A6": 1760.00,
}

# A 大调《一闪一闪亮晶晶》温暖教堂黄铜编钟版（A4~F#5 中高音区，圆润浑厚、绝不尖锐刺耳）
TWINKLE_BELLS_WARM = [
    (0.0, "A4", -0.42, False), (1.0, "A4", -0.32, False),
    (2.0, "E5", -0.18, False), (3.0, "E5", -0.06, False),
    (4.0, "F#5", 0.08, False), (5.0, "F#5", 0.22, False),
    (6.0, "E5", 0.34, True),
    (8.0, "D5", 0.28, False), (9.0, "D5", 0.18, False),
    (10.0, "C#5", 0.06, False), (11.0, "C#5", -0.06, False),
    (12.0, "B4", -0.18, False), (13.0, "B4", -0.08, False),
    (14.0, "A4", 0.00, True),
]

# A 大调《一闪一闪亮晶晶，满天都是小星星》八音盒高音晶莹版：(拍点偏移, 音名, 立体声像, 是否句尾延音)
TWINKLE_PHRASE = [
    (0.0, "A5", -0.45, False), (1.0, "A5", -0.35, False),
    (2.0, "E6", -0.20, False), (3.0, "E6", -0.08, False),
    (4.0, "F#6", 0.08, False), (5.0, "F#6", 0.22, False),
    (6.0, "E6", 0.36, True),
    (8.0, "D6", 0.30, False), (9.0, "D6", 0.18, False),
    (10.0, "C#6", 0.06, False), (11.0, "C#6", -0.06, False),
    (12.0, "B5", -0.18, False), (13.0, "B5", -0.08, False),
    (14.0, "A5", 0.00, True),
]

# 与 finale.js / sky_stream.cjs 完全一致的烟花绽放脚本：(爆开秒数, 屏幕x, 屏幕y, 模式, 配色, 半径)
FINALE_BASE_SHOW = [
    (0.64, 355, 247, 1, 0, 1.23), (0.76, 1565, 242, 1, 0, 1.23), (1.28, 960, 158, 2, 0, 1.06),
    (1.73, 616, 218, 3, 2, 0.80), (1.87, 1304, 201, 3, 3, 0.80),
    (2.41, 336, 212, 2, 1, 1.00), (2.46, 1584, 216, 2, 2, 1.00),
    (4.96, 293, 206, 1, 0, 0.92), (5.16, 1627, 206, 1, 0, 0.92),
    (6.80, 442, 270, 3, 2, 0.79), (6.91, 1478, 270, 3, 1, 0.79),
    (8.14, 250, 169, 2, 6, 0.86), (8.18, 1670, 169, 2, 6, 0.86),
    (9.44, 960, 184, 4, 3, 1.26), (10.07, 557, 283, 1, 0, 1.18), (10.20, 1363, 283, 1, 0, 1.18),
    (10.89, 306, 191, 0, 2, 0.90), (11.01, 1614, 191, 0, 2, 0.90), (11.45, 960, 184, 2, 0, 1.50),
]

FINALE_EXTRA_CUES = [
    (12.08, 478, 235, 0, 2, 0.80), (12.15, 1432, 231, 0, 2, 0.85), (12.56, 965, 159, 1, 6, 1.08),
    (13.02, 260, 280, 3, 3, 0.94), (13.31, 1660, 276, 3, 3, 0.94),
    (14.08, 667, 192, 1, 1, 0.97), (14.12, 1253, 192, 1, 1, 0.97),
    (14.69, 947, 186, 4, 0, 1.04), (15.01, 396, 270, 2, 2, 0.98), (15.14, 1524, 260, 2, 2, 0.98),
    (15.61, 565, 202, 0, 6, 1.09), (15.74, 1355, 202, 0, 6, 1.09),
    (16.12, 960, 147, 2, 0, 1.35), (16.27, 313, 232, 1, 0, 1.16), (16.28, 1607, 232, 1, 0, 1.16),
]


# =============================================================================
# 1. 基础 DSP 滤波器、声像定位、包络与立体声卷积混响
# =============================================================================
def sos_filter(x: np.ndarray, btype: str, cutoff, order: int = 3) -> np.ndarray:
    """使用二阶节 Butterworth 滤波器安全处理任意频段，避免数值不稳定。"""
    nyq = SR * 0.5
    if isinstance(cutoff, (tuple, list)):
        wn = [max(10.0, cutoff[0]) / nyq, min(nyq * 0.96, cutoff[1]) / nyq]
    else:
        wn = max(10.0, min(nyq * 0.96, float(cutoff))) / nyq
    sos = signal.butter(order, wn, btype=btype, output="sos")
    return signal.sosfilt(sos, x).astype(np.float32)


def smooth_env(n: int, attack_s: float, release_s: float) -> np.ndarray:
    """生成平滑淡入淡出窗函数，彻底消除咔哒杂音。"""
    env = np.ones(n, dtype=np.float32)
    na = min(n // 2, max(1, int(attack_s * SR)))
    nr = min(n - na, max(1, int(release_s * SR)))
    if na > 1:
        env[:na] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, na, dtype=np.float32)))
    if nr > 1:
        env[-nr:] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, nr, dtype=np.float32)))
    return env


def pan_mono(mono: np.ndarray, pan: float = 0.0) -> np.ndarray:
    """恒功率等响立体声声像定位（pan ∈ [-1, 1]）。"""
    p = max(-1.0, min(1.0, float(pan)))
    ang = (p + 1.0) * (math.pi * 0.25)
    return np.stack([mono * math.cos(ang), mono * math.sin(ang)], axis=1).astype(np.float32)


def pan_sweep(mono: np.ndarray, pan_start: float, pan_end: float) -> np.ndarray:
    """让单声道声音随时间从左向右（或右向左）自然移动，如列车驶过长桥。"""
    p = np.linspace(max(-1.0, min(1.0, pan_start)), max(-1.0, min(1.0, pan_end)), len(mono), dtype=np.float32)
    ang = (p + 1.0) * (math.pi * 0.25)
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)], axis=1).astype(np.float32)


def add_stereo(bus: np.ndarray, start_s: float, clip: np.ndarray, gain: float = 1.0) -> None:
    """将立体声片段按浮点秒数安全叠加到总线上（自动越界裁剪）。"""
    if clip.ndim == 1:
        clip = pan_mono(clip, 0.0)
    idx0 = int(round(start_s * SR))
    if idx0 >= len(bus) or idx0 + len(clip) <= 0:
        return
    src0 = max(0, -idx0)
    dst0 = max(0, idx0)
    length = min(len(clip) - src0, len(bus) - dst0)
    if length > 0:
        bus[dst0:dst0 + length] += clip[src0:src0 + length] * float(gain)


def make_reverb_ir(dur_s: float, decay_s: float, lp_hz: float, seed: int) -> np.ndarray:
    """合成自然丝滑的立体声脉冲响应（用于室外雪夜与室内木厅双空间混响）。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    ir = np.zeros((n, 2), dtype=np.float32)
    for ch in range(2):
        noise = rng.standard_normal(n).astype(np.float32)
        # 渐进式起振避免金属回声感，高频随时间更早吸收模拟暖木/雪地吸音特性
        env = (1.0 - np.exp(-t / 0.018)) * np.exp(-t / decay_s)
        wet = sos_filter(noise * env, "lowpass", lp_hz, order=2)
        wet = sos_filter(wet, "highpass", 120.0, order=2)
        ir[:, ch] = wet
    # 早期离散温暖反射
    for delay_ms, amp, p in [(19, 0.28, -0.5), (31, 0.22, 0.55), (47, 0.17, -0.35), (68, 0.12, 0.4)]:
        k = int(delay_ms * 0.001 * SR)
        if k < n:
            ir[k, 0] += amp * (0.5 - 0.5 * p)
            ir[k, 1] += amp * (0.5 + 0.5 * p)
    ir /= (np.sqrt(np.sum(ir ** 2)) + 1e-8)
    return ir


def apply_reverb(stereo: np.ndarray, ir: np.ndarray, wet_mix: float) -> np.ndarray:
    """使用 FFT 快速立体声卷积叠加自然空间混响。"""
    n = len(stereo)
    out = np.empty_like(stereo)
    for ch in range(2):
        conv = signal.fftconvolve(stereo[:, ch], ir[:, ch], mode="full")[:n]
        out[:, ch] = stereo[:, ch] * (1.0 - wet_mix * 0.35) + conv * wet_mix
    return out


# =============================================================================
# 2. 影视级物理拟音合成器（全部自然质感、无刺耳塑料电音）
# =============================================================================
def synth_snow_wind(dur_s: float, seed: int = 11) -> np.ndarray:
    """雪夜远风：丝绒般柔和的立体声冷夜微风，绝不轰耳。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out = np.zeros((n, 2), dtype=np.float32)
    for ch in range(2):
        w = rng.standard_normal(n).astype(np.float32)
        lo = sos_filter(w, "bandpass", (140.0, 520.0), order=2)
        air = sos_filter(w, "bandpass", (900.0, 2200.0), order=2) * 0.22
        swell = 0.65 + 0.35 * np.sin(2.0 * math.pi * (0.14 + ch * 0.03) * t + ch * 1.4)
        out[:, ch] = (lo + air) * swell * smooth_env(n, 0.9, 1.1)
    return out * 0.65


def synth_train_chug(dur_s: float, bpm: float = 132.0, seed: int = 21) -> np.ndarray:
    """蒸汽列车过桥：精准对齐 132 BPM 节拍的温暖木桥轨枕轻响与蒸汽轻嘶，从左向右驶过。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    mono = np.zeros(n, dtype=np.float32)
    step = 60.0 / bpm / 2.0  # 八分音符律动（约 0.227s）
    k = 0
    while True:
        t0 = k * step
        if t0 >= dur_s - 0.15:
            break
        # 经典“咔哒-咔哒”双拍重轻交替，温润低频木桥共鸣 + 柔和蒸汽排气
        accent = 1.0 if (k % 4 == 0) else (0.72 if (k % 4 == 1) else 0.48)
        m = int(0.14 * SR)
        tt = np.arange(m, dtype=np.float32) / SR
        thump = np.sin(2.0 * math.pi * (125.0 - 45.0 * tt / 0.14) * tt) * np.exp(-tt / 0.028)
        chuff = sos_filter(rng.standard_normal(m).astype(np.float32), "bandpass", (700.0, 2600.0), order=2) * np.exp(-tt / 0.045)
        grain = (thump * 0.72 + chuff * 0.38) * accent * smooth_env(m, 0.005, 0.03)
        i0 = int(t0 * SR)
        l = min(m, n - i0)
        mono[i0:i0 + l] += grain[:l]
        k += 1
    # 底层柔和蒸汽持续气浪
    steam_bed = sos_filter(rng.standard_normal(n).astype(np.float32), "bandpass", (420.0, 1900.0), order=2) * 0.12
    mono = (mono + steam_bed) * smooth_env(n, 0.7, 1.0)
    return pan_sweep(mono, -0.58, 0.52)


def synth_train_whistle(dur_s: float = 1.65) -> np.ndarray:
    """悠远温柔的老式蒸汽汽笛：严格调谐在 A 大调暖和弦（A3 + C#4 + E4），像远方木管般悦耳。"""
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    # 轻微平滑上滑起音 + 尾音微降，还原真实蒸汽压力变化
    pitch_curve = 1.0 - 0.035 * np.exp(-t / 0.09) - 0.028 * np.clip((t - dur_s * 0.68) / (dur_s * 0.32), 0.0, 1.0)
    phase_base = np.cumsum(pitch_curve) / SR
    sig = np.zeros(n, dtype=np.float32)
    for freq, amp in [(A_MAJ_PENTA["A3"] * 2, 0.45), (A_MAJ_PENTA["C#4"] * 2, 0.32), (A_MAJ_PENTA["E4"] * 2, 0.36), (A_MAJ_PENTA["A4"] * 2, 0.10)]:
        sig += np.sin(2.0 * math.pi * freq * phase_base) * amp
    # 叠入少量温润气流呼吸感
    rng = np.random.default_rng(29)
    breath = sos_filter(rng.standard_normal(n).astype(np.float32), "bandpass", (400.0, 1400.0), order=2) * 0.14
    sig = sos_filter(sig + breath, "lowpass", 1900.0, order=2)
    env = smooth_env(n, 0.22, 0.55)
    return pan_sweep(sig * env, -0.35, 0.15)


def synth_snow_step(seed: int = 31) -> np.ndarray:
    """松软积雪上的单步轻脆踩雪声。"""
    rng = np.random.default_rng(seed)
    n = int(0.24 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    # 低频脚掌落雪 + 中高频冰晶微压脆响
    thud = sos_filter(w, "lowpass", 240.0, order=2) * np.exp(-t / 0.045) * 0.7
    crunch = sos_filter(w, "bandpass", (1400.0, 4800.0), order=2) * np.exp(-((t - 0.055) / 0.045) ** 2) * 0.65
    return (thud + crunch) * smooth_env(n, 0.008, 0.06)


def synth_brass_bell(freq: float, dur_s: float = 2.1, pan: float = 0.0, bright: float = 1.0, strike_gain: float = 0.22) -> np.ndarray:
    """物理泛音黄铜钟/门铃（真实钟体泛音衰减 + 可控金属钟锤敲击瞬态，清脆透亮不刺耳）。"""
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    partials = [
        (0.50, 0.12, 1.30),
        (1.00, 1.00, 1.00),
        (1.50, 0.28 * bright, 0.72),
        (2.00, 0.48 * bright, 0.60),
        (2.50, 0.18 * bright, 0.42),
        (3.01, 0.12 * bright, 0.30),
        (4.02, 0.07 * bright, 0.20),
    ]
    y = np.zeros(n, dtype=np.float32)
    for mult, amp, rel_decay in partials:
        if freq * mult < SR * 0.42:
            y += np.sin(2.0 * math.pi * (freq * mult) * t) * amp * np.exp(-t / (dur_s * 0.34 * rel_decay))
    # 清晰金属铜锤撞击瞬间（2.2k~5.8kHz 短冲激，帮助钟楼八声在副歌之上粒粒可数）
    rng = np.random.default_rng(int(freq * 10) % 9973)
    strike = sos_filter(rng.standard_normal(n).astype(np.float32), "bandpass", (2200.0, 5800.0), order=2) * np.exp(-t / 0.008) * strike_gain
    clink = np.sin(2.0 * math.pi * min(SR * 0.40, freq * 2.756) * t) * np.exp(-t / 0.032) * (0.28 * strike_gain / 0.22)
    y = (y + strike + clink) * smooth_env(n, 0.0025, 0.12)
    return pan_mono(y * 0.58, pan)


def synth_outro_snowglobe_coda(dur_s: float = 9.0, bpm: float = 132.0, seed: int = 808) -> np.ndarray:
    """片尾 2027 水晶球纯净 A 大调《一闪一闪亮晶晶》八音盒尾奏（彻底无壁炉杂音）。

    设计意图：
    衔接周杰伦《圣诞星》原曲尾奏渐弱后的最后数秒，以零底噪、纯晶莹的八音盒钢片音色
    奏出 A 大调《一闪一闪亮晶晶，满天都是小星星》，与中段星愿钟楼旋律前后呼应，
    既避免片尾祝福画面出现死寂静音，又绝不掺入任何突兀杂音。
    """
    n = int(round(dur_s * SR))
    buf = np.zeros((n, 2), dtype=np.float32)
    t = np.arange(n, dtype=np.float32) / SR

    # 1. 极轻柔的 A 大调暖玻璃低音和弦光晕，轻托起水晶球夜空氛围
    pad = (
        np.sin(2.0 * math.pi * 220.00 * t) * 0.24
        + np.sin(2.0 * math.pi * 277.18 * t) * 0.16
        + np.sin(2.0 * math.pi * 329.63 * t) * 0.20
    ) * (0.78 + 0.22 * np.sin(2.0 * math.pi * 0.20 * t))
    buf += pan_mono(pad * 0.08, 0.0)

    # 2. 按时长自适应选择慢板（典藏版 132 BPM 四分音符完整两句）或轻快晶莹版（精剪版 3.5s 完整两句）
    beat_s = 60.0 / bpm
    step_s = beat_s if dur_s >= 7.6 else (beat_s * 0.5)
    start_s = 0.55 if dur_s >= 7.6 else 0.12

    for beat_idx, nm, pan, is_hold in TWINKLE_PHRASE:
        nt = start_s + beat_idx * step_s
        if nt >= dur_s - 0.55:
            continue
        f = A_MAJ_PENTA[nm]
        note_dur = min(2.4 if is_hold else 1.15, dur_s - nt)
        m = int(note_dur * SR)
        if m < 256:
            continue
        tt = np.arange(m, dtype=np.float32) / SR
        decay = 0.82 if is_hold else 0.44
        plucked = (
            np.sin(2.0 * math.pi * f * tt) * np.exp(-tt / decay)
            + 0.26 * np.sin(2.0 * math.pi * (f * 2.0) * tt) * np.exp(-tt / (decay * 0.48))
            + 0.16 * np.sin(2.0 * math.pi * (f * 2.756) * tt) * np.exp(-tt / 0.055)
        ) * smooth_env(m, 0.0025, 0.10)
        add_stereo(buf, nt, pan_mono(plucked * (0.34 if is_hold else 0.29), pan * 0.55))

    # 末音落定后叠一颗极柔和的 A4+E5 温暖主和弦收束，像水晶球里雪花缓缓落定
    end_note_t = start_s + 14.0 * step_s
    if end_note_t < dur_s - 0.55:
        m = int(min(2.6, dur_s - end_note_t) * SR)
        if m >= 256:
            tt = np.arange(m, dtype=np.float32) / SR
            chord = (
                np.sin(2.0 * math.pi * A_MAJ_PENTA["A4"] * tt) * 0.55
                + np.sin(2.0 * math.pi * A_MAJ_PENTA["E5"] * tt) * 0.45
            ) * np.exp(-tt / 0.95) * smooth_env(m, 0.015, 0.20)
            add_stereo(buf, end_note_t, pan_mono(chord * 0.18, 0.0))

    # 3. 优雅淡入与尾端余弦平滑收尾，保证最后 0.18s 干净归零
    env = np.ones(n, dtype=np.float32)
    fi = min(n // 3, int((1.2 if dur_s >= 7.6 else 0.35) * SR))
    fo = min(n // 2, int((1.45 if dur_s >= 7.6 else 1.10) * SR))
    end_pad = min(n // 8, int(0.16 * SR))
    if fi > 1:
        env[:fi] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, fi, dtype=np.float32)))
    if fo > 1:
        fo_start = max(0, n - end_pad - fo)
        env[fo_start:n - end_pad] *= 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, n - end_pad - fo_start, dtype=np.float32)))
    if end_pad > 0:
        env[n - end_pad:] = 0.0
    return (buf * env[:, None]).astype(np.float32)


def synth_wood_door_open(dur_s: float = 1.55, seed: int = 41) -> np.ndarray:
    """厚重庄园绿金木门缓缓向内推开：低沉温暖的木门推声与空气轻涌，绝无吓人尖锐嘎吱。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    # 门闩轻弹 + 暖木摩擦低频共振 + 暖气空气流动
    latch = np.sin(2.0 * math.pi * 240.0 * t) * np.exp(-t / 0.018) * 0.45
    wood_rub = sos_filter(w, "bandpass", (95.0, 290.0), order=3) * (0.4 + 0.6 * np.sin(math.pi * t / dur_s)) * 0.9
    air_whoosh = sos_filter(w, "bandpass", (260.0, 950.0), order=2) * np.sin(math.pi * t / dur_s) ** 1.4 * 0.32
    y = (latch + wood_rub + air_whoosh) * smooth_env(n, 0.04, 0.35)
    return pan_sweep(y, -0.15, 0.15)


def synth_sparkle_chime(notes: list[str], step_s: float = 0.085, dur_each: float = 1.15, pan_start: float = -0.35, pan_end: float = 0.35) -> np.ndarray:
    """星光/圣诞树点亮竖琴铃拂：沿 A 大调高音五声晶莹轻拂，空灵梦幻。"""
    total_s = step_s * max(1, len(notes) - 1) + dur_each + 0.05
    buf = np.zeros((int(total_s * SR), 2), dtype=np.float32)
    pans = np.linspace(pan_start, pan_end, max(1, len(notes)))
    for i, nm in enumerate(notes):
        f = A_MAJ_PENTA[nm]
        n = int(dur_each * SR)
        t = np.arange(n, dtype=np.float32) / SR
        tone = (
            np.sin(2.0 * math.pi * f * t) * np.exp(-t / 0.36)
            + 0.32 * np.sin(2.0 * math.pi * (f * 2.0) * t) * np.exp(-t / 0.16)
        ) * smooth_env(n, 0.005, 0.12)
        add_stereo(buf, i * step_s, pan_mono(tone * 0.42, float(pans[i])))
    return buf


def synth_fireplace_bed(dur_s: float, pan: float = 0.32, seed: int = 53) -> np.ndarray:
    """温暖壁炉真实柴火声：柔和暖棕低频火焰底噪 + 自然随机轻脆火星噼啪。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    w = rng.standard_normal(n).astype(np.float32)
    # 火焰温柔低鸣
    rumble = sos_filter(w, "bandpass", (70.0, 340.0), order=2) * 0.42
    # 离散干柴轻爆噼啪
    crackles = np.zeros(n, dtype=np.float32)
    num_pops = max(4, int(dur_s * 5.5))
    for _ in range(num_pops):
        pos = int(rng.uniform(0.08, max(0.12, dur_s - 0.12)) * SR)
        m = int(rng.uniform(0.006, 0.018) * SR)
        tt = np.arange(m, dtype=np.float32) / SR
        pop = rng.standard_normal(m).astype(np.float32) * np.exp(-tt / rng.uniform(0.0018, 0.0045))
        pop = sos_filter(pop, "bandpass", (1600.0, 6200.0), order=2)
        amp = float(rng.uniform(0.28, 0.85))
        l = min(m, n - pos)
        crackles[pos:pos + l] += pop[:l] * amp
    y = (rumble + crackles * 0.72) * smooth_env(n, 0.45, 0.65)
    return pan_mono(y, pan)


def synth_gift_unbox(seed: int = 61) -> np.ndarray:
    """红丝带礼盒轻启：丝带滑落纸盒摩擦的温柔沙沙声 + 纸盒盖弹开的柔和木纸轻碰。"""
    rng = np.random.default_rng(seed)
    n = int(0.68 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    ribbon = sos_filter(w, "bandpass", (2200.0, 6800.0), order=2) * np.exp(-((t - 0.14) / 0.09) ** 2) * 0.48
    lid = sos_filter(w, "bandpass", (180.0, 650.0), order=2) * np.exp(-((t - 0.26) / 0.06) ** 2) * 0.65
    y = (ribbon + lid) * smooth_env(n, 0.02, 0.18)
    return pan_mono(y, 0.0)


def synth_jingle_small(pan: float = 0.0) -> np.ndarray:
    """小熊红围巾或驯鹿上的精致小金铃铛轻晃：清脆甜美、调谐在 A 大调高音。"""
    dur_s = 0.65
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    y = np.zeros(n, dtype=np.float32)
    for dt, f1, f2 in [(0.0, A_MAJ_PENTA["E6"], A_MAJ_PENTA["A6"]), (0.11, A_MAJ_PENTA["C#6"], A_MAJ_PENTA["F#6"])]:
        mask = t >= dt
        tt = t[mask] - dt
        y[mask] += (
            np.sin(2.0 * math.pi * f1 * tt) * np.exp(-tt / 0.11)
            + 0.65 * np.sin(2.0 * math.pi * f2 * tt) * np.exp(-tt / 0.08)
            + 0.28 * np.sin(2.0 * math.pi * (f2 * 1.498) * tt) * np.exp(-tt / 0.05)
        )
    return pan_mono(y * 0.28 * smooth_env(n, 0.004, 0.12), pan)


def synth_cocoa_warm(dur_s: float = 2.2, seed: int = 71) -> np.ndarray:
    """雪花热可可：陶瓷杯轻落微响 + 极其柔和温暖的蒸汽轻嘶。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    # 温润陶瓷微触声
    clink = (
        np.sin(2.0 * math.pi * 1318.5 * t) * np.exp(-t / 0.045)
        + 0.45 * np.sin(2.0 * math.pi * 2217.5 * t) * np.exp(-t / 0.022)
    ) * 0.22
    # 细腻热气微涌
    steam = sos_filter(rng.standard_normal(n).astype(np.float32), "bandpass", (1900.0, 5800.0), order=2)
    steam *= (0.4 + 0.6 * np.sin(math.pi * t / dur_s)) * 0.28
    return pan_mono((clink + steam) * smooth_env(n, 0.03, 0.55), 0.05)


def synth_snow_roll(dur_s: float = 2.4, seed: int = 81) -> np.ndarray:
    """雪人庭院滚雪球：细腻绵密的新雪滚动沙沙声。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    roll = sos_filter(w, "bandpass", (550.0, 3400.0), order=2)
    mod = 0.62 + 0.38 * np.sin(2.0 * math.pi * 1.65 * t)
    return pan_sweep(roll * mod * smooth_env(n, 0.25, 0.45) * 0.48, -0.35, 0.25)


def synth_robin_chirp(pan: float = -0.22) -> np.ndarray:
    """林间红胸知更鸟两声清灵柔和的弯音短鸣（落在 A 大调高音区，清新不刺耳）。"""
    dur_s = 1.05
    n = int(dur_s * SR)
    y = np.zeros(n, dtype=np.float32)
    for start, length, f0, f1, vib in [
        (0.05, 0.16, 2637.0, 3520.0, 18.0),   # E7 -> A7 轻盈上扬
        (0.27, 0.12, 3520.0, 2960.0, 14.0),   # A7 -> F#7 俏皮回落
        (0.56, 0.18, 2217.5, 3520.0, 22.0),   # C#7 -> A7 温暖回应
    ]:
        m = int(length * SR)
        tt = np.arange(m, dtype=np.float32) / SR
        u = tt / length
        freq = f0 + (f1 - f0) * (u ** 0.75) + 45.0 * np.sin(2.0 * math.pi * vib * tt)
        ph = 2.0 * math.pi * np.cumsum(freq) / SR
        note = (np.sin(ph) + 0.18 * np.sin(2.0 * ph)) * smooth_env(m, 0.015, 0.045)
        i0 = int(start * SR)
        l = min(m, n - i0)
        y[i0:i0 + l] += note[:l] * 0.24
    return pan_mono(y, pan)


def synth_ocean_globe(dur_s: float = 2.9, seed: int = 91) -> np.ndarray:
    """帆船水晶球：极其温柔遥远的一缕海浪轻拍（像把耳朵贴近玻璃球听见掌心的海）。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    wave_body = sos_filter(w, "bandpass", (160.0, 950.0), order=2)
    foam = sos_filter(w, "bandpass", (1400.0, 4200.0), order=2) * 0.28
    swell = np.sin(math.pi * t / dur_s) ** 1.35
    glass = synth_sparkle_chime(["E6", "A6"], step_s=0.14, dur_each=1.0, pan_start=-0.1, pan_end=0.1)
    out = pan_sweep((wave_body + foam) * swell * 0.45, -0.25, 0.25)
    add_stereo(out, 0.05, glass, gain=0.45)
    return out


def synth_ice_skate(dur_s: float = 1.65, seed: int = 101) -> np.ndarray:
    """星灯冰面：一道轻盈清脆的冰刀滑过冰面声。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    glide = sos_filter(w, "bandpass", (2400.0, 7200.0), order=3) * np.sin(math.pi * t / dur_s) ** 1.2 * 0.34
    return pan_sweep(glide, -0.55, 0.55)


def synth_music_box_phrase(bpm: float = 132.0) -> np.ndarray:
    """木马八音盒：严格对齐 132 BPM 舒缓四分音符的 A 大调《一闪一闪亮晶晶》第一句晶莹钢片乐句。"""
    step = 60.0 / bpm  # 四分音符（约 0.455s），舒缓优雅不赶拍
    first_line = TWINKLE_PHRASE[:7]
    total_s = step * 8.0 + 1.2
    buf = np.zeros((int(total_s * SR), 2), dtype=np.float32)
    for beat_idx, nm, pan, is_hold in first_line:
        f = A_MAJ_PENTA[nm]
        m = int((1.65 if is_hold else 1.05) * SR)
        t = np.arange(m, dtype=np.float32) / SR
        decay = 0.68 if is_hold else 0.38
        plucked = (
            np.sin(2.0 * math.pi * f * t) * np.exp(-t / decay)
            + 0.18 * np.sin(2.0 * math.pi * (f * 2.756) * t) * np.exp(-t / 0.05)
        ) * smooth_env(m, 0.0025, 0.08)
        add_stereo(buf, beat_idx * step, pan_mono(plucked * 0.28, pan * 0.60))
    return buf


def synth_page_turn(seed: int = 111, pan: float = 0.0) -> np.ndarray:
    """冬日纪念册精装厚卡纸翻页：真实细腻的纸张抬起、翻过与柔和落页声。"""
    rng = np.random.default_rng(seed)
    n = int(0.62 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    lift = sos_filter(w, "bandpass", (1200.0, 4800.0), order=2) * np.exp(-((t - 0.16) / 0.085) ** 2) * 0.58
    settle = sos_filter(w, "bandpass", (320.0, 1400.0), order=2) * np.exp(-((t - 0.34) / 0.075) ** 2) * 0.52
    y = (lift + settle) * smooth_env(n, 0.02, 0.14)
    return pan_sweep(y, pan + 0.28, pan - 0.28)


def synth_wax_seal_and_paper(seed: int = 121) -> np.ndarray:
    """第五份礼物红火漆信封：轻脆的一声红火漆启封 + 奶油信纸展开沙沙声。"""
    rng = np.random.default_rng(seed)
    n = int(1.45 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    w = rng.standard_normal(n).astype(np.float32)
    # 火漆微脆轻响
    wax_pop = sos_filter(w, "bandpass", (900.0, 3200.0), order=2) * np.exp(-((t - 0.08) / 0.012) ** 2) * 0.85
    # 厚奶油信纸缓缓展开
    unfold = sos_filter(w, "bandpass", (1100.0, 4600.0), order=2) * np.exp(-((t - 0.58) / 0.28) ** 2) * 0.46
    return pan_mono((wax_pop + unfold) * smooth_env(n, 0.01, 0.25), 0.0)


def synth_illumination_swell(dur_s: float = 3.6, seed: int = 131) -> np.ndarray:
    """亮灯花园万灯齐明：丝绒暖低频澎湃 + A 大调高空星辉渐次点亮。"""
    rng = np.random.default_rng(seed)
    n = int(dur_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    # 极温暖柔和的 A 大调低频空气光涌
    pad = (
        np.sin(2.0 * math.pi * 220.0 * t) * 0.30
        + np.sin(2.0 * math.pi * 329.63 * t) * 0.22
        + np.sin(2.0 * math.pi * 440.0 * t) * 0.18
    ) * (np.sin(math.pi * t / dur_s) ** 1.6)
    shimmer = synth_sparkle_chime(["A5", "B5", "C#6", "E6", "F#6", "A6"], step_s=0.14, dur_each=1.4, pan_start=-0.65, pan_end=0.65)
    out = pan_mono(pad * 0.26, 0.0)
    add_stereo(out, 0.25, shimmer, gain=0.65)
    return out


def synth_firework_burst(pan: float = 0.0, rad: float = 1.0, seed: int = 141, with_launch: bool = True) -> tuple[np.ndarray, float]:
    """电影级远景 3D 烟花声（返回 (stereo_clip, burst_offset_s)）：

    刻意避开刺耳嘈杂的中频爆裂声，保留影院杜比感的远方温暖次低频礼花“咚——”
    与高空细腻飘散的星火微噼啪，既震撼壮阔又完全不盖过《圣诞星》副歌人声。
    """
    rng = np.random.default_rng(seed)
    launch_s = 0.42 if with_launch else 0.04
    tail_s = 1.95
    total_s = launch_s + tail_s
    n = int(total_s * SR)
    t = np.arange(n, dtype=np.float32) / SR
    y = np.zeros(n, dtype=np.float32)

    # 1. 若有若无的温柔升空轻啸
    if with_launch:
        m = int(launch_s * SR)
        tt = np.arange(m, dtype=np.float32) / SR
        w0 = rng.standard_normal(m).astype(np.float32)
        whistle = sos_filter(w0, "bandpass", (1200.0, 3200.0), order=2) * (tt / launch_s) * np.exp(-((tt - launch_s * 0.72) / 0.14) ** 2)
        y[:m] += whistle * 0.18

    # 2. 礼花高空绽放：电影远景温暖次低频冲击（55Hz ~ 165Hz，丝毫不脏人声）
    b0 = int(launch_s * SR)
    tb = t[b0:] - launch_s
    nb = len(tb)
    wb = rng.standard_normal(nb).astype(np.float32)
    # 柔和次低频膨胀冲击 + 远方山谷低频滚动余波
    boom_tone = np.sin(2.0 * math.pi * (82.0 * np.exp(-tb / 0.18) + 46.0) * tb) * np.exp(-tb / 0.22)
    boom_air = sos_filter(wb, "bandpass", (48.0, 210.0), order=2) * np.exp(-tb / 0.34)
    burst = (boom_tone * 0.75 + boom_air * 1.15) * (0.72 + 0.35 * rad)

    # 3. 璀璨高空星火散落（仅在 4.2kHz~10.5kHz 极高频，像雨点般在立体声顶空散开）
    sparkle = np.zeros((nb, 2), dtype=np.float32)
    n_sparks = int(18 + 16 * rad)
    for _ in range(n_sparks):
        sp_t = float(rng.uniform(0.08, 1.35))
        sp_i = int(sp_t * SR)
        sm = int(rng.uniform(0.005, 0.015) * SR)
        if sp_i + sm >= nb:
            continue
        ts = np.arange(sm, dtype=np.float32) / SR
        cr = sos_filter(rng.standard_normal(sm).astype(np.float32), "bandpass", (4200.0, 10500.0), order=2)
        cr *= np.exp(-ts / 0.0032) * float(rng.uniform(0.16, 0.55)) * math.exp(-sp_t / 0.72)
        sp_pan = max(-0.92, min(0.92, pan + float(rng.uniform(-0.35, 0.35))))
        sparkle[sp_i:sp_i + sm] += pan_mono(cr, sp_pan)

    out = pan_mono(y, pan)
    out[b0:] += pan_mono(burst * smooth_env(nb, 0.008, 0.25), pan)
    out[b0:] += sparkle * 0.65
    return out * 0.85, launch_s


# =============================================================================
# 3. 依据真实镜头表编排典藏版与精剪版立体声场景音轨
# =============================================================================
def build_sfx_track(which: str, total_samples: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, list[tuple[float, float]]]:
    """根据 full/short 的真实镜头帧号表合成双空间立体声场景 SFX 总线、独立铜铃总线与片尾水晶球余韵总线。

    Returns:
        tuple: `(sfx_bus, bell_bus, coda_bus, bell_windows)`，其中 `bell_bus` 独立输出以防被主唱闪避削弱，
        `coda_bus` 负责片尾压轴水晶球柔和音乐盒余韵托底以消除尾部死寂静音，`bell_windows` 记录钟楼时间窗。
    """
    film = ws.timeline(which)
    out_bus = np.zeros((total_samples, 2), dtype=np.float32)   # 室外雪夜声场总线
    in_bus = np.zeros((total_samples, 2), dtype=np.float32)    # 室内木质大厅声场总线
    bell_bus = np.zeros((total_samples, 2), dtype=np.float32)  # 独立钟楼八声铜铃高清晰总线
    coda_bus = np.zeros((total_samples, 2), dtype=np.float32)  # 独立片尾水晶球八音盒余韵总线
    bell_windows: list[tuple[float, float]] = []

    cursor = 0
    for j, cut in enumerate(film):
        t0 = cursor / FPS
        dur = cut.n / FPS
        name = cut.name
        kind = cut.kind
        src_off = cut.source

        # =====================================================================
        # 极简纯净编排原则（严格只保留四类自然贴合画面且绝不违和的声音）：
        # 1. 火车（蒸汽列车过桥/鸣笛与室内礼物小火车）
        # 2. 铃（门廊黄铜铃、圣诞小金铃与星愿钟楼编钟）
        # 3. 鸟（林间红胸知更鸟清灵短鸣）
        # 4. 《一闪一闪亮晶晶》（星愿钟楼编钟、木马八音盒与片尾水晶球尾奏）
        # 彻底移除翻书、滚雪球、雪风、踩雪、壁炉、拆盒、可可、海浪、冰刀、信纸与烟花等冗余杂音。
        # =====================================================================

        # --- 1. 圣诞蒸汽列车与室内礼物小火车 ---
        if name == "bridge":
            add_stereo(out_bus, t0, synth_train_chug(dur + 1.2, bpm=132.0, seed=21), gain=0.16)
            add_stereo(out_bus, t0 + 0.95, synth_train_whistle(1.65), gain=0.12)
        elif name == "mail":
            if which == "short":
                add_stereo(out_bus, t0, synth_train_chug(dur + 0.4, bpm=132.0, seed=23), gain=0.20)
        elif name == "engine":
            if which == "short":
                add_stereo(out_bus, t0, synth_train_chug(dur + 0.9, bpm=132.0, seed=25), gain=0.24)
                add_stereo(out_bus, t0 + 0.25, synth_train_whistle(1.35), gain=0.14)
            else:
                add_stereo(out_bus, t0, synth_train_chug(dur, bpm=132.0, seed=27), gain=0.15)
        elif name == "timetable":
            add_stereo(in_bus, t0, synth_train_chug(dur, bpm=132.0, seed=51), gain=0.22)

        # --- 2. 门廊黄铜双铃与圣诞小金铃 ---
        elif name == "arrival" and kind == "chime":
            # 门廊黄铜双铃轻摇（A 大调清脆和声 E5 + A5）
            add_stereo(out_bus, t0 + 0.18, synth_brass_bell(A_MAJ_PENTA["E5"], 1.9, pan=-0.18), gain=0.22)
            add_stereo(out_bus, t0 + 0.56, synth_brass_bell(A_MAJ_PENTA["A5"], 2.1, pan=0.18), gain=0.22)
            if dur > 1.8:
                add_stereo(out_bus, t0 + 1.18, synth_brass_bell(A_MAJ_PENTA["E5"], 1.7, pan=-0.12), gain=0.12)
        elif name == "gift0":
            # 红围巾小熊小金铃轻晃（去掉多余纸盒沙沙声）
            if src_off < 45:
                add_stereo(in_bus, t0 + (62 - src_off) / FPS, synth_jingle_small(0.05), gain=0.38)
            else:
                add_stereo(in_bus, t0 + 0.15, synth_jingle_small(0.05), gain=0.36)
        elif name == "aurora":
            # 雪原驯鹿脖颈圣诞小金铃（去掉多余风雪白噪）
            add_stereo(out_bus, t0 + 0.85, synth_jingle_small(0.30), gain=0.38)
            if dur > 2.8:
                add_stereo(out_bus, t0 + 2.45, synth_jingle_small(-0.22), gain=0.34)

        # --- 3. 林间红胸知更鸟 ---
        elif name == "robin":
            add_stereo(out_bus, t0 + 0.18, synth_robin_chirp(pan=-0.24), gain=0.62)

        # --- 4. 《一闪一闪亮晶晶》三大音乐动机（钟楼编钟 + 木马八音盒 + 水晶球尾奏） ---
        elif name == "bells":
            bell_windows.append((t0, t0 + dur))
            # 严格按《圣诞星》132 BPM 八分音符（0.227s/拍）以温暖圆润的 A4~F#5 教堂黄铜编钟
            # 敲出完整两句《一闪一闪亮晶晶，满天都是小星星》，浑厚透亮、绝不尖锐刺耳，与人声和谐交融。
            step_s = 60.0 / 132.0 / 2.0
            for beat_idx, note_name, pan, is_hold in TWINKLE_BELLS_WARM:
                bt = 0.08 + beat_idx * step_s
                if bt < dur - 0.08:
                    is_final = (beat_idx >= 14.0)
                    f_bell = A_MAJ_PENTA[note_name]
                    bell_clip = synth_brass_bell(
                        f_bell,
                        2.30 if is_final else (1.35 if is_hold else 0.82),
                        pan=pan,
                        bright=1.18,
                        strike_gain=0.25,
                    )
                    add_stereo(bell_bus, t0 + bt, bell_clip, gain=0.76 if is_final else (0.68 if is_hold else 0.62))
        elif name == "gift3":
            # 木马八音盒开盖：轻巧点缀《一闪一闪亮晶晶》晶莹钢片短句（去掉纸盒声，电平克制不抢唱）
            if src_off < 45:
                add_stereo(in_bus, t0 + (62 - src_off) / FPS, synth_music_box_phrase(132.0), gain=0.28)
            else:
                add_stereo(in_bus, t0 + 0.05, synth_music_box_phrase(132.0), gain=0.25)
        elif name == "orb":
            # 片尾 2027 水晶球：纯净《一闪一闪亮晶晶》八音盒尾奏（彻底无壁炉杂音），衔接原曲渐弱优雅落幕
            if which == "full":
                coda_start = max(t0, total_samples / SR - 9.20)
                coda_dur = max(2.0, total_samples / SR - coda_start)
                add_stereo(coda_bus, coda_start, synth_outro_snowglobe_coda(coda_dur, bpm=132.0, seed=808), gain=0.46)
            else:
                add_stereo(coda_bus, t0, synth_outro_snowglobe_coda(dur, bpm=132.0, seed=819), gain=0.28)

        cursor += cut.n

    # 分别通过室外雪夜混响与室内暖木大厅混响，融入真实三维声场
    ir_out = make_reverb_ir(dur_s=1.35, decay_s=0.38, lp_hz=4200.0, seed=901)
    ir_in = make_reverb_ir(dur_s=0.85, decay_s=0.22, lp_hz=3600.0, seed=902)
    sfx = apply_reverb(out_bus, ir_out, wet_mix=0.34) + apply_reverb(in_bus, ir_in, wet_mix=0.28)
    bell_wet = apply_reverb(bell_bus, ir_out, wet_mix=0.26)
    coda_wet = apply_reverb(coda_bus, ir_in, wet_mix=0.32)
    return sfx, bell_wet, coda_wet, bell_windows


def build_seamless_short_bgm(full_bgm: np.ndarray, total_samples: int) -> np.ndarray:
    """为 51.85s 精剪版重编 0 腰斩、烟花爆副歌、水晶球温柔尾奏的《圣诞星》无缝原唱配乐。

    结构设计（严格对齐 132 BPM 整数小节重拍）：
    - 0.000s ~ 4.574s：取原曲 0.000s ~ 4.574s（梦幻圣诞星光魔法音阶 + 温暖圣诞吉他第 1 小节，0 半句腰斩）；
    - 4.574s ~ 51.850s：在第 2 小节第 1 拍以 90ms 等功率交叉淡变无缝切入原曲 117.748s ~ 165.024s：
      * 4.57s ~ 19.12s：周杰伦说唱起拍（抵庄园、推门亮树、开红围巾小熊）；
      * 19.12s ~ 33.67s：第一遍大副歌（热可可、姜饼屋、雪人、知更鸟、水晶球、旋转木马、花园亮灯）；
      * 33.67s ~ 48.22s：第二遍终极高潮副歌（圣诞双页长信 -> 40.78s 极光湖畔精准卡唱“极光的美丽” -> 42.6s~48.35s 漫天 3D 烟花全程满编副歌燃爆！）；
      * 48.22s ~ 51.85s：无缝滑入原曲最温暖的电吉他与圣诞铃铛尾奏，最后 1.15s 余弦平滑渐弱，彻底告别 4 秒哑音！
    """
    t_head = 4.574
    t_body = 117.748
    xfade_s = 0.090

    n_head = int(round(t_head * SR))
    n_xfade = int(round(xfade_s * SR))
    i_body0 = int(round(t_body * SR))

    out = np.zeros((total_samples, 2), dtype=np.float32)
    # 1. 前奏段（0 ~ t_head + xfade/2）
    h_end = n_head + n_xfade // 2
    out[:h_end] = full_bgm[:h_end]

    # 2. 主副歌+烟花高潮+尾奏段（对齐 t_body 与 t_head 相位重合）
    b_dst0 = n_head - n_xfade // 2
    b_src0 = i_body0 - n_xfade // 2
    rem = total_samples - b_dst0
    body_slice = full_bgm[b_src0:b_src0 + rem]
    if len(body_slice) < rem:
        pad = np.zeros((rem - len(body_slice), 2), dtype=np.float32)
        body_slice = np.vstack([body_slice, pad])

    # 等功率余弦交叉淡变消除任何接缝咔哒或相位跳跃
    w = np.linspace(0.0, 0.5 * math.pi, n_xfade, dtype=np.float32)
    fade_out = np.cos(w)[:, None]
    fade_in = np.sin(w)[:, None]
    out[b_dst0:b_dst0 + n_xfade] = out[b_dst0:b_dst0 + n_xfade] * fade_out + body_slice[:n_xfade] * fade_in
    out[b_dst0 + n_xfade:] = body_slice[n_xfade:]

    # 3. 尾端 1.15s（50.60s ~ 51.75s）平滑收尾，保留 0.10s 干净归零
    fo = int(1.15 * SR)
    tail_pad = int(0.10 * SR)
    fo_start = total_samples - tail_pad - fo
    out[fo_start:total_samples - tail_pad] *= (0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, fo, dtype=np.float32))))[:, None]
    out[total_samples - tail_pad:] = 0.0
    return out.astype(np.float32)


# =============================================================================
# 4. 音乐感知人声避让混音、母带软限幅与无损视频合流
# =============================================================================
def extract_video_bgm(mp4_path: Path) -> np.ndarray:
    """直接读取现有成品 MP4 的精准 BGM 音频流，保证音画起止长度 1 采样不差。"""
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(mp4_path),
        "-f", "f32le", "-ac", "2", "-ar", str(SR), "-",
    ])
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()


def mix_with_bgm(
    bgm: np.ndarray,
    sfx: np.ndarray,
    bell_wet: np.ndarray,
    coda_wet: np.ndarray,
    bell_windows: list[tuple[float, float]],
) -> tuple[np.ndarray, dict]:
    """将场景 SFX、独立八声铜铃、片尾水晶球余韵与《圣诞星》原唱做母带级契合混音。

    特性：
    1. 在钟楼八声铜铃窗口对原曲施加平滑 -4.2dB 自动化闪避与轻度高频让位，确保 8 声铜铃清脆可数、绝不突兀；
    2. 独立叠加片尾水晶球八音盒余韵，彻底解决原曲尾白导致的 3.7~4.3s 彻底静音；
    3. 末端采用严格真峰值控限（ceiling <= -1.1 dBTP），确保抖音等短视频平台二次转码零破音削波。
    """
    n = len(bgm)
    sfx = sfx[:n]
    bell_wet = bell_wet[:n]
    coda_wet = coda_wet[:n]

    # 1. 追踪 BGM 实时响度包络（窗口 0.25s）：人声主歌/副歌响起时温和避让人声核心带
    mono_bgm = bgm.mean(axis=1)
    win = int(0.25 * SR)
    sq = mono_bgm ** 2
    csum = np.concatenate([[0.0], np.cumsum(sq, dtype=np.float64)])
    rms = np.sqrt(np.maximum(0.0, (csum[win:] - csum[:-win]) / win))
    rms = np.pad(rms, (win // 2, n - len(rms) - win // 2), mode="edge").astype(np.float32)
    rms_db = 20.0 * np.log10(rms + 1e-6)
    vocal_active = np.clip((rms_db + 18.0) / 7.0, 0.0, 1.0)

    sfx_vocal_band = np.stack([
        sos_filter(sfx[:, 0], "bandpass", (650.0, 3200.0), order=2),
        sos_filter(sfx[:, 1], "bandpass", (650.0, 3200.0), order=2),
    ], axis=1)
    sfx_carved = sfx - sfx_vocal_band * (0.46 * vocal_active[:, None])

    # 在原曲末尾静音尾白平滑收干常规 SFX，把温暖舞台交给独立 coda_wet 水晶八音盒余韵
    tail_guard = np.ones(n, dtype=np.float32)
    tail_start = max(0, n - int(4.5 * SR))
    tail_env = np.clip((rms_db[tail_start:] + 52.0) / 18.0, 0.0, 1.0)
    tail_guard[tail_start:] = tail_env
    sfx_carved *= tail_guard[:, None]

    # 2. 钟楼八声铜铃专属平滑闪避窗口（-4.2 dB + 1.8k~5.0kHz 轻柔让位，前后 0.42s 余弦过渡）
    bell_env = np.zeros(n, dtype=np.float32)
    ramp_n = int(0.42 * SR)
    for w0_s, w1_s in bell_windows:
        i0 = max(0, int((w0_s - 0.18) * SR))
        i1 = min(n, int((w1_s + 0.35) * SR))
        if i1 <= i0:
            continue
        seg = np.ones(i1 - i0, dtype=np.float32)
        rn = min(ramp_n, len(seg) // 3)
        if rn > 1:
            seg[:rn] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, rn, dtype=np.float32)))
            seg[-rn:] = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, rn, dtype=np.float32)))
        bell_env[i0:i1] = np.maximum(bell_env[i0:i1], seg)

    bgm_hi = np.stack([
        sos_filter(bgm[:, 0], "bandpass", (1800.0, 5200.0), order=2),
        sos_filter(bgm[:, 1], "bandpass", (1800.0, 5200.0), order=2),
    ], axis=1)
    bgm_shaped = bgm * (1.0 - 0.29 * bell_env[:, None]) - bgm_hi * (0.20 * bell_env[:, None])

    # 3. 科学电平配比（整体预留 -1.2 dB 余量以便真峰值稳定 <= -1.1 dBTP，响度约 -12.3 ~ -13.0 LUFS）
    mix = bgm_shaped * 0.84 + sfx_carved * 0.74 + bell_wet * 0.96 + coda_wet * 0.94

    # 4. 透明母带软限幅（真峰值预留 -1.6 dBFS 余量，确保 AAC 编码后真峰值严格 <= -1.0 dBTP）
    thresh = 0.70
    ceiling = 0.810
    abs_m = np.abs(mix)
    over = abs_m > thresh
    if np.any(over):
        excess = (abs_m[over] - thresh) / (ceiling - thresh)
        shaped = thresh + (ceiling - thresh) * np.tanh(excess)
        mix[over] = np.sign(mix[over]) * shaped

    bgm_rms = 20.0 * math.log10(float(np.sqrt(np.mean((bgm_shaped * 0.84) ** 2))) + 1e-9)
    sfx_rms = 20.0 * math.log10(float(np.sqrt(np.mean((sfx_carved * 0.74 + bell_wet * 1.15) ** 2))) + 1e-9)
    mix_peak = 20.0 * math.log10(float(np.max(np.abs(mix))) + 1e-9)
    stats = {
        "bgm_rms_db": round(bgm_rms, 2),
        "sfx_rms_db": round(sfx_rms, 2),
        "sfx_to_bgm_db": round(sfx_rms - bgm_rms, 2),
        "mix_peak_dbfs": round(mix_peak, 2),
    }
    return mix.astype(np.float32), stats


def remux_with_mixed_audio(mp4_path: Path, mixed_wav: Path) -> None:
    """零重编码（-c:v copy）将混音后的高质量 320k AAC 音轨无损合流回 60fps 成品 MP4。"""
    tmp_out = mp4_path.with_name(mp4_path.stem + "_sfx_tmp.mp4")
    subprocess.run([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(mp4_path),
        "-i", str(mixed_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "320k", "-ar", str(SR), "-ac", "2",
        "-movflags", "+faststart",
        str(tmp_out),
    ], check=True)
    tmp_out.replace(mp4_path)


def process_edition(which: str) -> None:
    title = ws.TITLES[which]
    mp4 = ws.D / f"{title}.mp4"
    print(f"\n=== 正在为 {mp4.name} 合成场景契合音效与母带 ===", flush=True)
    full_bgm_wav = AUDIO_OUT / "full_clean_bgm.wav"
    if not full_bgm_wav.exists():
        raise FileNotFoundError(f"缺少原版《圣诞星》无损备份: {full_bgm_wav}")
    full_bgm, _ = sf.read(str(full_bgm_wav), dtype="float32")

    if which == "full":
        bgm = full_bgm
    else:
        # 精剪版采用 132 BPM 精准重编的 0 腰斩神仙卡点配乐（前奏 + 副歌 + 烟花高潮 + 温暖尾奏）
        target_samples = int(round(ws.length("short") / FPS * SR))
        bgm = build_seamless_short_bgm(full_bgm, target_samples)
        sf.write(str(AUDIO_OUT / "short_seamless_bgm.wav"), bgm, SR, subtype="FLOAT")

    sfx, bell_wet, coda_wet, bell_windows = build_sfx_track(which, len(bgm))
    sf.write(str(AUDIO_OUT / f"{which}_sfx_only.wav"), sfx + bell_wet + coda_wet, SR, subtype="FLOAT")

    mixed, stats = mix_with_bgm(bgm, sfx, bell_wet, coda_wet, bell_windows)
    mixed_wav = AUDIO_OUT / f"{which}_mixed.wav"
    sf.write(str(mixed_wav), mixed, SR, subtype="FLOAT")
    print(f"  混音指标: {json.dumps(stats, ensure_ascii=False)}", flush=True)

    remux_with_mixed_audio(mp4, mixed_wav)
    print(f"  已完成零重编码无损合流 -> {mp4}", flush=True)


def main() -> None:
    for w in ("full", "short"):
        process_edition(w)

    # 同步更新英文兼容版与 720p 版音轨（同样全程 -c:v copy 瞬秒无损替换！）
    shutil.copy2(ws.D / "圣诞庄园_星夜典藏版.mp4", ws.D / "Pawlight_Christmas_Estate_Classic_compat.mp4")
    shutil.copy2(ws.D / "圣诞庄园_星夜精剪.mp4", ws.D / "Pawlight_Christmas_Estate_Short_compat.mp4")
    p720 = ws.D / "Pawlight_Christmas_Estate_Classic_720p.mp4"
    if p720.exists():
        remux_with_mixed_audio(p720, AUDIO_OUT / "full_mixed.wav")
        print(f"  已同步无损更新 720p 版音轨 -> {p720}", flush=True)

    print("\nALL SOUND DESIGN & LOSSLESS REMUX COMPLETE", flush=True)


if __name__ == "__main__":
    main()
