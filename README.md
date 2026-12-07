# Research Video Workflow

把真人口播制作成多风格动态视频和互动封面：开头优先、dashi/Canvas 动画、Openverse 音效、原创合成 BGM、并行渲染、自动验收和局部返修。

## 两种模式

- `full-film`：完整口播、逐字时间、动态图解、头肩/全身切镜、原创 BGM、混音与验收。
- `motion-cover`：约 4–6 秒互动封面，人物使用连续视频动作，不用静态截图冒充互动。

## 环境

- Codex skill 环境。
- Node.js 22+、Chrome/Chromium、FFmpeg 和 ffprobe。
- Python 3，以及 `numpy`、`Pillow`、`faster-whisper`。
- 独立安装 `dashi-animationstyle`，设置 `DASHI_HOME`。
- 中文粗体字体，默认微软雅黑，可配置。

不需要 OpenAI API Key、HeyGen、剪映或付费生成服务。

## 安装

```powershell
git clone https://github.com/daohepan-maker/research-video-workflow.git
# 将 research-video-workflow 文件夹放到 Codex skills 目录
$env:DASHI_HOME = "你的 dashi-animationstyle 路径"
$env:CHROME_PATH = "你的 Chrome 路径"
python scripts/doctor.py
```

`doctor.py` 只检查，不自动安装。FFmpeg、模型和 Openverse 音频的下载必须获得使用者同意。

## 快速开始

```powershell
# 1. 转写口播，默认不下载模型
python scripts/transcribe.py "你的口播.mp4" --out "项目/work"

# 2. 生成 8 秒原创 BGM
python scripts/make_bgm.py --duration 8 --out "项目/work/bgm.wav"

# 3. 混音
python scripts/mix_audio.py --narration "项目/work/narration.wav" --bgm "项目/work/bgm.wav" --duration 8 --out "项目/work/full_mix.wav"

# 4. 并行渲染（项目工程里需有 index.html 和 project.js）
$env:DASHI_HOME = "你的 dashi-animationstyle 路径"
scripts/render_parallel.ps1 -Work "项目/engine" -From 0 -To 8 -Segments 2

# 5. 拼接
python scripts/assemble.py --parts "项目/engine/parts/part1.mp4" "项目/engine/parts/part2.mp4" --mix "项目/work/full_mix.wav" --duration 8 --out "项目/output/demo.mp4"

# 6. 验收
python scripts/qc.py "项目/output/demo.mp4" --out "项目/qc"
```

完整任务从 `SKILL.md` 开始。实际项目配置见 `examples/project.example.json`，不要将个人路径写回仓库。

## 重要避坑

1. **不要跳过开头验收。** 前 5–8 秒先做高动效和声音，再生产整片，避免最后返工。
2. **不要把文字卡当成动画。** 文章负责证据，图形负责机制和互动，人物必须来自连续视频。
3. **不要硬编码个人路径。** `DASHI_HOME`、Chrome、FFmpeg 和项目目录均通过环境或参数提供。
4. **不要漏装 dashi。** 本仓库不包含 dashi 源码，必须单独安装并遵守其许可。
5. **不要首次运行就静默下载模型。** `transcribe.py` 默认离线；只有明确加 `--allow-download` 才允许下载。
6. **不要硬切音效。** Openverse 素材要核验许可，处理交叉淡化、尾音和旁白侧链，避免音画错位。
7. **不要盲目提高并行数。** 默认 3，低内存机器用 1–2；并行写入不同文件和日志，避免互相覆盖。
8. **不要以降帧率换取效率。** 保持源分辨率和帧率，效率来自并行与局部返修。
9. **不要只做语法验证。** 必须实际检查成片解码、接头、遮挡、响度和动态变化。
10. **不要误传素材。** 视频、音频、图片和 `validation/` 已在 `.gitignore` 中排除，上传前仍应执行 `git status` 复核。

## 验证

```powershell
python /path/to/skill-creator/scripts/quick_validate.py .
python scripts/doctor.py
```

本包已通过结构、Python/JS/PowerShell 语法、BGM 生成和 8 秒合成视频的并行渲染、混音、拼接与 QC。详见 `VALIDATION.md`。

## 许可

代码和文档使用 MIT，见 `LICENSE`。dashi 与 Openverse 素材遵循各自许可，见 `NOTICE.md`。
