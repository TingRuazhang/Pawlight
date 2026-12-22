# Pawlight · 圣诞庄园

> 全程序化 Blender 3D 渲染 × ModernGL 原生 60fps 光学合成 × A 大调物理音效引擎 × 交互式冬夜庄园网页体验

[![License: MIT](https://img.shields.io/badge/License-MIT-brightgreen.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg)](requirements.txt)
[![Blender 5.x](https://img.shields.io/badge/Blender-5.x-orange.svg)](https://www.blender.org/)
[![60fps 1080p](https://img.shields.io/badge/Output-1920x1080%2060fps-red.svg)](#核心渲染与合成流程)

**Pawlight（圣诞庄园）** 是一个完全由代码驱动的 3D 圣诞冬夜动画短片与互动网页工程。从雪夜城堡、蒸汽专列、红围巾小熊、姜饼屋厨房、手工精装翻页相册、极光冰湖、漫天 3D 烟花到 2027 玻璃水晶球，全部几何建模、材质灯光、镜头运镜、实时光学粒子、书法字幕排版以及物理拟音混音均由 Python、GLSL 与 JavaScript 程序化生成。

---

## 剧照预览

| 雪夜城堡与 2027 漫天烟花 | 红围巾小熊礼物盒 |
| :---: | :---: |
| ![雪夜城堡烟花](docs/previews/hero_fireworks.jpg) | ![红围巾小熊](docs/previews/bear_gift.jpg) |

| 雪人庭院与红胸知更鸟 | 糖霜姜饼屋与姜饼小人 |
| :---: | :---: |
| ![堆雪人与知更鸟](docs/previews/snowman_robin.jpg) | ![姜饼屋](docs/previews/gingerbread.jpg) |

| 手工精装冬日纪念册翻页 | 片尾 2027 玻璃水晶球 |
| :---: | :---: |
| ![冬日纪念册](docs/previews/album_book.jpg) | ![2027 玻璃水晶球](docs/previews/snowglobe_2027.jpg) |

---

## 核心技术亮点

- **全程序化 Blender Cycles 3D 资产与镜头**：无需手工拖拽 `.blend` 工程文件，通过 `src/snow_*.py`、`src/winter_*.py`、`src/bears.py`、`src/gifts.py`、`src/hall.py`、`src/manor.py` 等脚本程序化构建整座圣诞庄园、室内暖木大厅、五份可拆封礼物与四季照片墙，并支持 GPU 批量分镜渲染。
- **ModernGL 原生 1080p / 60fps 光学合成与书法排版**：`src/winter_gl.py` 与 `src/winter_edit.py` 在 GPU 上实时完成多级光晕（Bloom）提取、动态降雪与热可可蒸汽粒子、烟花星轨粒子（由 `src/sky_stream.cjs` 序列化生成）以及 3 倍超采样抗锯齿中文书法字幕合成，直出 NVIDIA `h264_nvenc`（或软件编码）恒定 60 帧成片，并同步生成标准 `.srt` 外挂字幕。
- **60fps 双向光流翻书提速**：支持基于 `cv2.DISOpticalFlow` 双向对称光流重定时，在不重渲 Blender 的前提下将慢速 3D 翻页动画丝滑提速至 `0.64s/页` 且保持文字锐利无重影。
- **调性契合的物理拟音与母带混音引擎**：`src/sound_design.py` 纯代码用 DSP 物理泛音与立体声卷积混响合成 A 大调《一闪一闪亮晶晶》（星愿钟楼教堂黄铜编钟、木马八音盒与片尾水晶球余韵）、林间红胸知更鸟、门廊黄铜双铃与圣诞小金铃、132 BPM 蒸汽列车，并结合音乐响度包络做人声频段避让与 `-1.1 dBTP` 真峰值母带保护，全程通过 `ffmpeg -c:v copy` 无损合流。
- **离线互动庄园网页端**：`web/` 提供可交互的冬夜庄园浏览器体验，包含手工翻页相册、手写圣诞祝福信笺（`web/winter/art/letter2027.png`）、交互式编钟与粒子烟花前端逻辑。

---

## 目录结构

```text
Pawlight/
├── src/                      # 核心源码（Blender 3D 建模/渲染、ModernGL 合成、物理音频引擎）
│   ├── winter_score.py       # 帧级剪辑时间轴、逐镜贴画字幕与 .srt 导出
│   ├── winter_footage.py     # 帧序列读取、降雪/蒸汽/星轨天气系统与镜头衔接
│   ├── winter_gl.py          # ModernGL 光学后处理、Bloom 与 3x 超采样书法字幕
│   ├── winter_edit.py        # 1080p60 成品视频合成主入口
│   ├── sound_design.py       # A 大调《一闪一闪亮晶晶》等极简物理音效合成与无损合流
│   ├── sky_stream.cjs        # Node.js 烟花与星群粒子实时序列化引擎
│   ├── bears.py / gifts.py   # 红围巾小熊与五份礼盒 3D 程序化模型与动画
│   ├── snow_*.py             # 庄园各大场景独立 Blender 渲染模块（相册/钟楼/厨房/极光湖/水晶球等）
│   └── *.ps1                 # Windows 批量分镜渲染调度脚本（通过环境变量 BLENDER_BIN 配置路径）
├── web/                      # 离线交互网页版源码（HTML / CSS / JS / SVG / 字体子集与贴图）
├── assets/                   # 开源轻量化基础资产（CC0 几何基底、祝福信文稿与冬日插画）
├── audio/                    # 节拍数据（rhythm.npz）；商用背景音乐需用户自行准备
├── docs/previews/            # README 展示剧照
├── requirements.txt          # Python 合成与音频处理依赖
├── LICENSE                   # MIT 开源许可证
└── README.md                 # 项目文档
```

---

## 环境准备

1. **基础工具**：
   - [Python 3.10+](https://www.python.org/)
   - [Blender 5.x](https://www.blender.org/)（用于从零渲染 3D 序列；建议配置支持 CUDA/OptiX 的 NVIDIA 显卡）
   - [FFmpeg](https://ffmpeg.org/)（需加入系统 `PATH`，用于视频编码与音轨无损合流）
   - [Node.js 18+](https://nodejs.org/)（用于运行 `src/sky_stream.cjs` 生成烟花粒子流）

2. **安装 Python 依赖**：
   ```bash
   pip install -r requirements.txt
   ```

3. **配置 Blender 路径（如需重新渲染 3D 场景）**：
   ```powershell
   # Windows PowerShell 示例（macOS/Linux 可使用 export BLENDER_BIN=/path/to/blender）
   $env:BLENDER_BIN = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
   ```

4. **自行准备背景音乐（重要版权说明）**：
   > 本开源仓库**不包含**任何受版权保护的商业音乐文件，也**不包含**渲染生成的中间帧缓存（约 70 GB）及成品 MP4 视频。
   
   如需复现完整配乐合成与混音，请自行准备合法授权的背景音乐文件（如 `44.1kHz` 立体声音频），放置于：
   - `audio/star.m4a`（主合成脚本读取）
   - `render/winter/audio/full_clean_bgm.wav`（`src/sound_design.py` 混音输入，可用 `ffmpeg -i audio/star.m4a -ar 44100 -ac 2 render/winter/audio/full_clean_bgm.wav` 生成）

---

## 核心渲染与合成流程

```bash
# 1. （可选）按模块使用 Blender 渲染 3D 原始序列到 render/winter/
#    详见 src/render_director.ps1、src/winter_extra.ps1 与 src/winter_movies.ps1

# 2. 导出 1080p / 60fps 精剪版或典藏版成品视频（并同步输出 dist/字幕/*.srt）
python src/winter_edit.py short
python src/winter_edit.py full

# 3. 合成 A 大调《一闪一闪亮晶晶》等极简物理音效，并以 -c:v copy 零损耗合流到成品 MP4
python src/sound_design.py
```

---

## 许可证与第三方致谢

- 本项目源代码采用 **[MIT License](LICENSE)** 开源，欢迎自由学习、二次创作与交流。
- `assets/geometry/` 中的基础人体网格资产遵循 **CC0 1.0 Universal** 公共领域协议，详见 [assets/geometry/LICENSE.ASSETS.md](assets/geometry/LICENSE.ASSETS.md)。
- `web/winter/art/estate.woff2` 为 Noto Serif SC 的轻量化字体子集，遵循 **SIL Open Font License 1.1**，详见 [web/winter/art/OFL.txt](web/winter/art/OFL.txt)。
- 视频合成中若使用商业音乐或第三方字体，请遵守对应版权方的授权条款。
