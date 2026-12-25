# 六大关卡进化纪实 — 从基础本地拼接到双 ID 男女对唱 Mashup（Level 1 → Level 6）

[English](./evolution-showcase.md) | **简体中文**

本文完整记录了用于打磨、听审与极限压测 **`music-mashup-studio` (v1.2)** 的六大渐进式真实混音关卡。[`SKILL.md`](../skills/music-mashup-studio/SKILL.md) 与 [`dsp-and-troubleshooting.md`](../skills/music-mashup-studio/references/dsp-and-troubleshooting.md) 中的每一条工程红线与审美准则，都可以直接追溯到某一关里被人类耳朵精准揪出的声学或编曲痛点。

- **网易云音乐播客（全集 7/7 完整可播）**：[Antigravity Music Mashup Studio — Level 1–6 完整作品集](https://music.163.com/djradio?id=1606729994)
- **SoundCloud 国际试听（4/7 公开试听）**：[Antigravity Music Mashup Studio — Evolution (Levels 1–6)](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)
- **核心声学实测总览**：

<div align="center">
  <img src="./assets/evolution_metrics.png" alt="Level 6 真实声学工程指标实测图" width="100%" />
</div>

---

## Stage 1 — Level 1：本地神经网络分轨与忠实复刻

- **作品**：*Martin Garrix & Ed Sheeran - Repeat It w/ Repeat It (2015 Version) (Antigravity Mashup)*
- **核心挑战**：在给定两版原曲母带的前提下，精准复刻年度 DJ Mix 中极易被漏听的双版本叠混段落。
- **工程突破**：
  - 摒弃粗糙的 EQ 滤波，搭建起基于本地 GPU 的 **全 FP32 精度 `BS-Roformer-1297`（`overlap=8`）** 分轨流水线。
  - 引入**最小二乘精确逆增益校准**（`scale = dot(ref, vox+inst) / dot(vox+inst, vox+inst)`），将分轨重组残差压至 `-50 dB` 以下（Level 6 实测达到 `-54.07 dB`），确保重组伴奏与人声忠实还原母带动态。
- **试听**：[网易云音乐播客（完整可播）](https://music.163.com/djradio?id=1606729994) *（SoundCloud 端受 Atlantic Records 自动音频指纹限制）*

---

## Stage 2 — Level 2A & 2B：自寻音源、跨速变调与长期铁律确立

### Level 2A（低幅度变调变速复刻）
- **作品**：*Martin Garrix & Saksham vs. AFROJACK, Martin Garrix, David Guetta & Amél - Ain't Letting Our Time Down (Falling Starr Mashup) [Antigravity Remake]*
- **人类听感痛点**：初版 `2:00–2:02` 处存在短暂且含混不清的双人声叠加，且直接按 DJ Set 长度裁切缺乏可供接歌的渐入渐出结构。
- **由此确立的两条永久铁律**：
  1. **严禁无意人声叠唱**：除非明确编排为男女对唱/呼应，否则双人声意外同时发声硬控 `0.0 ms`（`>-28 dB`）。
  2. **完整 DJ-Mixable Extended Intro & Outro**：永远优先寻找官方 Extended Mix，或自行精制递进式 Intro/Outro，绝不照搬被混音集截断的残边时长。
- **试听**：[网易云音乐播客（完整可播）](https://music.163.com/djradio?id=1606729994) *（SoundCloud 端受 Spinnin' Records 自动音频指纹限制）*

### Level 2B（大跨度变调变速复刻）
- **作品**：*Owl City vs. Avicii - The Saltwater Days (Falling Starr Mashup) [Antigravity Remake]* — **[网易云播客](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **人类听感痛点**：`01:33` 之后的人声明显比 Level 2A 发虚、发糊。
- **声学根因定位**：
  - 给 Rubber Band 传入了低延迟快速参数 `-q`，叠加大跨度变速变调后，长音元音出现明显的相位发虚与水声伪影。
- **工程突破**：
  - 确立 **Rubber Band v4 R3 Finer HQ + 共振峰保护（`-3 -F --pitch-hq --centre-focus --ignore-clipping`）** 标准，并永久封禁人声通道上的 `-q` 参数。

---

## Stage 3 — Level 3：噪杂现场录像抢救与艺术表现力觉醒

- **作品**：*Justin Bieber vs. The Knocks & Vicetone - Beauty and a Beat vs. Ride or Die (Vicetone Mashup) [Antigravity Remake]*
- **核心挑战**：参考素材仅为画质与音质受限的 `480p` 俱乐部现场直录（伴随观众欢呼与现场扩声混响），需精准听辨编排并重构录音室级成品。
- **人类听感痛点**：
  1. 第一版虽然“对拍严谨”，但略显循规蹈矩——过度切掉了 `"Owww!"`、`"Cause a-"` 与 Nicki Minaj 的 `"Uh!"` 等鲜活人声气口，留下过长的纯伴奏空白，削弱了现场感染力。
  2. 第二版 `4:11` 处已进入淡出 Outro，却突然蹦出一嗓子 `"Beauty and a Beat"`，听感突兀吓人。
- **由此确立的审美规范**：
  - **保留人声鲜活度与丰富过渡织体**：只要不影响节拍锁定，全力保留灵动的叹词、气口与说唱段，并用多层乐器丰富 Intro/Outro 织体而非干瘪单鼓。
  - **禁止 Outro 末尾突兀人声/孤立音效**：原唱主声必须随最终高潮干净收尾（进入渐出 Outro 后原唱主声硬控 `0.0 ms`）。
- **试听**：[网易云音乐播客（完整可播）](https://music.163.com/djradio?id=1606729994) *（SoundCloud 端受 RBMG/Def Jam 自动音频指纹限制）*

---

## Stage 4 — Level 4：零参考跨语种/跨曲风命题创作（Progressive House × 华语摇滚）

- **作品**：*Martin Garrix feat. Bonn vs. Escape Plan - No Sleep vs. 夜空中最亮的星 (DubVision Extended Mix) [Antigravity Mashup]* — **[网易云播客](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **核心挑战**：零参考素材，从零构思将 `128 BPM` 音乐节 Progressive House Extended Mix 与真人摇滚乐队录制的华语经典融为一首浑然天成的作品。
- **三轮关键人类耳检反馈**：
  1. **“串烧割裂感”（`0:46–0:47`）**：先放了一段大家耳熟能详的 *No Sleep*，随后又突然从头切入《夜空中最亮的星》原曲前奏——这不是对拍错误，而是违背整体审美的“歌单串烧感”。
  2. **Drop 伴奏打架（`1:56+`）**：Drop 1 同时叠加两首歌的乐器伴奏导致中频浑浊。
  3. **宏观人声模糊（`1:25–1:55`、`3:05–3:37`）**：在稀疏的 Build-Up 与 Verse 段落，《夜空中最亮的星》人声对比清透的 *No Sleep* 人声显得明显发空、发糊。
- **声学根因定位**：
  - 过度套用 `deverb_bs_roformer`（`70–100%` 干声）把立体声人声胸腔压扁成了发空单声道细管（`corrLR -> 0.997`、`S/M -> -28 dB`）；同时对存在人类演奏微小速度漂移的摇滚乐队人声使用相位声码器，在稀疏伴奏下暴露出重影糊音。
- **工程突破**：
  - 默认保留纯净 `BS-Roformer-1297` 原生人声（慎用重度去混响）。
  - 对 `0 st` 纯变速人声全面改用**分段纯时域 FFmpeg WSOLA（`atempo`）**，以同源军鼓为锚点逐段校准（`< 5 ms` 贴拍，零 FFT 相位重影）。
  - 确立 **纯净单基底 Drop** 与 **一首歌的整体凝聚力**，并将原声吉他动机轻盈织入 Extended Intro（Bars `1–16`），获得“This is true music!”的终审高度评价。

---

## Stage 5 — Level 5：零命题约束下的未发布 DJ-Set ID 原创 Mashup

- **作品**：*Vicetone vs. Avicii - ID 2 vs. Waiting For Love (Antigravity Mashup)* — **[网易云播客](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **核心挑战**：无指定搭配，直接从 Vicetone *2026 End of The Year Mix* 中剥离未发布 ID 2，自主匹配契合的 EDM 曲目完成原创 Mashup。
- **人类听感痛点**：
  1. 首版存在全局人声抢拍；更诡异的是从开头起每隔约 8 小节（`~15s`）就凭空出现一声长约 `2s` 的爆炸重音。
  2. 尝试把 Post-Drop 1（`1:37–1:45`）删成纯鼓组后，反而让人误以为歌曲在中段就提前进入 Outro 准备切歌。
- **声学根因定位**：
  - 直接循环取用了 Drop 刚结束后的第 1 小节——该小节开头天然残留着 `+4.5–8 dB` 的合成器爆发与 Crash 尾音，一旦循环就会每 8 小节周期性“炸响”。
- **由此确立的核心规范**：
  - **绝不循环 Drop 尾音爆发小节**：爆发小节只在 Drop 后保留一次，中段衔接换用干净的同和声延续小节（严禁把中段桥接剃成干瘪纯鼓）。
  - **真正递进的 DJ Extended Intro**：从极简底鼓逐步叠加踩镲、拍手与和声铺底，绝不在 `0:00` 就全乐器齐响。

---

## Stage 6 — Level 6：双未发布 ID 管弦男女对唱 Mashup（旗舰级综合验证）

- **作品**：*Vicetone - Kids Again vs. Last Of Us (ID3 vs. ID4) [Antigravity Mashup]* — **[网易云播客](https://music.163.com/djradio?id=1606729994)** · **[SoundCloud](https://soundcloud.com/uceyl1n/sets/antigravity-mashup-evolution)**
- **核心挑战**：直接从年度 DJ Mix 现场母带中拆解两首未发布 ID（`ID3`：`125.000 BPM / Bm` 男声；`ID4`：`131.9642 BPM / Gm` 女声 + 管弦弦乐，且自带 DJ 渐变调速与 Outro 提前串歌），无缝编排为一首 `128.000 BPM` 的双 ID 男女对唱 Extended Mashup，并在 Drop 1 与 Drop 2 之间搭建极具戏剧张力的管弦弦乐桥接段。

### 关键实测工程数据与突破（100% 真实声学测量）

1. **DJ-Set 速度取证与分轨无缝拼接 DSP**：
   - 底鼓上升沿线性回归精准捕获 `ID4` 实际运行在非整数 **`131.9642 BPM`**（而非 `132.0`）且末尾存在实时 DJ 调速坡度，通过二次多项式 `--timemap` 无损拉直。
   - 用**精确零误差四频段分解（`split_4band`）+ 零相位渐进 LPF 扫频（`morph_lpf_sweep`）+ 立体声 `wash_out_tail` 混响桥接**取代生硬的分轨硬切，彻底消灭 Intro/Outro 音色断层（将 `-8.9 dB` 边界悬崖修复至 `-1.4 dB`）。
2. **12 半音逐小节色度移调扫描（`d = s4 − s3`）**：
   - 遍历 `-6` 至 `+6` 全部 13 个半音偏移，数据清晰锁定 **`d = +4`（余弦相似度 `0.910`，远高于不移调的 `0.808`）** 为全局最优和声峰——采用**双向最小对称移调**（`ID3 -2 st`、`ID4 +2 st` → 统一至 **`C 大调 / A 小调`**）。
3. **过渡段中频动态余量让位（Breakdown Headroom）**：
   - 第一版中 `2:00–2:15` 管弦弦乐段实测 `Tot = -12.5 dB / Mid = -14.5 dB`，中频竟然比 v1 的 Drop 1（`-16.3 dB`）还要响 **`+1.8 dB`**，直接压垮了随后 Drop 2 的爆发反差。
   - 换用 `--window-long` 重拉弦乐消除金属颤音、克制雕刻中频、调轻混响并平滑推升入 Drop 2 后，终版弦乐段降至 `Tot = -16.9 dB / Mid = -19.1 dB`（稳稳低于 Drop 1 中频 `-15.8 dB` 达 `-3.3 dB`，低于 Drop 2 中频 `-16.3 dB` 达 `-2.8 dB`）。
4. **人声共振峰保护实测（`1.8–5.5 kHz − 150–500 Hz` 频谱倾斜度）**：
   - `±2 st` 移调若丢掉 `-F` 共振峰保护，女声（`+2 st`）立即尖锐刺耳（`RAW -8.0 dB` → `无 -F -7.4 dB`），男声（`-2 st`）则发闷沉重（`RAW -0.7 dB` → `无 -F -2.8 dB`）。
   - 恢复 **`-3 -F --pitch-hq`** 并针对男女声分别定制 EQ 后，女声回归温润通透（`-9.5 dB`），男声清晰自然（`+0.3 dB`）。
5. **歌词完整性、微拍锁定与零串歌同源真实鼓组 Outro**：
   - 拒绝在 `2:13` 机械切断 `"Can we—"`，保留自然呼吸气口完整接出男声 `"baby, can we go back!"` 与女声自然交织。
   - 独听揪出 `3:00–3:12` 存在年度 Mix 下一首歌串音后，果断整段废弃 DJ-Set Post-Drop，改对**已去人声的 Drop 2 自身**运行 `HTDemucs-FT`（`shifts=2`），零串歌提取出 100% 音色同源的真实鼓组构建顺滑 Outro。
   - 严格按 `dst_bar_anchor - src_bar_anchor ≡ 0 (mod 1.0)` 将 `2:15–2:25` 弦乐段女声与 Outro 乒乓滤波 `"the last of us"` 氛围回声淡出锁死在 `0 ± 3 ms` 节拍线上。

### 终版母带 QA 成绩单（Level 6）

| 核心指标 | WAV（`48 kHz / 24-bit`） | MP3（`320 kbps CBR`） | 工程硬门禁 |
|---|---|---|---|
| **总时长 / 速度** | `3:31.80`（`128.000 BPM`） | `3:31.80`（`128.000 BPM`） | 完整 DJ 可接歌结构 |
| **综合响度（LUFS）** | `-8.89 LUFS` | `-9.99 LUFS` | 俱乐部 EDM 标准 |
| **动态范围（LRA）** | `8.50 LU` | `8.50 LU` | 饱满高低起伏 |
| **真峰值（True Peak）** | **`-0.59 dBTP`** | **`-0.87 dBTP`** | **`<= -0.50 dBTP` 通过** |
| **削波采样点** | **`0`** | **`0`** | **`= 0` 通过** |
| **BS-Roformer 逆增益校准残差** | `-54.07 dB` | — | **`<= -28 dB` 通过** |
| **Outro 原唱残留 / 末段杂音** | `0.0 ms` / `0.0 ms`（`>3:22.5`） | `0.0 ms` / `0.0 ms` | **`= 0.0 ms` 通过** |
