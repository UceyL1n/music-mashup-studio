<div align="center">

<img src="./docs/assets/cover.jpg" alt="Antigravity Music Mashup Studio 封面" width="340" />

# Music Mashup Studio — AI Agent 音乐混音制作技能

**面向 AI 编程智能体的确定性、母带级音乐 Mashup 与 DJ Extended Mix 全流程制作规范与工具套件。**

[![License: MIT](https://img.shields.io/badge/License-MIT-22d3ee.svg)](./LICENSE)
[![Release](https://img.shields.io/badge/Release-v1.1.0-38bdf8.svg)](./CHANGELOG.md)
[![Skill Version](https://img.shields.io/badge/Skill-v1.2%20Portable-818cf8.svg)](./skills/music-mashup-studio/SKILL.md)
[![网易云音乐播客](https://img.shields.io/badge/网易云播客-全集%207%2F7%20完整可听-e60026.svg)](https://music.163.com/djradio?id=1606729994)
[![SoundCloud 作品集](https://img.shields.io/badge/SoundCloud-进化史%20EP%20(4%2F7%20可试听)-ff5500.svg)](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%20--%203.12-34d399.svg)](#2-本地音频工具链配置)

[English](./README.md) | **简体中文**

</div>

---

## 为什么做这个 Skill？

目前大多数 AI 音乐工具要么是不可控的端到端黑盒生成（连一个抢拍的人声字头都无法微调），要么让通用 Coding Agent 凭直觉瞎写几行 `ffmpeg` 脚本——结果往往充斥着人声串音、变调尖锐/闷糊、强行拼接的“串烧割裂感”、削波爆音以及突兀的 Intro/Outro 断层。

**`music-mashup-studio`** 将任意支持 Skill 的 AI Agent（Antigravity、Claude Code、Cursor、Codex 等）转变为一名严守纪律、具备听感自检闭环的 **EDM / Pop Mashup 与 DJ Extended Mix 制作人**，且 **100% 运行在你的本地 GPU/CPU 上**：

- **零黑盒音频生成模型** — 每一个分轨、小节锚点、共振峰保护移调、Mid/Side 人声空腔雕刻与真峰值天花板，均由确定性、可追溯、可微调的 Python + DSP 代码完成。
- **历经六大渐进关卡的真实耳朵淬炼** — [`SKILL.md`](./skills/music-mashup-studio/SKILL.md) 中的每一条铁律与避坑条款，都诞生于真实人类听感反馈：从 Progressive House 复刻、跨语种华语摇滚混编、噪杂现场 Bootleg 还原，到未发布 DJ-Set ID 剥离加长与双 ID 男女对唱原创 Mashup。
- **开箱即用的跨平台实战脚本** — 附带 5 个通用 Python 工程脚本（`scripts/`），覆盖环境自检、FP32 神经网络分轨与最小二乘逆增益校准、12 半音逐小节色度移调扫描、零相位母带级 DSP 工具库以及 EBU R128 硬指标 QA 门禁。

---

## 适用场景

当你希望像专业制作人一样对真实录音做**确定性、可复现、可逐小节精调**的混音控制（而非抽卡式的黑盒 AI 生成）时，`music-mashup-studio` 最能发挥威力：

- **可直接上台打碟的原创 Mashup 与跨曲风混编** — 将人声与伴奏跨越 EDM、Pop、摇滚乃至跨语种融为一体（例如 Progressive House × 华语摇滚），自动补全递进式 16 小节 DJ Extended Intro & Outro，彻底告别生硬的“歌单串烧感”。
- **音乐节现场与年度混音集（EOYM）名场面高清复刻** — 针对仅在 DJ 现场或噪杂录像中听过的未发行神级 Mashup，寻找高带宽母带音源并以 `48 kHz / 24-bit` 录音室级精度还原编排与鲜活气口。
- **DJ-Set 未发布 ID 剥离与可接歌加长版制作** — 从连续混音集中提取未发布 ID，拉直现场 DJ 调速斜坡（`--timemap`），用 Drop 2 同源真实鼓组彻底消除 Outro 串歌，产出可直接接入 DJ Set 的平滑加长版。
- **双主唱男女对唱与管弦乐桥接高阶编排** — 通过 12 半音逐小节色度扫描锁定双向最小对称移调（如 `-2 / +2 st`），结合共振峰保护（`-3 -F --pitch-hq`）、过渡段中频动态让位与歌词完整性收尾，打造层次分明的高级听感。
- **混音成品声学“急诊”与母带级精修** — 对已有 Mashup 或 Edit 进行量化门禁 + 实耳双重排查，精准揪出隐蔽人声串音、半小节错拍、Drop 尾音循环炸响、变调刺耳或 MP3 真峰值过载，并用确定性 DSP 代码外科手术式修复。
- **曲库和声速配与自动化创作流** — 批量解析多种音视频格式（`.wav/.mp3/.m4a/.aac/.webm`、`65–180 BPM`、低音根音加权大小调与分段和弦、局部飘速检测），高效发掘高化学反应选曲组合，或接入定时自动化实现每日 Mashup 生产。

---

## 试听：六大关卡进化作品集（网易云音乐播客 / SoundCloud）

用耳朵见证 AI 如何从“基础本地剪辑”（Level 1）一步步进化为“拆解 DJ 现场两首未发布 ID 并编排和声级双 ID 男女对唱 Mashup”（Level 6）：

> - **网易云音乐播客（全集 7/7 完整可播）**：[**Antigravity Music Mashup Studio — Level 1–6 完整作品集**](https://music.163.com/djradio?id=1606729994) — *包含从 `Level 1` 到 `Level 6` 的全部 7 首实测成品，均可直接在线播放。*
> - **SoundCloud 国际试听（4/7 公开试听）**：[**Antigravity Music Mashup Studio — Evolution (Levels 1–6)**](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) — *其中 `Level 2B`、`Level 4`、`Level 5`、`Level 6` 可公开试听；早期 3 首商业厂牌复刻曲目（`Level 1`、`Level 2A`、`Level 3`）在 SoundCloud 触发了自动音频指纹（Atlantic、Spinnin' Records、RBMG/Def Jam），完整版请前往上方网易云音乐播客收听。*

<div align="center">
  <img src="./docs/assets/evolution_metrics.png" alt="Level 6 真实声学工程指标实测图" width="100%" />
</div>

### 六大进化关卡总览

| 关卡 | 挑战命题 | 核心工程与音乐审美突破 | 试听直达 |
|---|---|---|---|
| **Level 1** | 给定原曲基础复刻 | 搭建本地 FP32 `BS-Roformer-1297` 分轨与精确最小二乘逆增益校准流程 | [网易云](https://music.163.com/djradio?id=1606729994) |
| **Level 2A** | 无素材自寻音源复刻（微调速） | 确立 **“禁止无意人声叠唱”** 与 **“完整 DJ Extended Intro/Outro”** 两大长期铁律 | [网易云](https://music.163.com/djradio?id=1606729994) |
| **Level 2B** | 跨速跨调高难复刻 | 揪出 Rubber Band `-q` 导致的发虚水声，确立 **`-3 -F --pitch-hq --centre-focus`** 黄金参数 | [网易云](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |
| **Level 3** | 噪杂现场录像 Bootleg 复刻 | 克服现场底噪，保留灵动人声叹词与气口，确立“禁止 Outro 末尾突兀惊吓人声”规范 | [网易云](https://music.163.com/djradio?id=1606729994) |
| **Level 4** | 零参考跨语种/跨曲风命题创作 | 确立 **“一首歌整体感”**、**“纯净单基底 Drop”**；放弃过度 `deverb`，用分段 **FFmpeg WSOLA `atempo`** 挽救真人乐队变速漂移人声 | [网易云](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |
| **Level 5** | 开放式未发布 DJ-Set ID 创作 | 彻底根治 **Drop 尾音爆炸小节循环重音**，建立 `< 5 ms` 真 Beat 1 对拍与递进式 DJ Intro | [网易云](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |
| **Level 6** | 双 ID 男女对唱原创 Mashup | 剥离 DJ-Set 两首未发布 ID，完成 **12 半音逐小节色度扫描 (`d=+4 → -2/+2 st`)**、精确四频段无缝过渡、管弦过渡段中频动态让位、用 Drop 2 自身真实鼓组消除串歌及严格踩拍氛围回声淡出 | [网易云](https://music.163.com/djradio?id=1606729994) · [SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution) |

查看每一关的详细听感痛点、声学定位过程与改版前后实测数据：**[docs/evolution-showcase.zh-CN.md](./docs/evolution-showcase.zh-CN.md)**（[English Version](./docs/evolution-showcase.md)）。

---

## 核心设计理念

### 四条不可违背的长期制作铁律
1. **完整、丰富、可供 DJ 接歌的 Extended Intro & Outro** — 绝不直接交付被切秃的电台版或混音集残段。渐进式构筑 16 小节 Intro；独听排查 DJ-Set Post-Drop 是否已提前串入下一首歌；优先从已去人声的 Drop 2 自身剥离真实鼓组构造 100% 音色同源的 Outro；绝不循环 Drop 末尾的 Crash 爆发小节；绝不在 Outro 末尾稀疏鼓点上放置突兀人声或孤立音效。
2. **严禁无意人声叠唱（附歌词完整性例外）** — 硬控双人声意外重叠 `0.0 ms`（`>-28 dB`），但允许真正提升听感的男女对唱呼应，以及 **1–2 个词的自然收尾**（`~0.5–0.9s`），绝不为了机械追求零重叠而将整句歌词拦腰斩断。
3. **一首歌的整体审美凝聚力与人声鲜活度** — Mashup 听起来必须像“一首浑然天成的新编作品”，绝不能像硬切拼接的“DJ 串烧”。在不破坏节拍的前提下，尽可能保留富有感染力的原唱气口、呐喊与 Rap 段落。
4. **纯净单基底 Drop** — Drop 段落只以**一首曲子**作为主伴奏基底，绝不让两首歌的主旋律合成器/吉他 Solo 在中频打架；把第二首歌的特色乐器（原声吉他、管弦弦乐、钢琴）留给 Intro、Breakdown、Build-Up 与 Outro 制造惊艳反差。

### 七阶段标准生产流水线
```text
Phase 1: 音源体检与频宽审计（-55 dB 真带宽、立体声 S/M、原曲盲听）
   │
Phase 2: 声学节拍与 12 半音色度扫描（线性回归真 BPM + 对称 ±st 和声锁定）
   │
Phase 3: 候选调性与微移位 A/B 盲听（15–20 秒小样实耳定夺）
   │
Phase 4: 本地 GPU 分轨与分场景引擎拉伸（FP32 BS-Roformer + WSOLA / R3 -F / --window-long）
   │
Phase 5: 克制发烧混音、过渡段动态余量控制与 Mid/Side 人声空腔雕刻
   │
Phase 6: 极低频单声道 + 软削波 + 4x 真峰值限制母带（WAV 与 MP3 均 <= -0.50 dBTP）
   │
Phase 7: 量化 QA 硬门禁 + 全曲重叠分段真实耳检（全绿方可交付）
```

---

## 快速上手

### 1. 将本 Skill 安装到你的 AI Agent

克隆本仓库，并将 `skills/music-mashup-studio/` 目录放入对应智能体的 Skills 路径：

```bash
git clone https://github.com/UceyL1n/music-mashup-studio.git
```

| 智能体 / IDE | 全局安装路径 | 项目级安装路径 |
|---|---|---|
| **Antigravity** | `~/.gemini/config/skills/music-mashup-studio/` | `.agents/skills/music-mashup-studio/` |
| **Claude Code** | `~/.claude/skills/music-mashup-studio/` | `.claude/skills/music-mashup-studio/` |
| **Cursor / Codex / 通用 Skills** | `~/.agents/skills/music-mashup-studio/` | `.agents/skills/music-mashup-studio/` |

*（Windows 用户使用 Antigravity 时，直接把 `skills\music-mashup-studio` 文件夹复制到 `C:\Users\<你的用户名>\.gemini\config\skills\music-mashup-studio` 即可自动识别。）*

### 2. 本地音频工具链配置

创建独立的 Python 3.10–3.12 虚拟环境并安装核心依赖：

```bash
python -m venv .venv-audio
# Windows PowerShell 激活：.\.venv-audio\Scripts\Activate.ps1
# macOS / Linux 激活：     source .venv-audio/bin/activate

# 1) 按你的硬件安装 PyTorch（NVIDIA CUDA / Apple MPS / CPU）
#    请前往 https://pytorch.org/get-started/locally/ 获取对应 CUDA 版本的安装命令
pip install torch torchaudio

# 2) 安装核心 DSP 与分轨依赖
pip install -r requirements.txt
# （NVIDIA 显卡用户可额外执行 `pip install "audio-separator[gpu]"` 以启用 ONNX GPU 加速）
```

安装必备命令行工具（`ffmpeg` 用于 WSOLA `atempo` / EBU R128 响度质检 / MP3 导出，`rubberband-r3` 用于 v4 R3 Finer 高精度变速变调，`yt-dlp` 为可选）：

| 操作系统 | 安装命令 / 官方获取方式 |
|---|---|
| **macOS (Homebrew)** | `brew install ffmpeg rubberband` *（可选：`brew install yt-dlp`）* |
| **Ubuntu / Debian** | `sudo apt update && sudo apt install -y ffmpeg rubberband-cli` *（可选：`pip install yt-dlp`）* |
| **Windows** | `winget install Gyan.FFmpeg` *（可选：`winget install yt-dlp.yt-dlp`）* <br> **`rubberband-r3`**：前往 [Breakfast Quay Rubber Band 官网](https://breakfastquay.com/rubberband/) 下载 Windows 预编译 zip，解压其中的 `rubberband-r3.exe`（及随附 DLL）到 `.venv-audio\Scripts\` 或系统 `PATH`（或通过 `$env:RUBBERBAND_BIN` 指定）。*（如果你电脑已安装 UVR5，也可直接复用其自带的 `rubberband` 可执行文件。）* |

> **AI 分轨模型首次自动下载说明**：本仓库不包含体积庞大的模型权重文件。首次运行 `separate_stems.py` 时（需能正常访问 GitHub Releases / Hugging Face），`audio-separator` 会自动下载并缓存 `model_bs_roformer_ep_317_sdr_12.9755.ckpt` 与 `htdemucs_ft.yaml`（约 2–4 GB）至 `~/.audio-separator-models`（或自定义的 `MASHUP_MODELS_DIR`），后续永久离线复用。

可选环境变量覆盖（跨平台零硬编码）：
```bash
# macOS / Linux (bash / zsh)
export MASHUP_MODELS_DIR="/path/to/audio-models"   # 模型缓存目录，默认 ~/.audio-separator-models
export FFMPEG_BIN="/path/to/ffmpeg"                # 未设置时自动从 PATH 查找
export RUBBERBAND_BIN="/path/to/rubberband-r3"     # 未设置时自动从 PATH 查找
```
```powershell
# Windows PowerShell
$env:MASHUP_MODELS_DIR = "D:\audio-models"
$env:FFMPEG_BIN        = "C:\path\to\ffmpeg.exe"
$env:RUBBERBAND_BIN    = "C:\path\to\rubberband-r3.exe"
```

运行环境自检脚本验证就绪状态：
```bash
python skills/music-mashup-studio/scripts/check_env.py
```

---

## 附带通用工程脚本一览

所有脚本均位于 [`skills/music-mashup-studio/scripts/`](./skills/music-mashup-studio/scripts/)，既可由 AI Agent 全自动调用，也可手动在命令行执行：

| 脚本 | 核心能力 | 命令示例（仓库根目录执行） |
|---|---|---|
| [`check_env.py`](./skills/music-mashup-studio/scripts/check_env.py) | 自动探测 Python、PyTorch 硬件后端（CUDA/MPS/CPU）、依赖库、`ffmpeg`、`rubberband-r3` 与已缓存 AI 模型（支持 `--json`） | `python skills/music-mashup-studio/scripts/check_env.py --models-dir ./models` |
| [`separate_stems.py`](./skills/music-mashup-studio/scripts/separate_stems.py) | 全 FP32 精度 `BS-Roformer-1297`（`overlap=8`）人声/伴奏分离 + 最小二乘精确逆增益校准（`residual <= -28 dB`），可选 `--four-stem` 仅对纯伴奏跑 `HTDemucs-FT` 四轨分离 | `python skills/music-mashup-studio/scripts/separate_stems.py raw.wav --out-dir ./stems --tag track_a --four-stem` |
| [`analyze_mashup_pair.py`](./skills/music-mashup-studio/scripts/analyze_mashup_pair.py) | **v1.1.0**：全格式直读（支持 `.m4a`/`.aac`/`.webm` 自动 FFmpeg 管道解码）、`65–180 BPM` 底鼓/谱通量双模式测速与 16 小节滑窗飘速告警、低音根音加权大小调区分 + 分段和弦映射，以及 12 半音对称 `±st` 移调扫描 | `python skills/music-mashup-studio/scripts/analyze_mashup_pair.py track_a.wav track_b.wav` |
| [`dsp_utils.py`](./skills/music-mashup-studio/scripts/dsp_utils.py) | 可导入 48 kHz 母带级 DSP 工具箱：`place_seg`、`split_4band`、`morph_lpf_sweep`、`wash_out_tail`、`synth_dj_drums`、`carve_mid_side_pocket`、`apply_ducked_plate_reverb`、`add_atmospheric_echo_loop`、`mono_sub`、`soft_clip`、`true_peak_limiter`、`export_mp3_with_headroom` | `PYTHONPATH=skills/music-mashup-studio/scripts python -c "import dsp_utils"` *（或先 `sys.path.insert(0, "skills/music-mashup-studio/scripts")`）* |
| [`qa_audit.py`](./skills/music-mashup-studio/scripts/qa_audit.py) | 交付前量化 QA 硬门禁：EBU R128 LUFS / LRA / 精确 4x 真峰值（`<= -0.50 dBTP`）、`0` 削波采样、`corrLR`、`S/M`、`-55 dB` 真带宽、五频段能量、15 秒分段响度、可选双人声重叠门禁（`--vox-a`/`--vox-b`）及 Beat 2&4 拍手校检（`--bpm`） | `python skills/music-mashup-studio/scripts/qa_audit.py final_master.wav --max-tp -0.50 --vox-a voxA.wav --vox-b voxB.wav --bpm 128` |

### 可选协同生态 Skill（优雅降级）
本 Skill **100% 独立可用**；如果你同时安装了以下开源 Skill，可自动形成协同增强：
- `camelot-wheel` — 快速 Camelot / Open Key 调性换算与 DJ Set 和声排歌
- `sound-design` — 按调性程序化合成过渡 FX（Riser、Reverse Swoosh、Swell）
- `audio-mixing-mastering` — 广播与各流媒体平台精细响度规范参考

---

## 仓库目录结构

```text
music-mashup-studio/
├── README.md                                        # 英文主文档
├── README.zh-CN.md                                  # 简体中文完整文档（当前文件）
├── CHANGELOG.md                                     # 版本更新日志（v1.0.0 → v1.1.0）
├── LICENSE                                          # MIT 开源协议
├── requirements.txt                                 # 核心 Python DSP 与分轨依赖清单
├── .gitignore                                       # 严格屏蔽所有音频与模型权重文件
├── docs/
│   ├── evolution-showcase.md                        # Level 1 → Level 6 六大关卡进化纪实（英文）
│   ├── evolution-showcase.zh-CN.md                  # Level 1 → Level 6 六大关卡进化纪实（简体中文）
│   └── assets/
│       ├── cover.jpg                                # 进化作品集 EP 封面
│       └── evolution_metrics.png                    # Level 6 真实声学工程指标实测图
└── skills/
    └── music-mashup-studio/
        ├── SKILL.md                                 # 核心 Agent Skill 规范（v1.2 便携版）
        ├── references/
        │   └── dsp-and-troubleshooting.md           # 深度 DSP 算法、CLI 参数与声学排错手册
        └── scripts/
            ├── check_env.py
            ├── separate_stems.py
            ├── analyze_mashup_pair.py
            ├── dsp_utils.py
            └── qa_audit.py
```

---

## 局限性与已知边界

尽管 `music-mashup-studio` 能消灭 AI 辅助混音中绝大多数工程级低级失误，但它在艺术感知、技术物理上限与运行形态上仍有明确边界：

- **对中英文歌词意境与情绪弧线的自发共鸣仍有局限**：当今前沿多模态大模型已能相当精准地听懂节拍、和声兼容度、频段平衡与音色质感，但对中英文歌词背后的诗意意境、文化记忆以及微妙的情绪起伏，仍缺乏真正发自内心的自发共鸣——为什么两首歌的歌词值得跨越曲风隔空呼应、哪一秒的克制留白比满编合成器更击中人心，依然主要源于人类的音乐直觉。
- **“人类耳朵在环”的审美把关依然不可替代**：量化门禁（`qa_audit.py`、色度扫描、`< 5 ms` 节拍锁死）只能兜住工程底线，无法替代高阶音乐品鉴——一首 Mashup 究竟像“浑然天成的新歌”还是“生硬拼接的串烧”、过渡段是否喧宾夺主、某句一两个词的人声交叠是否自然动人，依然依赖人类审美与多轮听感反馈。此外，Phase 7 的自动实耳审计要求宿主机 AI 智能体具备原生音频理解能力；在纯文本 Agent 环境下，模型只能跑完量化门禁，需将约 55 秒的分段试听切片交由人类耳朵终审。
- **编曲模板偏重 4/4 拍电子舞曲与流行结构**：尽管 `analyze_mashup_pair.py` v1.1.0 已扩展至 `65–180 BPM` 双模式测速（兼容无底鼓钢琴、摇滚、Trap、DnB）并支持局部飘速检测，但 16 小节 DJ Intro/Outro 范式、Beat 2 & 4 拍手校验与手搓俱乐部鼓组仍主要面向 **4/4 拍 EDM / Pop / House** 编排。面对奇数拍（`3/4`、`5/4`、`7/8`）、大幅自由速度（Rubato）的原声/古典演奏、强摇摆爵士或曲中变拍作品，仍需人工拆段微调。
- **神经网络分轨与时频拉伸存在物理上限**：即便是全 FP32 精度的 `BS-Roformer-1297` 与 `HTDemucs-FT`，在面对极度过压砖墙母带、密集失真吉他与人声频段严重重叠或噪杂现场直录时，仍可能残留轻微串音或混响拖尾；同理，一旦移调幅度超过 **`±3–4 半音`** 或变速超过 **`±12–15%`**，即便启用 Rubber Band R3 Finer（`-F --pitch-hq`）或 FFmpeg WSOLA，人声质感与鼓点瞬态仍会出现不可避免的劣化。
- **离线确定性代码渲染（而非实时 DAW / 打碟机）**：`dsp_utils.py` 是一套纯离线 **`48 kHz` 立体声 `float32`** Python 渲染管线，不支持加载商业 VST/AU 插件、不提供交互式 DAW 图形轨道界面，也不能用于现场实时打碟。
- **本地算力门槛与“音源决定上限”**：全 FP32 分轨在 NVIDIA CUDA 显卡或 Apple Silicon MPS 上仅需数十秒，但在纯 CPU 电脑上单曲耗时可达 10–30 分钟以上，且需约 2–4 GB 硬盘存放模型权重并配置 `ffmpeg` / `rubberband-r3`。成品上限同样受制于原始音源品质——高频截断（`~15–16 kHz`）的压缩音源或过渡交叠过深的 DJ-Set 切片，无法凭空无损还原为录音室分轨。

---

## 版权声明与适用边界

- **零版权音频与模型权重分发**：本仓库**仅包含** Skill 规范文档、无版权可视化图表与开源 DSP 辅助脚本，绝不包含任何商业歌曲音频、分轨素材或神经网络权重文件。
- **使用说明**：本项目面向个人 DJ 混音练习、音频信号处理教学研究，以及对你拥有合法授权的音源进行的二次创作。如公开发布衍生混音作品，请自觉遵守各音乐平台版权规则。

## 开源协议

基于 [MIT License](./LICENSE) 开源 — Copyright (c) 2026 UceyL1n。

---

## 致谢

- 衷心感谢来自 **SJTU-SAI** 的**王彦哲**同学，在迭代过程中提供了关键且深刻的 **Aesthetic Appreciation**（音乐审美洞见），极大地推动了模型混音审美与本 Skill 工作流的持续进化。
- 衷心感谢音乐制作人 **Falling_Starr**——其创作的 *2026 End of The Year Mix (EOYM)* 启发了我关于“当今前沿多模态模型如何深度处理、乃至在一定程度上真正‘品鉴’音乐”的探索；同时，他也提供了诸多极具审美水准的 Mashup 范本作为宝贵的对照参考（音乐人主页：[网易云音乐 · Falling_Starr](https://music.163.com/#/user/home?id=3390550483)）。
