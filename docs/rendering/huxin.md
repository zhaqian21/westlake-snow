> 以下路径以对应的解压目录为准。[获取工程包](../downloads.md)

# 湖心亭看雪

张岱《陶庵梦忆》卷三。三分钟，37 镜，五个角色。3840 × 2160，24 帧每秒，首帧为 1，结束帧为 4320。

## 打开工程

用 Blender 4.5.6 LTS 打开 [Film.blend](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)。默认停在第 2458 帧，方便检查金陵客。切换顶栏的场景选择器即可进入水埠、亭中或整片。主工程已打包纹理和 48 kHz 混音。三维视窗以实体模式打开，用 F12 查看带材质和灯光的效果。

| 场景 | 帧段 | 用途 |
| --- | --- | --- |
| 00　全片剪辑 | 1–4320 | 把编辑器类型切到视频序列编辑器，查看两条场景片段和全片声音 |
| 01　水埠初更 | 1–480 | 三日积雪、灯火、片头湖面 |
| 02　湖上与亭中 | 481–4320 | 船行、湖心亭、宴饮、归舟与人物表演 |

第 16 镜在第 2419–2500 帧。金陵客的近景胡须通过面部三角面的重心坐标绑定，跟随微笑、开口和圆唇形变。两套毛发在切镜时切换。修改嘴形可从“面部 • 客一 · 赭”的形态键入手。口腔和牙齿也有相应动作，改换录音时请一起核对。[逐字时间表](../../huxin/render/voice_edit.json)中时间以秒为单位，时间 0 对应第 1 帧。

VSE 的摄像机场景条输出无字画面。字稿见 [ASS](../../huxin/render/Huxin.ass) 和 [SRT](../../huxin/render/Huxin.zh.srt)。片名用霞鹜文楷，字幕用思源宋体的 Noto Serif CJK 发行版。ASS 另含片名及渐显。片头保留雪声和报更声，湖面远景的第 72–80 秒保留水面底声。三次斟酒各用不同录音段。

## 复渲和断点续渲

在解压后的工程目录执行，脚本以自身所在目录为基准。安装 Python 3.9 或以上版本、FFmpeg 和 ffprobe。合成要用 libx264 和 libass。每个分辨率、采样数或工程版本使用独立输出目录。已渲帧按 PNG 内容、尺寸和日志核验。重复同一命令会跳过完整帧。

```bash
python prepare.py --offline
python prepare.py --blender /path/to/blender
```

Linux x86-64 可用 `python prepare.py --download` 获取并校验对应版 Blender。NVIDIA 环境可先渲三张代表帧，查看 logs 目录中的进程记录。

```bash
BLENDER=/path/to/blender LANES=1 bash run.sh --frames 209,1610,2439 --out check
BLENDER=/path/to/blender LANES=1 bash run.sh --range 2401:2520 --out guest
python assemble.py --input guest --start 2401 --end 2520 --video Guest.mp4
```

Windows PowerShell 也可直接指定 Blender。下面快速检查跨场景切换，使用 CPU、低分辨率、简化细分和低采样。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 4.5\blender.exe'
& $blender -b --factory-startup Film.blend --python-exit-code 3 -P frames.py -- --backend CPU --range 480:481 --width 384 --preview 1 --samples 2 --out check_cpu
python assemble.py --input check_cpu --start 480 --end 481 --video Cut.mp4
```

完整重渲默认使用 Cycles、OptiX、最高 32 采样、自适应阈值 0.021、5 次反弹和 16 位 RGB PNG。水埠使用运动模糊。显存 48 GB 的实测节点在人物镜头同时渲 6 帧，峰值约 41 GiB，主机内存需求也较高。新机器先检查单个进程，按内存、温度和实际帧速调整。保留全片未压缩 RGB 数据约需 201 GiB，另需预留编码空间。

```bash
BLENDER=/path/to/blender LANES=1 bash run.sh --range 1:4320 --out frames
python assemble.py --input frames --check
python assemble.py --input frames --video Huxin_4K.mp4
python assemble.py --input frames --width 1920 --video Huxin_1080p.mp4
python assemble.py --input frames --titles none --video Huxin_NoTitles.mp4
```

这里的合成示例从 PNG 一次编码。交付正片从独立核验的 36 段 10 位 4:4:4 视频合并，带五个章节，编码结果会因软件、驱动与流程而异。要改声音，更新工程中的混音以及外部 Huxin_Mix.wav。后者是合成脚本的输入。若整体更换字稿，需重新检查每句入点和嘴形。

## 仅替换声音

已有正片和新混音时可跳过 Blender，用以下命令保留正片的图像、字幕与章节。输入新混音为 180 秒的 48 kHz 双声道 WAV。脚本逐一核对视频数据散列和片长，输出新文件。

```bash
python redub.py ../deliverables/Huxin_4K.mp4 Huxin_Mix.wav Huxin_new_sound.mp4
```

更多资料见 [镜头表](../../huxin/render/shots.json)、[工程自检](../../huxin/render/native_check.json)、[署名与授权](../../CREDITS.md) 和 [素材列表](../history/sources.csv)。

## 公开发行

[西湖雪境 · West Lake Snow](https://github.com/zhaqian21/westlake-snow)　·　[两部影片下载](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)　·　[许可与署名](../../NOTICE.md)
