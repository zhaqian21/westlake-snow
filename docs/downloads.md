# 下载与校验 · v1.0.0

| 用途 | 下载组选项 | 内容 |
|---|---|---|
| 试看主片 | `preview` 或 `watch` | 金陵客对白片段或整片 1080p |
| 高清放映 | `4k` 或 `films` | 主片 4K 或两部 4K |
| 重新调色或上字幕 | `master` | H.264 10 位 4:4:4，无声无字 |
| 编辑人物与灯光 | `render` | 主片总工程、字体、字幕、分轨和续渲脚本 |
| 改镜头、接片、混音、读离线分镜册 | `studio` | 完整制作工程，含两版成片、无字母版及 36 段素材 |
| 重建前作 | `westlake` | 清晨航拍工程、地形、音轨和重建程序 |

## 自动下载

在仓库根目录运行。将两条命令中的 `studio` 同时换成 `render` 或 `westlake` 可选小包。看影片只需运行第一条并换成影片组选项。

```bash
python tools/download.py studio --jobs 4
python tools/workspace.py studio
```

下载器读取固定版本的大小和散列，已通过校验的文件会跳过。中断后重复原命令，服务器支持时从已有的 `.part` 接续。分卷和合并文件各占约 7.84 GB，解压后另占约 8.11 GB。建议预留 26 GB。Windows 请用支持大文件的磁盘格式。

## 已经手动下载了四卷

把 `Huxin_Studio.zip.001` 至 `.004` 放在同一目录。下载 [download.py](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/download.py) 到这里，然后在这个目录执行以下命令。它只读取本地文件。

```bash
python download.py studio --dir . --offline
```

解压合成的 `Huxin_Studio.zip`，进入 `WestLake`，用 `python verify.py` 校验解压内容。打开 `Huxin/湖心亭看雪.html` 浏览正片、人物与分镜。两部作品的 ZIP 各有名为 WestLake 的根目录，手动解压请选不同位置。自动工具已将它们分开。

合并包的 SHA-256 为 `d32a936b6f31f99794bd3b79b65c98701f1e4d4d00e3a3459f73f774577789d8`。查看[所有独立文件的散列](SHA256SUMS)。

## 逐项下载

| 文件 | 十进制大小 |
|---|---:|
| [Huxin_1080p.mp4](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_1080p.mp4) | 230.8 MB |
| [Huxin_4K.mp4](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_4K.mp4) | 1,027.6 MB |
| [Huxin_Guest_Revised.mp4](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Guest_Revised.mp4) | 11.9 MB |
| [Huxin_ImageMaster_444_10bit.mp4](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_ImageMaster_444_10bit.mp4) | 1,798.5 MB |
| [Huxin_Render.zip](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Render.zip) | 414.8 MB |
| [Huxin_Studio.zip.001](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Studio.zip.001) | 1,992.3 MB |
| [Huxin_Studio.zip.002](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Studio.zip.002) | 1,992.3 MB |
| [Huxin_Studio.zip.003](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Studio.zip.003) | 1,992.3 MB |
| [Huxin_Studio.zip.004](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Studio.zip.004) | 1,862.6 MB |
| [WestLake_1080p.mp4](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_1080p.mp4) | 56.4 MB |
| [WestLake_4K.mp4](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_4K.mp4) | 339.6 MB |
| [WestLake_Project.zip](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_Project.zip) | 169.3 MB |

[完整发行页](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) · [主片启动指南](rendering/huxin.md) · [前作重建](rendering/westlake.md)
