"""正式序列补齐与重渲染调度脚本。

按既定顺序在单 GPU 环境下稳定串行渲染以下三个缺失或需升级的正式 1920×1080 序列：
1. raw/photos8_0180.png ~ raw/photos8_0335.png（新版无遮挡 2-3-3 八相框入厅完整 156 帧）
2. raw/companion8_0335.png 与 raw/companion_0335.png（八相框 + 红围巾小熊坐壁炉旁毯子）
3. raw/gift4_0000.png ~ raw/gift4_0107.png（第五份礼物：新年信封拆封与 2027 信纸升起完整 108 帧）
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
# 优先读取环境变量 BLENDER_BIN，其次自动从系统 PATH 查找 blender 可执行文件
BLENDER = Path(os.environ.get("BLENDER_BIN") or shutil.which("blender") or "blender")
RAW_DIR = ROOT / "raw"
LOG_DIR = ROOT / "render"
LOG_DIR.mkdir(exist_ok=True)


def run_blender(log_name: str, script: str, extra_args: list[str]) -> None:
    """调用无头 Blender 执行指定 Python 渲染脚本并实时写入日志。"""
    log_path = LOG_DIR / f"{log_name}.log"
    cmd = [
        str(BLENDER),
        "-b",
        "--factory-startup",
        "--disable-autoexec",
        "--python-exit-code",
        "1",
        "-P",
        str(ROOT / "src" / script),
        "--",
        *extra_args,
    ]
    print(f"[{time.strftime('%H:%M:%S')}] START {script} {' '.join(extra_args)}", flush=True)
    t0 = time.time()
    with log_path.open("a", encoding="utf8") as f:
        f.write(f"\n=== {time.strftime('%F %T')} {script} {' '.join(extra_args)} ===\n")
        f.flush()
        res = subprocess.run(cmd, cwd=str(ROOT), stdout=f, stderr=subprocess.STDOUT)
        f.write(f"=== {time.strftime('%F %T')} Exit {res.returncode} ({time.time()-t0:.1f}s) ===\n")
    if res.returncode != 0:
        raise SystemExit(f"Blender task failed ({script}): exit code {res.returncode}, check {log_path}")
    print(f"[{time.strftime('%H:%M:%S')}] DONE {script} in {time.time()-t0:.1f}s", flush=True)


def main() -> None:
    """清理旧版重叠 photos8 帧并依次完成全部正式渲染任务。"""
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"

    if mode in ("all", "photos8"):
        # 若带有 --clean 标记则先清除旧版有遮挡的 photos8 帧，防止 resume 误跳过
        if "--clean" in sys.argv:
            removed = 0
            for p in RAW_DIR.glob("photos8_*.png"):
                p.unlink()
                removed += 1
            print(f"Cleaned {removed} old photos8 frames.", flush=True)
        run_blender("photos8_v2", "entry.py", ["photos8", "180:336", "1920", "24", "raw", "resume"])

    if mode in ("all", "companion8"):
        c8 = RAW_DIR / "companion8_0335.png"
        if "--clean" in sys.argv and c8.exists():
            c8.unlink()
        run_blender("companion8_v2", "entry.py", ["companion8", "335", "1920", "32", "raw", "seated"])
        if c8.exists():
            # 同步更新 companion_0335.png，确保所有旧路径引用也升级为无遮挡八相框版
            shutil.copy2(c8, RAW_DIR / "companion_0335.png")
            print("Synced raw/companion8_0335.png -> raw/companion_0335.png", flush=True)

    if mode in ("all", "gift4"):
        run_blender("gift4_v2", "surprise.py", ["gift4", "0:108", "1920", "24", "4", "raw", "resume"])

    if mode in ("all", "fireworks3d"):
        run_blender("fireworks3d", "fireworks3d.py", ["fireworks3d", "0:120", "1920", "20", "raw", "resume"])

    print("ALL RENDER TASKS COMPLETED!", flush=True)


if __name__ == "__main__":
    main()
