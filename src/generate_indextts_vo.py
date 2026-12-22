"""使用本地 IndexTTS 2.5 为《圣诞庄园》典藏版（39 句）与精剪版（11 句电影预告旁白）合成温柔女声配音。

设计意图：
1. 严守人声听感第一原则：经试听检验，当 `duration_factor` 压低至 0.66 以下时会出现明显急促“赶火车”感；
   因此本脚本将原生 `duration_factor` 严格锁定在最自然悦耳的 `[0.80, 1.04]` 区间（约 4.0~5.0 字/秒），
   既保证拆礼物和游园段落轻快活泼，又保证全片句句从容温润、绝不急促变形。
2. 典藏版（182.73s，全片 39 句共 707 字，平均仅 3.95 字/秒）：
   全部 39 句按各自画面节奏自然生成，再交由 `mix_christmas_film.py` 的全局弹性排布器微调相邻呼吸间隙，
   彻底消除局部短镜头赶词问题。
3. 精剪版（51.85s 快剪预告片）：
   避免将 346 字强行按 16 字/秒塞入 1.2s 闪切镜，而是从方案三原句中精选 11 句最具画面感与情感递进的黄金旁白，
   让 51 秒短片拥有院线级电影预告片的从容配音质感。

用法：
  # 先通过环境变量 INDEXTTS_ROOT 指定本地 IndexTTS 根目录
  python src/generate_indextts_vo.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
from pathlib import Path

# 通过环境变量读取本地 IndexTTS 安装根目录，默认取当前目录下的 third_party/IndexTTS
TTS_ROOT = Path(os.environ.get("INDEXTTS_ROOT", Path(__file__).resolve().parents[1] / "third_party"))
INDEXTTS_DIR = TTS_ROOT / "IndexTTS"
os.environ.setdefault("OMP_NUM_THREADS", "4")
os.environ.setdefault("MKL_NUM_THREADS", "4")
os.environ.setdefault("HF_HOME", str(TTS_ROOT / "deploy-cache" / "huggingface"))
os.environ.setdefault("NLTK_DATA", str(TTS_ROOT / "deploy-cache" / "nltk"))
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
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(INDEXTTS_DIR))

import winter_score as ws
from indextts.infer_v2_5 import IndexTTS2

AUDIO_DIR = ROOT / "render" / "winter" / "audio"
REF_AUDIO = AUDIO_DIR / "voice_ref_female.wav"

# 精剪版（51.85s）电影预告片级 11 句精选旁白：(开始帧, 结束帧, 字幕原文, 样式, 组号)
# 按 51.85s 实际 26 幕快剪画面精准锚定，每句分配 3.3s~5.4s 从容时间窗，零急促感
SHORT_TRAILER_VO = [
    (16, 260, "今年冬天，我为你准备了一趟开往 2027 的专列。", "line", 1),
    (290, 520, "下车吧，门口双铃摇响，这座庄园今晚只为你亮灯。", "line", 3),
    (540, 810, "轻轻推开门，圣诞树正为你一盏盏点亮星光。", "line", 4),
    (860, 1120, "第一份送你红围巾小熊，一直陪着你微笑。", "line", 6),
    (1135, 1385, "热可可与姜饼屋亮起糖灯，满室都是甜甜的香气。", "line", 9),
    (1400, 1650, "去院子里堆个红帽小雪人，连知更鸟也来凑热闹。", "line", 10),
    (1680, 1960, "水晶球与旋转木马八音盒，悄悄旋开冬夜童话。", "line", 12),
    (2040, 2345, "展开 2027 红火漆来信，陪你看雪原上的翡翠极光。", "line", 15),
    (2380, 2630, "祝你 2027 年，平安喜乐，万事胜意。", "salute", 16),
    (2650, 2895, "新年快乐，把整座圣诞庄园送给你。", "salute", 18),
    (2908, 3096, "岁岁相伴，愿你我皆是幸运儿。", "sign", 19),
]


def normalize_spoken_text(text: str) -> str:
    """将字幕文本转换为自然口语读法（把 2027 显式写作二零二七避免误读）。"""
    spoken = text.strip()
    spoken = re.sub(r"\s*2027\s*年", "二零二七年", spoken)
    spoken = re.sub(r"\s*2027\s*", "二零二七", spoken)
    return spoken


def select_emo_vector(text: str, style: str, group_id: int) -> list[float]:
    """按剧情段落分配 8 维情绪向量（温暖微笑、快乐治愈，全程零悲伤零忧郁）。"""
    if style == "sign":
        return [0.24, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.44]
    if style == "salute" or group_id in (16, 18):
        return [0.42, 0.0, 0.0, 0.0, 0.0, 0.0, 0.06, 0.20]
    if any(k in text for k in ("第一份", "第二份", "第三份", "第四份", "小熊", "雪人", "知更鸟", "木马", "姜饼", "拆开")):
        return [0.34, 0.0, 0.0, 0.0, 0.0, 0.0, 0.07, 0.26]
    return [0.22, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.42]


def trim_utterance(wav: np.ndarray, sr: int) -> np.ndarray:
    """裁剪单句首尾多余静音（保留 30ms 自然开头与 45ms 自然收尾，加 12ms 防咔哒淡变）。"""
    y = wav.astype(np.float32)
    if y.ndim > 1:
        y = y.mean(axis=1)
    _, idx = librosa.effects.trim(y, top_db=36, frame_length=512, hop_length=128)
    s0 = max(0, idx[0] - int(0.030 * sr))
    s1 = min(len(y), idx[1] + int(0.045 * sr))
    out = y[s0:s1].copy()
    fade = min(len(out) // 4, int(0.012 * sr))
    if fade > 1:
        out[:fade] *= np.linspace(0.0, 1.0, fade, dtype=np.float32)
        out[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return out


def count_cn_chars(text: str) -> int:
    return max(1, len(re.findall(r"[\u4e00-\u9fff0-9A-Za-z]", text)))


def choose_natural_df(spoken: str, win_s: float) -> float:
    """在最悦耳自然的 [0.80, 1.04] 范围内，按窗口松紧优雅微调原生 duration_factor。

    注意：绝不低于 0.80，从根源上避免急促赶词与语速突变感。
    """
    n_syl = count_cn_chars(spoken)
    # 实测该参考母本在 df=1.0 下自然语速约 3.95 字/秒（含逗号自然微停顿）
    est_at_1 = n_syl / 3.95 + 0.16 * spoken.count("，") + 0.15
    if win_s >= est_at_1 + 0.9:
        # 宽裕抒情/尾声窗口略微从容温暖
        return 0.98 if win_s < 5.0 else 1.02
    if est_at_1 <= win_s - 0.10:
        return 0.94
    # 稍紧凑的礼物或转场镜头：轻快自然（0.80 ~ 0.92），活泼不急促
    ratio = (win_s - 0.12) / max(est_at_1, 0.5)
    return round(max(0.80, min(0.92, ratio)), 3)


def synth_edition(model: IndexTTS2, which: str) -> list[dict]:
    """为指定版本合成全套温柔女声配音并输出精准元数据 manifest.json。"""
    out_dir = AUDIO_DIR / f"vo_{which}"
    out_dir.mkdir(parents=True, exist_ok=True)
    items = ws.subs("full") if which == "full" else SHORT_TRAILER_VO
    manifest = []
    print(f"\n=== IndexTTS 2.5 开始合成 {which} 版配音（共 {len(items)} 句，优雅语速保护 0.80~1.04）===", flush=True)

    for idx, (a, b, raw_text, style, group_id) in enumerate(items, 1):
        start_s = a / ws.FPS
        end_s = b / ws.FPS
        win_s = end_s - start_s
        spoken = normalize_spoken_text(raw_text)
        emo_vec = select_emo_vector(raw_text, style, group_id)
        target_df = choose_natural_df(spoken, win_s)

        wav_path = out_dir / f"{idx:02d}.wav"
        tmp_path = out_dir / f"{idx:02d}_raw.wav"

        # 复用上一轮已经以自然语速生成的合格典藏版音频（若窗口宽裕且时长在合理区间），省去重复推理时间
        reused = False
        if which == "full" and wav_path.exists() and target_df >= 0.93:
            old_y, old_sr = sf.read(str(wav_path), dtype="float32")
            old_dur = len(old_y) / old_sr
            old_cps = count_cn_chars(spoken) / max(old_dur, 0.1)
            old_rms = float(np.sqrt(np.mean(old_y ** 2)))
            if np.isfinite(old_y).all() and old_rms > 0.008 and 3.0 <= old_cps <= 5.05 and old_dur <= win_s + 0.15:
                reused = True
                best_wav, best_sr, best_dur, used_df = old_y, old_sr, old_dur, target_df
                print(
                    f"  [{which} {idx:02d}/{len(items)}] REUSED dur={best_dur:.2f}s "
                    f"({old_cps:.2f}c/s) / win={win_s:.2f}s | {spoken}",
                    flush=True,
                )

        if not reused:
            best_wav = None
            best_sr = 22050
            best_dur = 999.0
            used_df = target_df
            n_syl = count_cn_chars(spoken)
            # 合理语速上限与下限，防止偶发采样异常拖长或吞字截断
            min_ok_dur = max(0.9, n_syl / 6.0)
            max_ok_dur = max(win_s + 0.55, n_syl / 3.1)

            for attempt in range(2):
                cur_df = target_df if attempt == 0 else max(0.80, round(target_df * 0.93, 3))
                torch.manual_seed(2027 + idx * 23 + attempt * 53)
                if torch.cuda.is_available():
                    torch.cuda.manual_seed_all(2027 + idx * 23 + attempt * 53)
                t0 = time.perf_counter()
                model.infer(
                    spk_audio_prompt=str(REF_AUDIO),
                    text=spoken,
                    output_path=str(tmp_path),
                    lang="ZH",
                    emo_vector=emo_vec,
                    duration_factor=float(cur_df),
                    verbose=False,
                    temperature=0.72,
                    top_p=0.82,
                    repetition_penalty=10.0,
                )
                raw_wav, sr = sf.read(str(tmp_path), dtype="float32")
                clean = trim_utterance(raw_wav, sr)
                dur = len(clean) / sr
                rms = float(np.sqrt(np.mean(clean ** 2)))
                cps = n_syl / max(dur, 0.1)
                valid = np.isfinite(clean).all() and rms > 0.006 and (min_ok_dur <= dur <= max_ok_dur)

                dt = time.perf_counter() - t0
                print(
                    f"  [{which} {idx:02d}/{len(items)}] try={attempt+1} df={cur_df:.3f} "
                    f"dur={dur:.2f}s ({cps:.2f}c/s) / win={win_s:.2f}s ({dt:.1f}s) | {spoken}",
                    flush=True,
                )
                if valid:
                    best_wav, best_sr, best_dur, used_df = clean, sr, dur, cur_df
                    # 若时长已舒适落在 win_s + 0.35s 以内（可由全局排布器轻松消化），一次通过
                    if dur <= win_s + 0.35 or cur_df <= 0.81:
                        break
                elif best_wav is None and np.isfinite(clean).all() and rms > 0.004:
                    best_wav, best_sr, best_dur, used_df = clean, sr, dur, cur_df

            if tmp_path.exists():
                tmp_path.unlink()
            if best_wav is None:
                raise RuntimeError(f"第 {idx} 句合成失败: {spoken}")
            sf.write(str(wav_path), best_wav, best_sr, subtype="PCM_16")

        manifest.append({
            "index": idx,
            "start_frame": a,
            "end_frame": b,
            "start_s": round(start_s, 4),
            "end_s": round(end_s, 4),
            "window_s": round(win_s, 4),
            "audio_dur_s": round(best_dur, 4),
            "chars_per_sec": round(count_cn_chars(spoken) / max(best_dur, 0.1), 2),
            "duration_factor": round(float(used_df), 3),
            "style": style,
            "group_id": group_id,
            "emo_vector": emo_vec,
            "text": raw_text,
            "spoken_text": spoken,
            "wav": str(wav_path),
        })

    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    avg_cps = sum(m["chars_per_sec"] for m in manifest) / max(1, len(manifest))
    print(f"=== {which} 版配音完成！共 {len(manifest)} 句，平均语速 {avg_cps:.2f} 字/秒 -> {manifest_path} ===", flush=True)
    return manifest


def main() -> None:
    if not REF_AUDIO.exists():
        raise FileNotFoundError(f"未找到温柔女声参考母本: {REF_AUDIO}")
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA 不可用。")

    print(f"[IndexTTS 2.5] GPU={torch.cuda.get_device_name(0)}, torch={torch.__version__}", flush=True)
    print(f"[IndexTTS 2.5] 参考母本={REF_AUDIO}", flush=True)
    os.chdir(str(INDEXTTS_DIR))
    ckpt_dir = INDEXTTS_DIR / "checkpoints"
    t0 = time.perf_counter()
    model = IndexTTS2(
        cfg_path=str(ckpt_dir / "config.yaml"),
        model_dir=str(ckpt_dir),
        use_bf16=True,
        use_cuda_kernel=False,
        use_deepspeed=False,
        use_qwen_emo=False,
    )
    print(f"[IndexTTS 2.5] 模型加载耗时 {time.perf_counter() - t0:.1f}s", flush=True)

    for which in ("full", "short"):
        synth_edition(model, which)

    print("\nALL_INDEXTTS_VO_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
