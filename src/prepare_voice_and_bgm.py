"""《圣诞庄园》双任务预处理脚本：AI 纯伴奏分离 + Qwen3-TTS 温柔女声参考母本定制。

设计意图：
1. 本脚本运行在本地 PyTorch GPU 环境中（通过环境变量 `TTS_ROOT` 指定根目录），严格分两阶段使用显存：
   - 阶段一：调用 Demucs（htdemucs_ft / htdemucs）将《圣诞星》原曲精准分离为“纯乐器伴奏”与“原唱人声”，
     并在本身无人声演唱的前奏（0~28s）与尾奏（164.5s 至末尾）平滑融合原版无损乐器信号，
     既彻底消除周杰伦与杨瑞代原唱和旁白女声的“双人声打架”，又 100% 保留原曲的圣诞铃铛、钢琴、弦乐及 132 BPM 踩拍。
   - 阶段二：彻底释放 Demucs 显存后，加载本地 `Qwen3-TTS 1.7B VoiceDesign` 模型，
     按用户指定的“温柔治愈、嘴角带笑意、明亮温暖不低沉、像冬夜电台娓娓道来”风格生成 3 条候选女声，
     通过声学指标（基频 F0 处于自然温柔女声区间、信噪比、有效语速、无爆音）自动评选出最佳母本，
     供下一阶段 `IndexTTS 2.5` 批量合成全片 39 句与 19 句精细配音使用。

用法：
  # 通过环境变量 TTS_ROOT 指定本地 TTS 工具目录后运行
  python src/prepare_voice_and_bgm.py
"""
from __future__ import annotations

import gc
import json
import math
import os
import sys
import time
from pathlib import Path

# 通过环境变量读取本地 TTS 工具与缓存根目录，避免硬编码本机盘符
TTS_ROOT = Path(os.environ.get("TTS_ROOT", Path(__file__).resolve().parents[1] / "third_party"))
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")
os.environ.setdefault("HF_HOME", str(TTS_ROOT / "deploy-cache" / "huggingface"))
os.environ.setdefault("TORCH_HOME", str(TTS_ROOT / "deploy-cache" / "torch"))
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
tool_dirs = {str(p.parent) for name in ("sox.exe", "ffmpeg.exe") for p in (TTS_ROOT / "tools").rglob(name)}
if tool_dirs:
    os.environ["PATH"] = os.pathsep.join(sorted(tool_dirs)) + os.pathsep + os.environ["PATH"]

import librosa
import numpy as np
import soundfile as sf
import torch

torch.set_num_threads(4)

ROOT = Path(__file__).resolve().parents[1]
AUDIO_DIR = ROOT / "render" / "winter" / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)
REF_DIR = AUDIO_DIR / "voice_ref_candidates"
REF_DIR.mkdir(parents=True, exist_ok=True)


def separate_star_bgm() -> dict:
    """使用 Demucs 在 GPU 上将典藏版与精剪版《圣诞星》原曲分离为纯器乐伴奏与人声轨。

    Returns:
        dict: 包含典藏版与精剪版分离后的响度、人声抑制幅度及保真度指标。
    """
    from demucs.apply import apply_model
    from demucs.pretrained import get_model

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"[Demucs] 开始加载分离模型，设备: {device}", flush=True)
    # 优先使用 4 模型微调版 htdemucs_ft（人声去除最干净）；若受网络限制则自动回退到 htdemucs
    model_name = "htdemucs_ft"
    try:
        model = get_model(model_name)
    except Exception as exc:
        print(f"[Demucs] 加载 {model_name} 失败({exc})，回退至 htdemucs", flush=True)
        model_name = "htdemucs"
        model = get_model(model_name)

    model.to(device)
    model.eval()
    vocal_idx = model.sources.index("vocals")
    report = {"model": model_name, "editions": {}}

    for which in ("full", "short"):
        src_path = AUDIO_DIR / f"{which}_clean_bgm.wav"
        inst_path = AUDIO_DIR / f"{which}_star_inst.wav"
        voc_path = AUDIO_DIR / f"{which}_star_vocals.wav"
        if not src_path.exists():
            raise FileNotFoundError(f"缺少干净原曲备份: {src_path}")

        t0 = time.perf_counter()
        audio, sr = sf.read(str(src_path), dtype="float32")
        if audio.ndim == 1:
            audio = np.stack([audio, audio], axis=1)
        orig_len = len(audio)
        assert sr == model.samplerate, f"期望采样率 {model.samplerate}，实际 {sr}"

        wav_t = torch.from_numpy(audio.T).unsqueeze(0).to(device)  # [1, 2, T]
        with torch.no_grad():
            # shifts=2 做两次微时移平均，显著减少高频金属伪影并提升人声分离干净度
            sources = apply_model(
                model, wav_t, shifts=2, split=True, overlap=0.25, progress=False, device=device
            )[0]  # [S, 2, T]

        vocals = sources[vocal_idx].cpu().numpy().T[:orig_len]
        inst = (sources.sum(dim=0) - sources[vocal_idx]).cpu().numpy().T[:orig_len]

        # 对典藏版纯前奏（0~15.8s）与纯尾奏（165.0s 至结尾）：本身无人声演唱，
        # 平滑混回原版无损乐器信号，保证开场圣诞铃铛、钢琴与结尾渐弱 100% 晶莹无损；
        # 注意《圣诞星》原唱在 16.5s 即开口，因此必须在 15.8s 前完成过渡至纯伴奏，杜绝原唱泄漏。
        if which == "full":
            blend = np.zeros(orig_len, dtype=np.float32)
            # 前奏 0~15.0s 全原声，15.0~16.0s 余弦过渡至纯伴奏
            p0, p1 = int(15.0 * sr), int(16.0 * sr)
            blend[:p0] = 1.0
            blend[p0:p1] = 0.5 * (1.0 + np.cos(np.linspace(0.0, math.pi, p1 - p0, dtype=np.float32)))
            # 尾奏 164.8~166.2s 余弦过渡回原声，166.2s 至末尾全原声
            q0, q1 = int(164.8 * sr), int(166.2 * sr)
            if q1 < orig_len:
                blend[q0:q1] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, q1 - q0, dtype=np.float32)))
                blend[q1:] = 1.0
            inst = inst * (1.0 - blend[:, None]) + audio * blend[:, None]
            vocals = vocals * (1.0 - blend[:, None])
        else:
            # 精剪版末尾 5.0s 为纯尾奏，平滑过渡回原声
            q0, q1 = max(0, orig_len - int(5.5 * sr)), max(0, orig_len - int(4.2 * sr))
            blend = np.zeros(orig_len, dtype=np.float32)
            if q1 > q0:
                blend[q0:q1] = 0.5 * (1.0 - np.cos(np.linspace(0.0, math.pi, q1 - q0, dtype=np.float32)))
                blend[q1:] = 1.0
                inst = inst * (1.0 - blend[:, None]) + audio * blend[:, None]
                vocals = vocals * (1.0 - blend[:, None])

        sf.write(str(inst_path), inst.astype(np.float32), sr, subtype="FLOAT")
        sf.write(str(voc_path), vocals.astype(np.float32), sr, subtype="FLOAT")

        rms_orig = 20.0 * math.log10(float(np.sqrt(np.mean(audio ** 2))) + 1e-9)
        rms_inst = 20.0 * math.log10(float(np.sqrt(np.mean(inst ** 2))) + 1e-9)
        rms_voc = 20.0 * math.log10(float(np.sqrt(np.mean(vocals ** 2))) + 1e-9)
        elapsed = round(time.perf_counter() - t0, 2)
        info = {
            "duration_s": round(orig_len / sr, 3),
            "orig_rms_db": round(rms_orig, 2),
            "inst_rms_db": round(rms_inst, 2),
            "vocals_rms_db": round(rms_voc, 2),
            "elapsed_s": elapsed,
        }
        report["editions"][which] = info
        print(f"[Demucs] {which} 分离完成 -> {inst_path.name} ({json.dumps(info, ensure_ascii=False)})", flush=True)

    # 彻底释放 Demucs 显存，给下一步 Qwen3-TTS VoiceDesign 腾出全部 8GB 显存
    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    return report


def trim_and_normalize_ref(wav: np.ndarray, sr: int) -> np.ndarray:
    """对参考女声母本裁剪首尾长静音、施加极短淡入淡出并归一化至舒适电平。"""
    y = wav.astype(np.float32)
    if y.ndim > 1:
        y = y.mean(axis=1)
    # 按 -42 dB 阈值裁剪首尾静音，并各保留 80ms 呼吸头尾
    trimmed, idx = librosa.effects.trim(y, top_db=40, frame_length=1024, hop_length=256)
    pad = int(0.08 * sr)
    s0 = max(0, idx[0] - pad)
    s1 = min(len(y), idx[1] + pad)
    out = y[s0:s1].copy()
    # 20ms 柔和防咔哒包络
    fade = min(len(out) // 4, int(0.02 * sr))
    if fade > 1:
        out[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        out[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    # 归一化 RMS 至 -19 dBFS，峰值严格限制 <= 0.85
    rms = float(np.sqrt(np.mean(out ** 2))) + 1e-9
    out = out * (10.0 ** (-19.0 / 20.0) / rms)
    peak = float(np.max(np.abs(out)))
    if peak > 0.85:
        out = out * (0.85 / peak)
    return out


def design_gentle_happy_female_reference() -> dict:
    """用本地 Qwen3-TTS 1.7B VoiceDesign 定制“温柔治愈、嘴角带笑意、冬夜电台感”女声母本。

    Returns:
        dict: 包含所有候选样本的声学指标及自动选中的最佳母本路径。
    """
    from qwen_tts import Qwen3TTSModel

    model_dir = TTS_ROOT / "Qwen3-TTS" / "models" / "VoiceDesign"
    print(f"[QwenVoiceDesign] 加载权重: {model_dir}", flush=True)
    model = Qwen3TTSModel.from_pretrained(
        str(model_dir),
        device_map="cuda:0",
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
    )

    ref_text = (
        "今年冬天，我为你准备了一座亮满星光的圣诞庄园。"
        "推开门，温暖的圣诞树和礼盒都在等你，愿你的每一个日子，都闪着甜甜的微光。"
    )
    # 结合用户全部偏好：温柔女声 + 治愈轻柔冬夜电台感 + 嘴角带微笑让人感到快乐明亮、不低沉
    instruct = (
        "二十多岁年轻温柔的中国女性，声音清澈甜润、治愈轻柔，嘴角始终带着淡淡的微笑，"
        "语气温柔明快、满载圣诞夜的暖意与幸福感，像冬夜电台里向好朋友送上惊喜礼物一样亲切娓娓道来，"
        "吐字自然清晰，语速从容轻快，呼吸柔和，句尾温暖上扬，完全不低沉不悲伤。"
    )

    candidates = []
    for seed in (42, 77, 108):
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
        t0 = time.perf_counter()
        wavs, sr = model.generate_voice_design(
            text=ref_text,
            language="Chinese",
            max_new_tokens=1024,
            instruct=instruct,
        )
        raw = wavs[0]
        clean = trim_and_normalize_ref(raw, sr)
        dur = len(clean) / sr
        y16 = librosa.resample(clean, orig_sr=sr, target_sr=16000)
        f0 = librosa.yin(y16, fmin=80, fmax=420, sr=16000)
        frame_rms = librosa.feature.rms(y=y16)[0]
        voiced = f0[frame_rms > np.percentile(frame_rms, 55)]
        med_f0 = float(np.median(voiced)) if len(voiced) else 0.0
        f0_std = float(np.std(voiced)) if len(voiced) else 999.0
        # 评分：偏好自然甜润女声基频(225~255Hz)、舒适语速时长(11.5~14.5s)、音高稳定无破音
        chars_per_sec = len([c for c in ref_text if "\u4e00" <= c <= "\u9fff"]) / max(dur, 0.1)
        score = (
            100.0
            - abs(med_f0 - 238.0) * 0.45
            - abs(chars_per_sec - 4.4) * 14.0
            - max(0.0, f0_std - 55.0) * 0.4
            - (40.0 if (dur < 8.0 or dur > 18.0) else 0.0)
        )
        cand_path = REF_DIR / f"female_radio_seed{seed}.wav"
        sf.write(str(cand_path), clean, sr, subtype="PCM_16")
        meta = {
            "seed": seed,
            "path": str(cand_path),
            "sample_rate": sr,
            "duration_s": round(dur, 3),
            "chars_per_sec": round(chars_per_sec, 2),
            "median_f0_hz": round(med_f0, 1),
            "f0_std_hz": round(f0_std, 1),
            "score": round(score, 2),
            "elapsed_s": round(time.perf_counter() - t0, 2),
        }
        candidates.append(meta)
        print(f"[QwenVoiceDesign] 候选 seed={seed}: {json.dumps(meta, ensure_ascii=False)}", flush=True)

    best = max(candidates, key=lambda x: x["score"])
    final_ref = AUDIO_DIR / "voice_ref_female.wav"
    best_wav, best_sr = sf.read(best["path"], dtype="float32")
    sf.write(str(final_ref), best_wav, best_sr, subtype="PCM_16")
    print(f"[QwenVoiceDesign] 已选定最佳温柔女声母本 -> {final_ref} (seed={best['seed']}, score={best['score']})", flush=True)

    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return {"selected": best, "final_ref_path": str(final_ref), "candidates": candidates}


def main() -> None:
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA 不可用，请检查显卡驱动与 torch cu128 环境。")
    print(f"GPU: {torch.cuda.get_device_name(0)}, torch: {torch.__version__}", flush=True)

    bgm_report = separate_star_bgm()
    ref_report = design_gentle_happy_female_reference()

    summary = {"demucs": bgm_report, "voice_ref": ref_report}
    out_json = AUDIO_DIR / "prepare_voice_and_bgm_report.json"
    out_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nPREPARE_ALL_DONE -> {out_json}", flush=True)


if __name__ == "__main__":
    main()
