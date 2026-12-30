# 年度记忆漂浮视频一键生成 Skill (`year-in-review-float`)

把 **1 张个人照片**（仅参考发型与穿搭，生成纯背面剪影、零人脸崩坏）+ **10~30 张年度回忆照片/视频**，一键自动合成抖音/小红书爆款 **6.95 秒 1080p 年度记忆漂浮视频**（支持 `9:16` 竖屏 / `16:9` 横屏），**无需任何 AI 视频生成 API**。

> **快速安装为 Agent Skill**（兼容 Antigravity / Claude Code / Codex / WorkBuddy / OpenClaw）：
> ```bash
> git clone https://github.com/sixuandan0115/year-in-review-float.git ~/.agents/skills/year-in-review-float
> ```
> 或下载本仓库 ZIP 压缩包，直接发给你的 AI Agent 说：「按 `SKILL.md` 用我的照片和素材生成一条 9:16 年度记忆漂浮视频」。

---

## 内置极简 21:9 剪辑室几何锚点（生图 ~99% 一致率）

| 9:16 抖音/小红书竖屏锚点 | 16:9 横屏锚点 |
| :---: | :---: |
| <img src="references/studio_anchor_9x16.png" width="220" /> | <img src="references/studio_anchor_16x9.png" width="380" /> |

---

## 核心成片效果

- **极简暗黑 21:9 超宽屏背影室**：哑光纯黑墙面 + 居中 34 寸超宽屏 + 左暖灯 / 右赛博冰蓝三灯柱 + 纯 0° 背影。
- **活起来的 21:9 达芬奇剪辑界面**：程序透视贴合至屏幕内框，左侧媒体池、右侧实时预览窗、底部 7 轨时间线与红线从发丝和肩部后方自然穿过。
- **卡点节奏与电影感质感（6.95s）**：
  - `0.00s–1.20s`：纯暗黑黑白开场 → 白影抠像脉冲闪烁 → `1.20s` 重拍转彩并弹出 `2026`；
  - `0.52s–5.25s`：14 个锐利直角方块/竖块槽位阶梯闪现，在 25 张素材间动态轮播，自带 **Cinestill 800T 复古胶片调色 + 35mm 颗粒 + 焦平面自然景深**，并踩中原声 4 记相机快门声同步闪切；
  - `5.25s–6.46s`：自然错峰的「部分离线」（仅部分卡片掉线为达芬奇暗红 `⚠ 离线媒体`，其余柔和淡出或定格），6 秒处拉起强雪花噪点频闪；
  - `6.46s–6.95s`：**老式 CRT 电视关机缩线收尾**（上下压成亮白横线 → 收成中心发光白点 → 熄灭纯黑）+ 关电视咔哒与降调啸叫音效。

---

## 跨平台 & 跨 Agent 兼容性

| 使用环境 | 支持程度 | 说明 |
| :--- | :---: | :--- |
| **Antigravity / Codex / Claude Code / OpenClaw** | 完整支持 | AI 生成锚点背影图 + 本地一键跑脚本出 MP4，画质与节奏像素级一致 |
| **WorkBuddy（macOS / Windows）** | 完整支持 | 脚本内置跨平台抠像降级（macOS Vision → `rembg` → 零依赖纯 NumPy 自动遮罩）与 Chrome/Edge/Chromium 自动探测 |
| **豆包 / ChatGPT（纯网页聊天版）** | 生成底图 | 纯网页对话端无法本地执行 FFmpeg/Playwright；可用本 Skill 里的 `references/prompts.md` + 锚点图生成高准确率背影底图，再在本地运行 `auto_pipeline.py` 一键出片 |

---

## 开箱即用安装（仅首次需要）

前置依赖：`Python 3.10+`、`ffmpeg`（macOS: `brew install ffmpeg`，Windows: `winget install Gyan.FFmpeg`）。

```bash
pip install -r requirements.txt
# 若本机未安装 Chrome / Edge，额外安装一次 Playwright 内置 Chromium：
playwright install chromium
```

---

## 一键运行命令

```bash
python3 scripts/auto_pipeline.py \
  --hero /path/to/你的背影主图.jpg \
  --memories /path/to/你的年度素材文件夹 \
  --output ./out_video \
  --layout 9x16
```

### 音乐与版权说明（支持一键换歌 / 从视频直接抽音乐）
- **开箱即用无版权风险**：未指定 `--bgm` 时，脚本默认通过 `scripts/synth_default_audio.py` 纯代码实时合成 100% 原创卡点氛围音轨 + 相机快门音效 + CRT 电视关机音效（零第三方版权音频素材）；
- **零门槛换 BGM**：
  - **对话式换歌**：直接把喜欢的 `.mp3 / .m4a / .wav` **或任意一条抖音/小红书视频（`.mp4 / .mov`）**发给 AI，Agent 会自动调用 `--bgm` 剥离音频并在 `6.46s` 无缝混入 CRT 关机音效；
  - **命令行换歌**：`--bgm /path/to/音乐或视频文件.mp4`；
  - **平台配乐**：也可直接导出后，在抖音/小红书发布页静音套用平台自带正版热门原声。

### 常用可选参数
- `--layout 9x16` 或 `--layout 16x9`：切换抖音竖屏 / 横屏；
- `--year-from 2026 --year-to 2027 --kicker-from "THANK YOU"`：自定义年份与英文小标；
- `--bgm /path/to/你的音乐.mp3`：替换自定义 BGM（脚本会自动裁切并在 `6.46s` 混入 CRT 关机音效）；
- `--shuffle`：当素材文件夹超过 25 个文件时随机打散抽取（支持 `.jpg/.png/.webp` 及 `.mp4/.mov` 自动抽帧）；
- `--mode dissolve`：切换柔和消散收尾（不要红色「离线媒体」故障块）；
- `--preview`：3 秒输出 6 张关键帧 PNG 快速预览构图。

渲染完成后，输出目录会自动生成：
- `year_in_review_9x16.mp4`（或 `16x9`）：最终成片；
- `review.html`：双击即可用浏览器打开的**毫秒级审片台**（支持 `0.000s` 读数、±1 帧逐帧微调）；
- `work/debug_monitor_quad.png`：自动识别 21:9 显示器内框的校准预览图。

---

## 目录结构

```text
year-in-review-float/
├── SKILL.md                       # Agent 执行手册（规范流程、主动换歌交互与质量验收）
├── README.md                      # 安装、跨平台说明与一键命令文档
├── requirements.txt               # Python 依赖清单
├── references/
│   ├── studio_anchor_9x16.png     # 9:16 21:9 超宽屏几何锚点图（~99% 生图一致率）
│   ├── studio_anchor_16x9.png     # 16:9 21:9 超宽屏几何锚点图
│   └── prompts.md                 # 锚点替换法（主力）+ 纯文字法（备用）生图提示词
├── template/
│   ├── index.html                 # 3D 景深 + 动态 21:9 达芬奇屏 + 胶片轮播 + CRT 关机渲染引擎
│   └── review.html                # 独立毫秒级审片台模板
└── scripts/
    ├── auto_pipeline.py           # 单条命令全自动流水线（已内联 macOS Vision 抠像 + 跨平台兜底）
    ├── synth_default_audio.py     # 100% 原创无版权代码合成卡点氛围乐 + CRT 关机音效
    └── mix_crt_audio.py           # 自定义 BGM（音频/视频抽音）+ CRT 关机音效混音器
```
