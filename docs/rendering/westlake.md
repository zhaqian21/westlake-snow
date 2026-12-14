> 以下路径以对应的解压目录为准。[获取工程包](../downloads.md)

# 湖山霁雪  ·  West Lake After Snow

一个 30 秒的连续虚拟航拍镜头。清晨从断桥拱洞前的水面起飞，镜头慢慢后退、拉升，沿白堤转向孤山。桥灯的暖色、淡青的湖面和雪地彼此呼应，摇橹船在湖上留下一道细长的尾波。

Blender 4.5.6 LTS · Cycles · UHD 3840 × 2160 · 24 fps · 第 1–720 帧 · 立体声 48 kHz

## 观看和编辑

| 文件 | 用途 |
| --- | --- |
| [WestLake.blend](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) | 11 张外部图像已打包，可直接打开、修改模型与相机 |
| [Morning.wav](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) | 30 秒混音，从第 1 帧对齐 |
| [Music.wav](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) 和 [Ambience.wav](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) | 两条同步分轨，各以 0 dB 增益相加可还原混音 |
| [素材与署名](../../CREDITS.md) | 高程数据、岸线、纹理、环境录音和图像参考 |

工程包收录场景、声音、脚本、说明和重建素材。两版成片单独提供，解压工程即可编辑。场景按这条飞行路线构建。岸线和远山参考真实地理数据，桥面、楼宇、树林与雪层做了艺术化处理。

## 镜头与场景

| 起点 | 画面 | 主要控制项 |
| --- | --- | --- |
| 00:00 · 第 1 帧 | 低空看桥拱、护桩与水面倒影 | 集合 01 的相机，02 的桥身，07 的灯具 |
| 00:06 · 第 145 帧 | 后退拉升，远岸和保俶塔逐渐展开 | 集合 04 的地形、05 的建筑、10 的体积雾 |
| 00:15 · 第 361 帧 | 白堤上的雪树与倒影引导视线 | 集合 03 的堤岸、08 的几何节点、11 的余雪和岸线 |
| 00:25 · 第 601 帧 | 小舟、孤山与远处的雪岭 | 集合 06 的 Boat，09 的波浪网格和水面材质 |

按小键盘 0 进入相机视图，时间线上有四个标记。相机从约 2.75 米升至 80.2 米，镜头焦距由 28.8 mm 过渡到 24 mm。风浪和雾随时间变化。船头坐标控制尾波，移动 Boat 可同步调整船体与水迹。

工程使用 AgX 色彩管理。导出时另加冷青暗部、暖白高光与柔和的亮部扩散。音轨在导出时合入。若要在 Blender 中试听，将 Morning.wav 拖进视频序列编辑器，将起始帧设为 1。使用分轨时请关闭混音轨，以免叠加两遍。

## 续渲与导出

从解压后的工程根目录运行。脚本默认输出到 `frames/`，每帧写好并检查尺寸和文件尾后才会改为正式文件名。中断后重跑同一命令会跳过完整帧。改动场景后请另存一套工程或将旧的 `frames/` 移到其他目录，避免混用旧画面。

### Linux 和 NVIDIA 显卡

使用 Blender 4.5.6、Python 3、FFmpeg 和安装可用的 NVIDIA 驱动。将 `BLENDER` 指向实际可执行文件。G4 用四路并行，其他显卡可从 `LANES=1` 开始。默认使用 OptiX 路径追踪和 OpenImageDenoise 降噪。

```bash
BLENDER=/path/to/blender LANES=4 bash run.sh
python3 encode.py --width 3840 --threads 16
python3 encode.py --width 1920 --threads 9
```

如需边渲边编码，在渲染开始后用两个独立终端运行上面两条编码命令，分别加 `--follow`。编码器按帧号顺序读图，每一帧最多等待 15 分钟。若渲染提前停止，补齐图像序列后可重新执行编码命令。

### Windows 本机

在此工作区的 PowerShell 中可使用下列命令。移动工程时相应更改 Blender 路径。先单独试一帧，确认效果再决定是否渲染完整序列。

```powershell
$blender = 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
& $blender -b WestLake.blend --python-exit-code 3 -P render.py -- --device HIP --start 357 --end 357 --out stills
```

本机 Radeon 780M 可选 `HIP`，也可改用 `CPU`。导出整片时删去 `--start 357 --end 357 --out stills`，再运行 `python encode.py --width 3840 --threads 8`。单帧直接渲染得到调色前的 PNG。

## 从源文件重建

工程包内的 `Rebuild/` 提供程序化建模代码、预处理地形和植被点位、贴图、环境光及声音素材。直接编辑主工程时可跳过此步骤。在 `Rebuild/` 中执行，输出写到该目录自己的 `delivery/` 内。

```bash
python rebuild.py --blender /path/to/blender
python rebuild.py --audio
```

第一条命令用 Blender 内置的 Python 重建场景。NVIDIA 工作站可加 `--optix`。第二条命令重建声音，需要系统 Python、NumPy、SciPy 与 FFmpeg。重建不依赖在线服务。

若要调整地形预处理，下载[署名文件](../../CREDITS.md)所列原始高程瓦片，保存为 `Rebuild/ref/dem.tif`。在 `Rebuild/` 使用已安装 NumPy、OpenCV、Shapely 2 的 Python 运行 `python src/prepare.py`，再重建场景。调整水波和尾迹时可另行运行 `python src/fields.py`。

## 创作提示词

模拟一架无人机在雪后清晨的杭州西湖平稳起飞。镜头贴近微波起伏的湖面，穿过断桥倒影的视觉中心，缓缓后退上升，带出宝石山的薄雾和保俶塔。向白堤方向柔和转向，露出覆雪的柳树、孤山和远处层叠的山脊。一叶摇橹船在湖面划开细小涟漪。用低角度的暖光勾勒桥灯、湿石与积雪，保留冷灰蓝的阴影、柔白雪色和水面的反光。以真实比例、平稳惯性与自然视差贯穿 30 秒，不加字幕与片头。声音从近处的湖水过渡到远处的鸟鸣和风声，以疏朗的拨弦与笛声陪衬画面。

## 公开发行

[西湖雪境 · West Lake Snow](https://github.com/zhaqian21/westlake-snow)　·　[两部影片下载](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)　·　[许可与署名](../../NOTICE.md)
