# 参与制作 · Contributing

请从 [下载指南](docs/downloads.md) 选择工作包。以仓库中的源码为准，在新目录运行 `python tools/workspace.py studio --out workspace-v2` 生成包含当前修改的副本。映射关系见 [layout.json](tools/layout.json)。

提交修改时说明镜号、帧段、Blender 版本与重现步骤。人物动作请附切镜前后及动作峰值的同机位对比。声音改动请给出入点、出点和上下文。新素材需附出处、许可、作者与修改记录。

Run `python -m unittest discover -s tests` before opening a pull request. Include the affected shot and frame range, reproduction steps and a small comparison. Keep local paths, credentials, caches, model weights, raw renders and large binaries out of Git. Submit code under GPL-3.0-or-later and original art or documentation under CC BY 4.0. Identify third-party assets and their terms separately.
