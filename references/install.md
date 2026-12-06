# 安装与分享

## 依赖

- Codex skill 运行环境。
- Node.js 22+、Chrome/Chromium、FFmpeg 和 ffprobe（PATH 可访问）。
- Python 3，以及 `numpy`、`Pillow`、`faster-whisper`。
- `dashi-animationstyle`，提供 `pipeline/render.mjs` 和 `pipeline/丰富度检查.mjs`。本包不复制 dashi 源码。
- 中文粗体字体，默认微软雅黑，可在项目配置中替换。
- 可选 `opencv-python`，仅用于人物抠图；不是完整视频流程的必需项。

不需要 OpenAI API Key、HeyGen、剪映或付费生成服务。

## 安装

1. 将 `research-video-workflow` 文件夹复制到接收方的 Codex skills 目录。
2. 将 `dashi-animationstyle` 按其说明安装，并用 `DASHI_HOME` 指向其目录。
3. 运行：

```powershell
python scripts/doctor.py
```

4. 按缺失项安装。Whisper 模型或 Openverse 音频需要下载时，先取得使用者同意。

## 环境变量

- `DASHI_HOME`：dashi 技能根目录。
- `CHROME_PATH`：Chrome 可执行文件路径。
- `FFMPEG_BIN`、`FFPROBE_BIN`：可选，覆盖默认命令名。
- `VIDEO_WORK_ROOT`：默认项目输出根目录，可被用户配置覆盖。

当前验证环境为 Windows。macOS/Linux 需要调整字体、Chrome 路径和 PowerShell 渲染脚本，尚未宣称跨平台验证。
