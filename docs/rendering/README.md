# 从单帧检查到多机分工

两部作品均使用 Blender 4.5.6 LTS、Cycles 和 24 fps。主片用 4K、最高 32 采样、自适应阈值 0.021、5 次反弹，输出 16 位 RGB PNG。前作有独立的摄像机、采样和编码参数。

## 并发实测

同一台约 48 GB 显存的工作机，分别在稳定区间统计 41 帧。数值是整张卡的总吞吐量。不同镜头、驱动和缓存状态会改变结果。

| 同卡进程 | 帧 / 分钟 | 平均 GPU 利用率 |
|---:|---:|---:|
| 4 | 17.11 | 97.20% |
| 5 | 16.65 | 98.64% |
| 6 | 17.33 | 97.89% |
| 7 | 17.42 | 99.07% |

从 6 进程升到 7 进程只多约 0.5% 吞吐量，记录的显存峰值从 39,559 MiB 升到 46,055 MiB。人物镜头选用 6 进程。独立的雪景测试中，从 6 进程增至 8 进程，测得 14.49 和 20.91 帧 / 分钟。先用一条进程确认显存、主机内存和帧速，再增加并发。[对照数据](autodl_pressure.json) · [雪景数据](snow_pressure.json)

## 分配与交接

完整制作包里有 36 段无字原片，每段 120 帧。以下示例把 36 段分给三台机器，实际可根据吞吐量按整段移动任务。在每台机器的渲染包根目录设置 BLENDER 环境变量，分别执行对应的一行。

```bash
LANES=1 bash run.sh --range 1:1440 --out unit_a
LANES=1 bash run.sh --range 1441:2880 --out unit_b
LANES=1 bash run.sh --range 2881:4320 --out unit_c
```

每个输出目录保留预设、逐帧日志与 PNG。重复运行原命令可复用通过尺寸、CRC 和 SHA-256 校验的已完成帧。移动任务时，先确认接管的帧段已停止写入。不同工程或采样设置使用不同目录。

```bash
python assemble.py --input unit_a --start 1 --end 1440 --check
```

整片重渲时，把三份结果的 PNG 和日志汇总到一个新目录。仅在三份 `hx.preset.json` 完全一致时合并。请给每台机器的日志增加不同后缀，保留 `take-hx-` 开头和 `.jsonl` 扩展名。保留一份预设。运行 `python assemble.py --input combined --check` 再合成。

只改五秒时，可在单机渲染 `2401:2520`，把目录带回完整工程，在 Huxin 目录运行 `python tools/recut.py --name guest_v2 --take 2401=master/guest --format 1080p`。未改动的 35 段可直接复用。只改声音用 `master/redub.py`。

## 已核验的范围

主片 4,320 帧与前作 720 帧。公开副本的四张 CPU 测试帧与原工程像素一致，分辨率为 384 × 216、2 采样。主片另行核对了全部 27 句的音轨入点。不同硬件重新渲染可能产生像素差别。

[工程对照](portable_checks.json) · [图像检查](image_check.json) · [4K 混音](Huxin_4K-sound.json) · [主片手册](huxin.md) · [前作手册](westlake.md)
