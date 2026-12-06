# 项目配置

每个视频使用独立项目目录，技能目录只读。建议：

```text
项目/
├── assets/       # 原片与参考素材
├── work/         # 转写、分镜、音频、分段渲染和工程
├── output/       # 成片、动态封面与验收记录
└── qc/           # 静帧、总览、接头和检查数据
```

`project.example.json` 字段：

- `source_video`：必需，原始口播路径。
- `reference_images`：可选，真实证据或产品图。
- `project_root`：必需，输出根目录。
- `width`、`height`、`fps`：默认 1080、1920、25。
- `render_workers`：默认 3；低内存机器改为 1–2。
- `style_direction`：可选视觉方向，不是固定模板。
- `make_motion_cover`：是否另做动态封面。
- `font_family`：默认 `Microsoft YaHei`。
- `whisper_model`：默认 `small`，可使用本地缓存。

不要把个人文件路径、账号、密钥或源素材写入分享包。实际项目配置由使用者在本地生成。
