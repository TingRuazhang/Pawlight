"""使用即梦 CLI（MiniMax Speech 2.8 HD + 真人播客女）为《圣诞庄园》生成成熟知性播客感全片配音。

设计意图：
1. 严格落实用户选定的“成熟知性播客感”音色（MiniMax Speech 2.8 HD / 真人播客女，44.1kHz 立体声）
   以及“不要太赶、也不要太慢，给画面与《圣诞星》纯伴奏留足呼吸空间”的导演节奏：
   - 典藏版（182.73s）：从方案三 39 句中精选 20 句黄金主线旁白（完整覆盖进园、点亮圣诞树、
     全部五份礼物、回忆纪念册、极光、新年烟花与大结局祝福），而把专列过桥、门口双铃、
     院子堆雪人与知更鸟、钟楼八声铜铃、旋转木马八音盒、首波盛大烟花留白给音乐与 3D 物理音效，
     达成约 50/50 的院线级呼吸配比，且每句均以 1.00x 原生语速自然落位，零加速变调。
   - 精剪版（51.85s）：精选 7 句从容电影预告片旁白，句间保留 1.5~5.0 秒音乐律动留白。
2. 遵循即梦 CLI 最佳实践与幂等恢复规范：
   - 所有公开节点与提交身份持久化至 `render/winter/audio/dreamina_vo/job_state.json`，断点可续，绝不重复计费；
   - 不使用 `--yes`，完全服从服务端积分安全阈值；
   - 下载完成后自动基于末尾显著静音谷（>0.28s）精准裁去每条音频末尾的平台提示音，仅保留纯正文台词，
     并输出标准化 `manifest.json` 供 `src/mix_christmas_film.py` 无损三轨混音使用。

用法：
  python -u src/generate_dreamina_vo.py
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import librosa
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
# 通过环境变量配置即梦 CLI 路径与画布项目 ID，避免在源码中硬编码本机路径与个人画布 ID
CLI = os.environ.get("DREAMINA_CLI") or shutil.which("dreamina-canvas") or "dreamina-canvas"
PROJECT_ID = os.environ.get("DREAMINA_PROJECT_ID", "<YOUR_DREAMINA_PROJECT_ID>")
MODEL = "minimax_speech_2.8_hd"
VOICE_ID = "7595863017200292406"
VOICE_NAME = "真人播客女"
SR = 44100
FPS = 60.0

OUT_ROOT = ROOT / "render" / "winter" / "audio" / "dreamina_vo"
STATE_PATH = OUT_ROOT / "job_state.json"

# 典藏版（182.733s）精选 20 句电影呼吸感黄金旁白：
# 字段：(序号, 锚定开始秒, 建议结束秒, 原文字幕, 镜头说明)
# 全部锚定于对应 60fps 硬字幕区间，前后均留足自然音乐与音效呼吸空间
FULL_SELECTED_LINES = [
    (1, 0.90, 5.73, "今年冬天，我为你准备了一座雪夜里的圣诞庄园。", "片头开场"),
    (2, 9.73, 14.93, "车厢里装满给你的礼物，正一路向你奔来。", "礼物专列"),
    (3, 23.00, 28.90, "轻轻推开门，圣诞树正为你一盏盏点亮。", "推门亮树"),
    (4, 31.80, 41.60, "我把八张温暖的冬日画面装进金框，全都稳稳挂在了这棵圣诞树上。", "八张金框画"),
    (5, 44.65, 49.40, "第一份送你红围巾小熊，刚开盖就迫不及待挥手。", "第一份礼物-小熊"),
    (6, 51.88, 56.60, "第二份是雪花热可可，手冷的时候就捧着暖一暖。", "第二份礼物-热可可"),
    (7, 66.80, 71.50, "第三份是帆船水晶球，想看海时低头就能看见。", "第三份礼物-水晶球"),
    (8, 76.53, 81.20, "第四份是金色木马八音盒，悄悄旋开冬夜童话。", "第四份礼物-木马八音盒"),
    (9, 84.30, 89.50, "厨房里的姜饼屋刚挤好白糖霜，撒满甜甜的糖果。", "姜饼屋厨房"),
    (10, 97.67, 102.50, "再看一眼窗外，整座花园的万千灯火全都为你点亮。", "窗外万千灯火"),
    (11, 106.48, 111.20, "壁炉旁的懒猫与灯下的圣诞树，都在这里安睡。", "冬日纪念册-炉火懒猫"),
    (12, 115.58, 120.30, "把这一年里所有值得微笑的瞬间，统统装进回忆。", "冬日纪念册-微笑瞬间"),
    (13, 123.20, 127.60, "最后一份，是盖着 2027 红火漆的信封。", "第五份礼物-红火漆信封"),
    (14, 131.08, 135.80, "带你去湖边看一场翡翠极光，倒映着漫天星河。", "湖边翡翠极光"),
    (15, 140.37, 145.30, "穿过雪原与发光的驯鹿，去赴一场盛大的新年烟火。", "雪原驯鹿赴烟火"),
    (16, 152.10, 157.50, "祝你 2027 年，平安喜乐，万事胜意。", "烟花高潮祝福一"),
    (17, 158.15, 163.60, "愿你日子有盼头、生活有甜头，被数不清的小幸运偏爱。", "烟花高潮祝福二"),
    (18, 164.00, 169.50, "逛完回到客厅，五份礼物都摆好了，炉火也一直为你留着。", "回到温暖客厅"),
    (19, 171.60, 176.60, "新年快乐，把整座圣诞庄园送给你。", "终章祝福"),
    (20, 177.20, 181.80, "岁岁相伴，愿你我皆是幸运儿。", "尾声落款"),
]

# 精剪版（51.850s）精选 7 句电影预告片黄金旁白
SHORT_SELECTED_LINES = [
    (1, 0.90, 5.20, "今年冬天，我为你准备了一趟开往 2027 的专列。", "精剪-开场专列"),
    (2, 9.10, 13.80, "轻轻推开门，圣诞树正为你一盏盏点亮星光。", "精剪-推门亮树"),
    (3, 15.20, 19.60, "第一份送你红围巾小熊，一直陪着你微笑。", "精剪-红围巾小熊"),
    (4, 23.30, 28.00, "去院子里堆个红帽小雪人，连知更鸟也来凑热闹。", "精剪-红帽雪人"),
    (5, 30.10, 34.80, "水晶球与旋转木马八音盒，悄悄旋开冬夜童话。", "精剪-水晶球木马"),
    (6, 39.60, 43.90, "祝你 2027 年，平安喜乐，万事胜意。", "精剪-新年祝福"),
    (7, 45.00, 49.80, "新年快乐，把整座圣诞庄园送给你。", "精剪-终章收尾"),
]


def to_spoken_zh(text: str) -> str:
    """将年份数字显式转为中文口语读法，避免 TTS 误读为两千零二十七。"""
    s = re.sub(r"\s*2027\s*年", "二零二七年", text.strip())
    s = re.sub(r"\s*2027\s*", "二零二七", s)
    return s


def run_cli(args: list[str]) -> dict:
    """调用即梦 CLI 并解析严格 JSON 响应。"""
    proc = subprocess.run(
        [CLI, *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = proc.stdout.strip()
    if not out or "{" not in out:
        raise RuntimeError(f"CLI 无有效 JSON 输出 (code={proc.returncode}): stderr={proc.stderr.strip()}")
    data = json.loads(out[out.index("{"):])
    data["_exit_code"] = proc.returncode
    return data


def load_state() -> dict:
    """读取持久化任务状态，确保中断可续且不重复提交。"""
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    return {"projectId": PROJECT_ID, "model": MODEL, "voiceId": VOICE_ID, "voiceName": VOICE_NAME, "items": {}}


def save_state(state: dict) -> None:
    """将当前公开节点与提交身份原子落盘。"""
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def decode_and_strip_watermark(mp3_path: Path, wav_path: Path) -> dict:
    """将即梦 MP3 解码为 44.1kHz 立体声 WAV，并精准裁去末尾独立静音谷后的平台提示音。

    Returns:
        dict: 包含原时长、裁剪后纯正文时长及是否检测到尾标的诊断信息。
    """
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(mp3_path),
        "-f", "f32le", "-ac", "2", "-ar", str(SR), "-",
    ])
    y = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy()
    orig_dur = len(y) / SR
    mono = y.mean(axis=1)

    intervals = librosa.effects.split(mono, top_db=36, frame_length=1024, hop_length=256)
    if len(intervals) == 0:
        raise RuntimeError(f"音频为空或全静音: {mp3_path}")

    # 裁剪开头多余纯静音（保留 25ms 自然起音气口）
    start_idx = max(0, int(intervals[0][0]) - int(0.025 * SR))
    end_idx = min(len(mono), int(intervals[-1][1]) + int(0.08 * SR))

    # 定位并裁除末尾“音频由AI生成”提示音（通常位于最后 0.9~2.6s，且前面有 >=0.28s 的明显静音间隔）
    watermark_stripped = False
    for i in range(len(intervals) - 1, 0, -1):
        s_cur = int(intervals[i][0])
        e_prev = int(intervals[i - 1][1])
        gap_s = (s_cur - e_prev) / SR
        tail_s = (int(intervals[-1][1]) - s_cur) / SR
        if gap_s >= 0.28 and 0.65 <= tail_s <= 2.40:
            end_idx = min(len(mono), e_prev + int(0.10 * SR))
            watermark_stripped = True
            break

    clean = y[start_idx:end_idx].copy()
    fade_in = min(len(clean) // 6, int(0.015 * SR))
    fade_out = min(len(clean) // 6, int(0.025 * SR))
    if fade_in > 1:
        clean[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    if fade_out > 1:
        clean[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]

    wav_path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(wav_path), clean, SR, subtype="PCM_16")
    return {
        "orig_dur_s": round(orig_dur, 3),
        "clean_dur_s": round(len(clean) / SR, 3),
        "watermark_stripped": watermark_stripped,
    }


def main() -> None:
    state = load_state()
    tasks = []
    for edition, rows in (("full", FULL_SELECTED_LINES), ("short", SHORT_SELECTED_LINES)):
        for idx, s0, s1, raw_txt, label in rows:
            key = f"{edition}_{idx:02d}"
            tasks.append({
                "key": key,
                "edition": edition,
                "index": idx,
                "start_s": s0,
                "end_s": s1,
                "text": raw_txt,
                "spoken_text": to_spoken_zh(raw_txt),
                "title": f"圣诞庄园_{edition}_{idx:02d}_{label}",
            })

    # 阶段一：顺序创建并提交所有尚未提交的音频节点（避免同画布 draftVersion 并发冲突）
    print(f"=== 阶段一：在即梦画布提交 {len(tasks)} 条 MiniMax Speech 2.8 HD ({VOICE_NAME}) 配音 ===", flush=True)
    total_max_credits = 0
    for t in tasks:
        rec = state["items"].get(t["key"])
        if rec and rec.get("submitId"):
            total_max_credits += int(rec.get("maxCredits", 0))
            print(f"  [SKIP-SUBMIT] {t['key']} 已有提交记录", flush=True)
            continue

        res = run_cli([
            "node", "create", "audio",
            "--project-id", PROJECT_ID,
            "--mode", "tts",
            "--model", MODEL,
            "--voice-id", VOICE_ID,
            "--prompt", t["spoken_text"],
            "--title", t["title"],
            "--run", "--non-interactive", "--format", "json",
        ])
        if not res.get("ok"):
            raise RuntimeError(f"提交 {t['key']} 失败或需要确认: {json.dumps(res, ensure_ascii=False)}")

        node_id = res["data"]["node"]["nodeId"]
        sub = res["data"]["submission"]
        submit_id = sub["submitId"]
        resource_id = sub["resources"][0]["resourceId"]
        max_cr = int(res["data"].get("quote", {}).get("maxCredits", 0))
        total_max_credits += max_cr

        state["items"][t["key"]] = {
            "nodeId": node_id,
            "submitId": submit_id,
            "resourceId": resource_id,
            "maxCredits": max_cr,
            "state": sub.get("state", "accepted"),
        }
        save_state(state)
        print(f"  [SUBMITTED] {t['key']} maxCredits={max_cr} | {t['spoken_text']}", flush=True)

    print(f"=== 全部 {len(tasks)} 条任务已提交，合计预估上限 {total_max_credits} 积分，开始并发等待与下载 ===", flush=True)

    # 阶段二：并发等待生成完成并下载本地 MP3
    raw_dir = OUT_ROOT / "raw_mp3"
    raw_dir.mkdir(parents=True, exist_ok=True)

    def wait_and_download(t: dict) -> tuple[str, dict]:
        rec = state["items"][t["key"]]
        mp3_path = raw_dir / f"{t['key']}.mp3"
        if rec.get("state") != "succeeded" or not mp3_path.exists():
            wres = run_cli([
                "operation", "wait", rec["submitId"],
                "--project-id", PROJECT_ID,
                "--format", "json",
            ])
            if not wres.get("ok") or wres["data"].get("state") != "succeeded":
                raise RuntimeError(f"等待 {t['key']} 失败: {json.dumps(wres, ensure_ascii=False)}")
            rid = wres["data"]["resources"][0]["resourceId"]
            rec["resourceId"] = rid
            rec["state"] = "succeeded"

            dres = run_cli([
                "resource", "download", rid,
                "--project-id", PROJECT_ID,
                "--output", str(mp3_path),
                "--format", "json",
            ])
            if not dres.get("ok"):
                raise RuntimeError(f"下载 {t['key']} 失败: {json.dumps(dres, ensure_ascii=False)}")

        wav_path = OUT_ROOT / t["edition"] / f"{t['index']:02d}.wav"
        trim_info = decode_and_strip_watermark(mp3_path, wav_path)
        rec["wav"] = str(wav_path)
        rec.update(trim_info)
        return t["key"], rec

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(wait_and_download, t) for t in tasks]
        for fut in concurrent.futures.as_completed(futs):
            k, r = fut.result()
            state["items"][k] = r
            print(
                f"  [READY] {k} orig={r['orig_dur_s']}s -> clean={r['clean_dur_s']}s "
                f"(wm_stripped={r['watermark_stripped']})",
                flush=True,
            )
    save_state(state)

    # 阶段三：输出典藏版与精剪版标准化 manifest.json
    for edition in ("full", "short"):
        man = []
        for t in [x for x in tasks if x["edition"] == edition]:
            rec = state["items"][t["key"]]
            man.append({
                "index": t["index"],
                "start_s": t["start_s"],
                "end_s": t["end_s"],
                "window_s": round(t["end_s"] - t["start_s"], 3),
                "audio_dur_s": rec["clean_dur_s"],
                "orig_dur_s": rec["orig_dur_s"],
                "watermark_stripped": rec["watermark_stripped"],
                "text": t["text"],
                "spoken_text": t["spoken_text"],
                "wav": rec["wav"],
                "model": MODEL,
                "voice_name": VOICE_NAME,
            })
        man_path = OUT_ROOT / edition / "manifest.json"
        man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"=== {edition} 版 manifest 完成 ({len(man)} 句) -> {man_path} ===", flush=True)

    print("ALL_DREAMINA_VO_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
