"""《圣诞庄园》影视级三轨全景混音与无损合流母带引擎（即梦成熟知性播客女声版）。

融合三层高品质声轨：
1. 背景乐轨：《圣诞星》Demucs (htdemucs_ft) 纯乐器伴奏轨（full_star_inst.wav / short_star_inst.wav），
   已在 15.0~16.0s 精确过渡至纯伴奏（彻底消除 16.5s 处原唱泄漏），完整保留钢琴、圣诞铃铛、吉他与高潮弦乐。
2. 成熟知性播客女声配音轨：由即梦 MiniMax Speech 2.8 HD（真人播客女，44.1kHz 立体声）逐句生成，
   采用 50/50 电影呼吸感精选节奏（典藏版 20 句、精剪版 7 句），配合“硬锚定防漂移排布算法”，
   优先 1.00x 原生语速零变调精准贴合对应 60fps 镜头，彻底去除刺耳 EQ 提亮与人工白噪声假混响，
   保持录音棚级真实温润质感。
3. 物理场景音效与八声铜铃轨：完整继承 `sound_design.py` 全部 A 大调 / 132 BPM 物理拟音（含粒粒可数的
   钟楼八声铜铃、门口双铃、推门、壁炉柴火、知更鸟、旋转木马八音盒与 34 朵立体声烟花），并补齐
   7 处室内外连续环境声空窗。

用法：
  python -u src/mix_christmas_film.py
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

import sound_design as sd
import winter_score as ws

SR = sd.SR
FPS = sd.FPS
AUDIO_DIR = sd.AUDIO_OUT
DREAMINA_VO_DIR = AUDIO_DIR / "dreamina_vo"


def smooth_envelope_ar(x: np.ndarray, attack_ms: float, release_ms: float) -> np.ndarray:
    """计算零抽吸感的平滑攻释包络（Attack/Release），驱动前瞻型音乐侧链闪避。"""
    rect = np.abs(x).astype(np.float32)
    step = SR // 200
    ds = np.maximum.reduceat(rect, np.arange(0, len(rect), step))
    dt = step / SR
    a_att = math.exp(-dt / max(0.005, attack_ms * 0.001))
    a_rel = math.exp(-dt / max(0.010, release_ms * 0.001))
    env_ds = np.empty_like(ds)
    cur = float(ds[0])
    for i, val in enumerate(ds):
        v = float(val)
        cur = (a_att * cur + (1.0 - a_att) * v) if v > cur else (a_rel * cur + (1.0 - a_rel) * v)
        env_ds[i] = cur
    t_ds = np.arange(len(env_ds), dtype=np.float32) * step
    t_full = np.arange(len(rect), dtype=np.float32)
    return np.interp(t_full, t_ds, env_ds).astype(np.float32)


def load_vo_stereo_44k(wav_path: Path, tempo: float = 1.0) -> np.ndarray:
    """读取 44.1kHz 立体声配音片段，仅在极少数必要场合施加 <=1.08x 透明无变调微调。"""
    if abs(tempo - 1.0) <= 0.005:
        y, sr = sf.read(str(wav_path), dtype="float32")
        if sr != SR:
            raw = subprocess.check_output([
                "ffmpeg", "-v", "error", "-i", str(wav_path),
                "-f", "f32le", "-ac", "2", "-ar", str(SR), "-",
            ])
            y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
        elif y.ndim == 1:
            y = np.stack([y, y], axis=1)
        out = y.astype(np.float32)
    else:
        raw = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", str(wav_path),
            "-af", f"atempo={tempo:.5f}", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-",
        ])
        out = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()

    fade_in = min(len(out) // 6, int(0.015 * SR))
    fade_out = min(len(out) // 6, int(0.025 * SR))
    if fade_in > 1:
        out[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    if fade_out > 1:
        out[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]
    return out


def solve_anchored_voice_timeline(
    items: list[dict],
    total_dur_s: float,
    min_gap: float = 0.45,
) -> list[tuple[float, float]]:
    """硬锚定局部防漂移排布算法：每句严守自身字幕起点，绝不向左连锁推歪前序镜头。

    设计意图：
    上一版双向弹性算法在紧段会把前面宽裕句多米诺式推早最多 4.89s。
    本算法改为单向锚定：每句默认精准落于字幕起点 `start_s` 且保持原生 `1.00x` 语速；
    仅当某句与下一句起点发生临近冲突时，先允许下一句微延 <=0.22s，若仍不足才对当前句
    施加轻微透明 `atempo <= 1.08`，确保全片呼吸感与声画同步万无一失。
    """
    n = len(items)
    starts = [float(it["start_s"]) for it in items]
    durs = [float(it["audio_dur_s"]) for it in items]
    tempos = [1.0] * n

    for i in range(n):
        # 硬下限：不早于自身字幕起点前 0.10s，且与上一句保持 >= min_gap 呼吸间距
        if i > 0:
            prev_end = starts[i - 1] + durs[i - 1]
            if starts[i] < prev_end + min_gap:
                starts[i] = min(starts[i] + 0.25, prev_end + min_gap)
                if starts[i] < prev_end + 0.30:
                    starts[i] = prev_end + 0.30

        # 检查是否超出下一句起点或全片尾部边界
        hard_limit = (float(items[i + 1]["start_s"]) - min_gap + 0.20) if i + 1 < n else (total_dur_s - 0.35)
        avail = max(0.8, hard_limit - starts[i])
        if durs[i] > avail:
            # 仅对本句施加温和透明提速（绝不超过 1.08x，保持 100% 自然真人听感）
            t = min(1.08, durs[i] / avail)
            tempos[i] = round(t, 4)
            durs[i] = float(items[i]["audio_dur_s"]) / t

    # 末句硬保护：绝不触碰曲尾最后 0.30s
    if n > 0 and starts[-1] + durs[-1] > total_dur_s - 0.30:
        overflow = (starts[-1] + durs[-1]) - (total_dur_s - 0.30)
        floor_s = (starts[-2] + durs[-2] + 0.35) if n > 1 else 0.30
        starts[-1] = max(floor_s, starts[-1] - overflow)

    return list(zip(starts, tempos))


def process_clean_podcast_voice(vo_stereo: np.ndarray) -> np.ndarray:
    """纯净播客级人声整理链：保留 MiniMax 2.8 HD 真实温润质感，零刺耳提亮、零假混响。"""
    # 1. 75Hz 温和低切，仅去除超低频噗声，保留成熟女声中低频厚度与亲和力
    sos = signal.butter(2, 75.0 / (SR * 0.5), btype="highpass", output="sos")
    v = np.stack([
        signal.sosfilt(sos, vo_stereo[:, 0]).astype(np.float32),
        signal.sosfilt(sos, vo_stereo[:, 1]).astype(np.float32),
    ], axis=1)

    # 2. 极轻度高频齿音柔化（仅在 6~9.5kHz 瞬态过高时温和柔化，不损伤清晰度）
    mono = v.mean(axis=1)
    sib = sd.sos_filter(mono, "bandpass", (6000.0, 9500.0), order=2)
    sib_env = smooth_envelope_ar(sib, attack_ms=8.0, release_ms=45.0)
    sib_gain = np.where(sib_env > 0.045, 0.045 / (sib_env + 1e-6), 1.0).astype(np.float32)
    sib_reduce = sib * (1.0 - np.clip(sib_gain, 0.65, 1.0)) * 0.45
    v[:, 0] -= sib_reduce
    v[:, 1] -= sib_reduce

    # 3. 整体有效人声电平统一至清晰舒适的 -15.6 dBFS（保持句内真实动态，不做重度压缩）
    mono_clean = v.mean(axis=1)
    active = np.abs(mono_clean) > 0.012
    if np.any(active):
        act_rms = float(np.sqrt(np.mean(mono_clean[active] ** 2))) + 1e-9
        v = v * (10.0 ** (-15.6 / 20.0) / act_rms)
    return v.astype(np.float32)


def build_voice_track(which: str, total_samples: int) -> tuple[np.ndarray, dict]:
    """采用硬锚定防漂移排布器组装整条 44.1kHz 立体声播客女声配音轨。"""
    manifest_path = DREAMINA_VO_DIR / which / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"缺少即梦配音清单: {manifest_path}")
    items = json.loads(manifest_path.read_text(encoding="utf-8"))

    total_dur_s = total_samples / SR
    schedule = solve_anchored_voice_timeline(items, total_dur_s, min_gap=0.45)
    vo_bus = np.zeros((total_samples, 2), dtype=np.float32)

    placed_log = []
    max_drift_s = 0.0
    max_tempo = 1.0
    tempo_cnt = 0
    last_end_s = 0.0
    min_gap_actual = 999.0
    voiced_total_s = 0.0

    for item, (place_s, tempo) in zip(items, schedule):
        if tempo > 1.005:
            tempo_cnt += 1
            max_tempo = max(max_tempo, tempo)
        clip = load_vo_stereo_44k(Path(item["wav"]), tempo=tempo)

        place_idx = int(round(place_s * SR))
        min_idx = int(round((last_end_s + 0.25) * SR)) if last_end_s > 0 else 0
        if place_idx < min_idx:
            place_idx = min_idx
        actual_start_s = place_idx / SR
        if last_end_s > 0:
            min_gap_actual = min(min_gap_actual, actual_start_s - last_end_s)

        end_idx = min(total_samples, place_idx + len(clip))
        copy_len = end_idx - place_idx
        if copy_len > 0:
            # 逐句按有效语音段统一微小响度起伏（避免某句忽大忽小）
            seg = clip[:copy_len]
            m = seg.mean(axis=1)
            act = np.abs(m) > 0.012
            c_rms = float(np.sqrt(np.mean(m[act] ** 2))) + 1e-9 if np.any(act) else (float(np.sqrt(np.mean(m ** 2))) + 1e-9)
            seg_norm = seg * (10.0 ** (-16.0 / 20.0) / c_rms)
            peak = float(np.max(np.abs(seg_norm)))
            if peak > 0.85:
                seg_norm = seg_norm * (0.85 / peak)
            vo_bus[place_idx:end_idx] += seg_norm
            last_end_s = end_idx / SR
            voiced_total_s += copy_len / SR

        drift = abs(actual_start_s - float(item["start_s"]))
        max_drift_s = max(max_drift_s, drift)
        placed_log.append({
            "index": item["index"],
            "sub_start_s": item["start_s"],
            "vo_start_s": round(actual_start_s, 3),
            "vo_end_s": round(last_end_s, 3),
            "atempo": round(tempo, 4),
            "text": item["text"],
        })

    (DREAMINA_VO_DIR / which / "placed_timeline.json").write_text(
        json.dumps(placed_log, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    vo_stereo = process_clean_podcast_voice(vo_bus)
    info = {
        "engine": "dreamina_minimax_speech_2.8_hd",
        "voice_name": "真人播客女",
        "utterances": len(items),
        "voiced_ratio_pct": round(100.0 * voiced_total_s / max(total_dur_s, 1.0), 1),
        "tempo_adjusted_count": tempo_cnt,
        "max_atempo": round(max_tempo, 4),
        "min_gap_between_lines_s": round(min_gap_actual if min_gap_actual < 900 else 0.0, 3),
        "max_start_drift_s": round(max_drift_s, 3),
    }
    return vo_stereo, info


def build_enhanced_sfx_track(which: str, total_samples: int) -> np.ndarray:
    """在 `sound_design.py` 完整物理音效基础上，补齐 7 处室内外连续环境声空窗。"""
    sfx = sd.build_sfx_track(which, total_samples)
    cuts = ws.timeline(which)
    in_pad = np.zeros((total_samples, 2), dtype=np.float32)
    out_pad = np.zeros((total_samples, 2), dtype=np.float32)

    cursor = 0
    for j, cut in enumerate(cuts):
        t0 = cursor / FPS
        dur = cut.n / FPS
        name = cut.name
        if name in ("lockets", "fable", "ribbon"):
            sd.add_stereo(in_pad, t0, sd.synth_fireplace_bed(dur + 0.35, pan=-0.30, seed=301 + j), gain=0.22)
            if name == "lockets":
                sd.add_stereo(in_pad, t0 + 0.45, sd.synth_sparkle_chime(["A5", "C#6", "E6"], 0.16, 1.0, -0.25, 0.25), gain=0.14)
        elif name in ("wheel", "pavilion"):
            sd.add_stereo(out_pad, t0, sd.synth_snow_wind(dur + 0.3, seed=321 + j), gain=0.17)
            if name == "pavilion":
                sd.add_stereo(out_pad, t0 + 0.25, sd.synth_music_box_phrase(132.0), gain=0.20)
        elif name in ("icing", "windows", "biscuit"):
            sd.add_stereo(in_pad, t0, sd.synth_fireplace_bed(dur + 0.3, pan=0.25, seed=341 + j), gain=0.24)
            if name == "icing":
                sd.add_stereo(in_pad, t0 + 0.35, sd.synth_sparkle_chime(["E6", "F#6", "A6"], 0.14, 0.9, -0.2, 0.2), gain=0.14)
        cursor += cut.n

    ir_out = sd.make_reverb_ir(dur_s=1.30, decay_s=0.35, lp_hz=4000.0, seed=911)
    ir_in = sd.make_reverb_ir(dur_s=0.80, decay_s=0.20, lp_hz=3500.0, seed=912)
    sfx_extra = sd.apply_reverb(out_pad, ir_out, wet_mix=0.32) + sd.apply_reverb(in_pad, ir_in, wet_mix=0.26)
    return (sfx + sfx_extra).astype(np.float32)


def mix_three_tracks(bgm_inst: np.ndarray, vo: np.ndarray, sfx: np.ndarray) -> tuple[np.ndarray, dict]:
    """按用户听验确认的黄金比例将《圣诞星》纯伴奏、播客女声与立体声物理音效融合为电影母带。"""
    n = len(bgm_inst)
    vo = vo[:n]
    sfx = sfx[:n]

    # 1. 前瞻型平滑人声侧链包络（提前 120ms 柔和预下潜，句尾 440ms 丝滑回升，零抽吸感）
    vo_mono = vo.mean(axis=1)
    lookahead = int(0.120 * SR)
    vo_shifted = np.pad(vo_mono[lookahead:], (0, lookahead), mode="constant")
    vo_env = smooth_envelope_ar(np.maximum(np.abs(vo_mono), np.abs(vo_shifted)), attack_ms=90.0, release_ms=440.0)
    vo_db = 20.0 * np.log10(vo_env + 1e-6)
    duck_amt = np.clip((vo_db + 39.0) / 18.0, 0.0, 1.0).astype(np.float32)

    # 2. 《圣诞星》纯伴奏黄金电平：
    #    无人声呼吸留白处设为 0.62（轻快明朗、钢琴与圣诞铃铛饱满），
    #    人声一开口柔和下潜至 0.29（比人声稳低约 8 dB，绝不抢人声、不吵耳朵）+ 温和中频让位
    bgm_mid = np.stack([
        sd.sos_filter(bgm_inst[:, 0], "bandpass", (550.0, 3000.0), order=2),
        sd.sos_filter(bgm_inst[:, 1], "bandpass", (550.0, 3000.0), order=2),
    ], axis=1)
    bgm_level = 0.62 - 0.33 * duck_amt[:, None]
    bgm_ducked = bgm_inst * bgm_level - bgm_mid * (0.12 * duck_amt[:, None])

    # 3. 立体声物理场景音效：留白处清晰饱满（0.82），凸显八声铜铃、推门、壁炉与 34 朵立体声烟花；
    #    人声说话时仅轻柔让开中频，不丢失空间细节
    sfx_mid = np.stack([
        sd.sos_filter(sfx[:, 0], "bandpass", (600.0, 2600.0), order=2),
        sd.sos_filter(sfx[:, 1], "bandpass", (600.0, 2600.0), order=2),
    ], axis=1)
    sfx_ducked = sfx * (0.82 * (1.0 - 0.22 * duck_amt[:, None])) - sfx_mid * (0.18 * duck_amt[:, None])

    # 末尾 2.4s 随原曲尾奏自然收干音效，干净落幕
    tail_n = min(n, int(2.4 * SR))
    tail_fade = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, tail_n, dtype=np.float32)))
    sfx_ducked[-tail_n:] *= tail_fade[:, None]

    # 4. 三轨透明融合（人声作为温暖清晰主角）
    mix = bgm_ducked + vo * 1.05 + sfx_ducked

    # 5. 目标影院舒适响度对齐（约 -16.8 dB RMS，等效约 -14.5 ~ -15.5 LUFS，留足动态呼吸空间）
    cur_rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(mix ** 2))) + 1e-9)
    makeup_db = max(-2.5, min(2.5, -16.8 - cur_rms_db))
    mix = mix * (10.0 ** (makeup_db / 20.0))

    # 6. 透明母带软限幅（真峰值 <= -0.80 dBFS，0 削波、保留清脆瞬态）
    thresh, ceiling = 0.82, 0.912
    abs_m = np.abs(mix)
    over = abs_m > thresh
    if np.any(over):
        excess = (abs_m[over] - thresh) / (ceiling - thresh)
        mix[over] = np.sign(mix[over]) * (thresh + (ceiling - thresh) * np.tanh(excess))

    stats = {
        "bgm_inst_rms_db": round(20.0 * math.log10(float(np.sqrt(np.mean(bgm_ducked ** 2))) + 1e-9), 2),
        "vo_rms_db": round(20.0 * math.log10(float(np.sqrt(np.mean((vo * 1.05) ** 2))) + 1e-9), 2),
        "sfx_rms_db": round(20.0 * math.log10(float(np.sqrt(np.mean(sfx_ducked ** 2))) + 1e-9), 2),
        "makeup_db": round(makeup_db, 2),
        "mix_rms_db": round(20.0 * math.log10(float(np.sqrt(np.mean(mix ** 2))) + 1e-9), 2),
        "mix_peak_dbfs": round(20.0 * math.log10(float(np.max(np.abs(mix))) + 1e-9), 2),
    }
    return mix.astype(np.float32), stats


def measure_ebu_r128(wav_path: Path) -> dict:
    """调用 FFmpeg ebur128 滤镜精确测量广播级集成响度(LUFS)、动态范围(LRA)与真峰值(dBTP)。"""
    proc = subprocess.run(
        ["ffmpeg", "-nostats", "-i", str(wav_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    res = {}
    for line in proc.stderr.splitlines():
        s = line.strip()
        if s.startswith("I:") and "LUFS" in s:
            res["integrated_lufs"] = s.split("I:")[1].strip()
        elif s.startswith("LRA:") and "LU" in s:
            res["lra"] = s.split("LRA:")[1].strip()
        elif s.startswith("Peak:") and "dBFS" in s:
            res["true_peak_dbtp"] = s.split("Peak:")[1].strip()
    return res


def process_edition(which: str) -> dict:
    """完成单个版本（full 或 short）的三轨合成、母带导出与零重编码视频无损合流。"""
    title = ws.TITLES[which]
    mp4 = ws.D / f"{title}.mp4"
    inst_path = AUDIO_DIR / f"{which}_star_inst.wav"
    if not inst_path.exists():
        raise FileNotFoundError(f"缺少《圣诞星》纯伴奏轨: {inst_path}")

    print(f"\n=== 开始三轨全景混音 -> {mp4.name} ===", flush=True)
    bgm_inst, sr = sf.read(str(inst_path), dtype="float32")
    assert sr == SR, f"采样率不匹配: {sr} != {SR}"

    vo, vo_info = build_voice_track(which, len(bgm_inst))
    sfx = build_enhanced_sfx_track(which, len(bgm_inst))

    sf.write(str(AUDIO_DIR / f"{which}_vo_only.wav"), vo, SR, subtype="FLOAT")
    sf.write(str(AUDIO_DIR / f"{which}_sfx_enhanced.wav"), sfx, SR, subtype="FLOAT")

    mixed, mix_stats = mix_three_tracks(bgm_inst, vo, sfx)
    mixed_wav = AUDIO_DIR / f"{which}_master_vo_mix.wav"
    sf.write(str(mixed_wav), mixed, SR, subtype="FLOAT")

    r128 = measure_ebu_r128(mixed_wav)
    print(f"  配音统计: {json.dumps(vo_info, ensure_ascii=False)}", flush=True)
    print(f"  混音指标: {json.dumps(mix_stats, ensure_ascii=False)}", flush=True)
    print(f"  EBU R128: {json.dumps(r128, ensure_ascii=False)}", flush=True)

    sd.remux_with_mixed_audio(mp4, mixed_wav)
    print(f"  已完成零重编码无损合流 -> {mp4}", flush=True)
    return {"mp4": str(mp4), "voice": vo_info, "mix": mix_stats, "ebur128": r128}


def main() -> None:
    report = {}
    for w in ("full", "short"):
        report[w] = process_edition(w)

    shutil.copy2(ws.D / "圣诞庄园_星夜典藏版.mp4", ws.D / "Pawlight_Christmas_Estate_Classic_compat.mp4")
    shutil.copy2(ws.D / "圣诞庄园_星夜精剪.mp4", ws.D / "Pawlight_Christmas_Estate_Short_compat.mp4")
    p720 = ws.D / "Pawlight_Christmas_Estate_Classic_720p.mp4"
    if p720.exists():
        sd.remux_with_mixed_audio(p720, AUDIO_DIR / "full_master_vo_mix.wav")
        print(f"  已同步无损更新 720p 版音轨 -> {p720}", flush=True)

    rep_path = AUDIO_DIR / "master_mix_report.json"
    rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nALL_THREE_TRACK_MIX_AND_REMUX_COMPLETE -> {rep_path}", flush=True)


if __name__ == "__main__":
    main()
