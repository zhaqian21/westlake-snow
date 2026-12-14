> 以下路径以对应的解压目录为准。[获取工程包](../downloads.md)

# 湖心亭看雪

据张岱《陶庵梦忆》卷三。崇祯五年十二月，西湖连下三日雪。初更，一人带着毳衣和炉火上船，去看一座以为无人会去的亭子。

**[看正片与三十七镜](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)**　·　[4K 正片](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_4K.mp4)　·　[1080p 正片](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_1080p.mp4)　·　[金陵客修订片段](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Guest_Revised.mp4)

完整解压后打开网页，可在“正片”里选章节或逐镜查看，点人物可跳回对应情节。高清版为 3840 × 2160，24 帧每秒，共 4,320 帧、180 秒。正片已压入片名与中文字幕，附五个章节。声音为 48 kHz 双声道。

## 观看与剪辑

| 内容 | 位置 |
| --- | --- |
| 画面调色或重新上字幕 | [4K 无字无声母版](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_ImageMaster_444_10bit.mp4)，H.264 High 4:4:4 Predictive，10 位，BT.709。使用支持该编码的剪辑工具或播放器 |
| 混音与分轨 | [整片 WAV](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) 和[五条对齐分轨](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)，可从时间 0 同步导入 |
| 字幕与声音 | [带样式字幕](../../huxin/render/Huxin.ass)、[纯文字字幕](../../huxin/render/Huxin.zh.srt)、[逐字录音表](../../huxin/render/voice_edit.json)、[配音与补录](../../README.md) |
| 摄影与人物 | [Blender 总工程](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)、[五人试装](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)、[分镜图](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)、[八张 16 位原帧](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) |
| 设计与史料 | [分镜表](../storyboard/README.md)、[美术与考据](../history/美术与考据.md)、[12 件参照藏品](../history/references.json)、[署名与授权](../../CREDITS.md)、[素材清单](../history/sources.csv) |

在前作《湖山霁雪》的山形、岸线与湖面基础上搭建晚明场景。第 9 镜由船边连续升空，堤、亭、舟和人依次收进雪色。第 16 镜里，金陵客说“湖中焉得更有此人！”时采用温和版原声。上唇的 1,720 束髭须随面部变形，近景第 2419 至 2500 帧已重做。人物保留三维动画的造型。亭阁形制、服色、航线及面貌为结合史料的美术推定。

## 修改一次，只重做相关的部分

使用 Blender 4.5.6 LTS 打开 Film.blend，默认定位第 2458 帧。切换“00  全片剪辑”查看序列，“01  水埠初更”和“02  湖上与亭中”保留三维镜头和表演。请在副本里编辑。详细参数见[渲染手册](../../README.md)。

**仅改声音**　用新的 180 秒、48 kHz 双声道 PCM WAV 替换声音即可。在 Huxin 目录运行以下示例。脚本检查视频数据与章节，使用新文件名保存。

```bash
python master/redub.py deliverables/Huxin_4K.mp4 new_mix.wav new_sound.mp4
```

**局部改画面**　全片分成 36 段，每段 120 帧。第 1 段是第 1–120 帧，此后依次从 121、241 等开始。金陵客近景位于第 21 段，时间为 01:40 至 01:45。可在单台 GPU 机器上用渲染包补这 5 秒。将修改后的工程副本命名为 Film.blend，放进独立的工作目录，保留同一套脚本。先在未改动的原包执行 `python prepare.py --offline`，修改工程后原包校验值会随之改变。

```bash
BLENDER=/path/to/blender LANES=1 bash run.sh --range 2401:2520 --out guest
python assemble.py --input guest --start 2401 --end 2520 --check
```

将 guest 整个目录连同 PNG、预设和日志带回本机，放到 Huxin/master/guest。以下命令在 **Huxin 目录**执行。使用 Python 3.9 或更高版本、NumPy、FFmpeg 和 ffprobe，编码需 libx264、libass、zscale。交付时使用 FFmpeg 8。

```bash
python tools/recut.py --name guest_v2 --take 2401=master/guest --format all
```

脚本核验替换帧的大小、位深及散列，每段的替换和复用记录写在 revisions/guest_v2/reels.json。正式交付文件保持原样。每次修订用新名称。可多次传入 `--take`，每次指定一段的起始帧和输入目录。也可以提供完全匹配的 5 秒无字无声 4K、24 fps、BT.709、H.264 4:4:4 10 位 MP4，文件首帧须与指定起始帧对应。

| 参数 | 新输出 |
| --- | --- |
| `--format 1080p` | 快速审片 |
| `--format 4K` | 4K 正片，默认 |
| `--format both` | 两种带字幕的正片 |
| `--format master` | 只接无字无声画面 |
| `--format all` | 同时输出三版 |

未改动的带字幕分段从 camera/finish 读取，核对无字分段、字幕、字体及成品段散列后直接复用。若在工作副本中修改 master/Huxin.ass 或字体，脚本会重新合成字幕。调整台词节奏时，另核对在镜头内说话的角色口形。对录音有变化的版本，最后使用 redub.py 换上新混音。

## 归档和检查

- master/Film.blend 是整合后的可编辑工程。master 中的 Opening、Huxin、Warm、Portrait 四份场景分别对应正式渲染的各阶段。前作场景存放在相邻的 delivery 目录。finalsrc 保存建模和表演脚本，直接编辑 Film.blend 无需重建场景。
- [摄影记录](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)给出每段场景及 4,320 张源帧的 SHA-256。归档保留压缩的 10 位 4:4:4 无字分段和八张无损静帧。其余 16 位 PNG 可从工程重渲。独立复渲可能因驱动、降噪器或机器不同而产生像素差别。
- [画面检查](../rendering/image_check.json)、[4K 声音核对](../rendering/Huxin_4K-sound.json)、[1080p 声音核对](../rendering/Huxin_1080p-sound.json)、[总工程检查](../../huxin/render/native_check.json)和[近景记录](../rendering/guest_motion.json)均随包提供。
- 全包文件清单在解压根目录 SHA256SUMS 中。用 `python verify.py` 在根目录核对全部文件。渲染包仅核验 master 内的核心文件，指令见[使用手册](../../README.md)。

## 公开发行

[西湖雪境 · West Lake Snow](https://github.com/zhaqian21/westlake-snow)　·　[两部影片下载](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)　·　[许可与署名](../../NOTICE.md)

## 复核与归档

本包是公开发行副本。模型与镜头沿用成片版本，打包纹理与目录记录已改为可移植路径。场景文件的新旧散列见[场景对照表](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)。原始渲染记录中保留源场景散列，公开副本的散列供校验和接片使用。每张原始画面的散列及声音时间不变。

分镜、素材、台词和声音模型均可单独查阅。运行 Python 构建程序前请执行上一级目录里的 `python verify.py`，程序化人物造型读取随包的五份模型数据。生成新版本时在副本中操作。
