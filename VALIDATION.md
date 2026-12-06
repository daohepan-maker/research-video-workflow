# Validation

## 已完成

- `quick_validate.py`：Skill 结构通过。
- Python `compileall`：通过。
- JavaScript 与 PowerShell 语法：通过。
- `doctor.py`：Python、Node 24、FFmpeg、Chrome、dashi 均通过。
- BGM：0.2 秒和 8 秒生成，48kHz 双声道 WAV 可读。
- 8 秒合成测试片：两段并行渲染成功，混音与拼接成功。
- 成片：8.00 秒、200 帧；完整解码通过。
- 动态检查：3 个相邻区间均通过，无低变化区间。
- 15 秒原创口播演示：三段并行渲染、混音、拼接成功，375 帧、5 个动态区间全部通过。
- 修复 BGM 超过 8 秒时的和弦切片写入问题，并验证 15 秒生成。
- Openverse 查询或下载失败现在记录到 `errors.json`，不再让整批任务直接中断。

测试片由 FFmpeg `testsrc2` 和正弦音生成，不含用户人物、文章或私有素材。

## 当前边界

- 已验证 Windows；未宣称 macOS/Linux 验证。
- 完整画质和镜头设计由每次任务决定，通用底座不是固定内容模板。
- Openverse 下载脚本提供来源记录，但实际项目仍需检查每次返回的素材、许可与声音适配性。
- 分享前需将 `<your-name>` 替换为实际 GitHub 账号，并按接收方环境重新运行 `doctor.py`。
