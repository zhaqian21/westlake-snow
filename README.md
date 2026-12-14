[English](README_EN.md)　·　[两部影片与工程下载](docs/downloads.md)　·　[三十七镜](docs/storyboard/)　·　[制作手记](docs/production/)　·　[素材与署名](CREDITS.md)

# 西湖雪境　West Lake Snow

[![三日雪后，湖心亭与一叶小舟。点击下载《湖心亭看雪》1080p 正片](gallery/huxin/1610.jpg)](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_1080p.mp4)

## 湖心亭看雪

> 湖上影子，惟长堤一痕、湖心亭一点、与余舟一芥、舟中人两三粒而已。  
> ——张岱《陶庵梦忆》卷三

崇祯五年十二月。雪下了三天，初更刚过，一叶小舟离开水埠。船上的人以为，此刻整座西湖只有自己还想出来看雪。直到他看见檐下的炉火。

**[下载 1080p 正片](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_1080p.mp4)**　·　[4K 正片](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_4K.mp4)　·　[先看亭中相逢 · 10 秒](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Guest_Revised.mp4)　·　[打开 Blender 渲染包](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Render.zip)

**3 分钟**　/　37 镜　/　4,320 帧　/　Blender 4.5.6 LTS · Cycles　/　24 fps · 中文配音与字幕

| 初更 · 00:00 | 独往 · 00:23.75 | 相逢 · 01:20 |
|---|---|---|
| ![水埠初雪](gallery/huxin/0209.jpg) | ![舟中望雪](gallery/huxin/0951.jpg) | ![金陵客初见来客](gallery/huxin/2458.jpg) |

第九镜从舟侧升起，持续 35 秒。船中人先隐去，接着只剩船篷，最后才看清湖面的尺度。进亭之后，镜头靠近手、杯口和目光。回程中，舟子说出最后一句话。

[![十六幅分镜选页，点击查看三十七镜完整时间表](gallery/huxin/storyboard.jpg)](docs/storyboard/)

[原文与史料](docs/history/美术与考据.md)　·　[人物与表演](docs/production/)　·　[三位角色的声音](docs/voice/)　·　[三次举杯的时码](docs/storyboard/)　·　[修改一个镜头](docs/production/studio.md)

## 湖山霁雪

[![晨光中的白堤，点击下载《湖山霁雪》](gallery/westlake/poster.jpg)](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_1080p.mp4)

**30 秒 · 一个连续的虚拟航拍镜头**。从断桥拱洞前的水面起飞，沿白堤后退、升空，回望晨雾里的船与山。这里的山形、岸线与湖水，后来成为《湖心亭看雪》的场景基础。

[1080p 正片](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_1080p.mp4)　·　[4K 正片](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_4K.mp4)　·　[场景、重建脚本与分轨](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/WestLake_Project.zip)　·　[重建指南](docs/rendering/westlake.md)

## 从一个镜头开始

仅观看可直接点上面的影片。想改人物或灯光，下载 [415 MB 的渲染包](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Render.zip)，解压后用 Blender 4.5.6 打开 `Film.blend`。文件默认停在金陵客开口的第 2458 帧。

开发者可在克隆的仓库根目录运行以下命令。下载与解包只用 Python 3.9+ 标准库。

```bash
python tools/download.py render
python tools/workspace.py render
python workspace/render/prepare.py --offline
```

需要重新接片或混音时，选 [完整制作包](docs/downloads.md)。四卷自动合并后，离线分镜册可按角色与镜号跳转。仓库按制作环节组织源码，`workspace.py` 把它们放回 Blender 和音频脚本使用的目录。

| 想做什么 | 从哪里读起 |
|---|---|
| 搭建雪夜、西湖与亭阁 | [主片建模](huxin/modeling/) · [前作场景](westlake/modeling/) |
| 调整人物动作、口形、胡须 | [表演与动画](huxin/animation/) · [逐字录音表](huxin/render/voice_edit.json) |
| 多机渲染、失败续跑 | [实测与分工](docs/rendering/) · [渲染脚本](huxin/render/) |
| 替换一段画面或对白 | [后期脚本](huxin/editing/) · [语音与混音](huxin/voice/) |
| 核对素材与参与创作 | [来源清单](docs/history/sources.csv) · [贡献指南](CONTRIBUTING.md) |

这两部作品使用三维场景与虚拟摄影机。人物为原创动画造型，声线由模型合成。晚明建筑、航线与服饰细节包含美术推定。

[原创代码 GPL-3.0-or-later](LICENSE)　·　[原创作品 CC BY 4.0](LICENSE-ART.md)　·　[第三方声明](NOTICE.md)　·　[发行版](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)
