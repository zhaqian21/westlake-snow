> 以下路径以对应的解压目录为准。[获取工程包](../downloads.md)

# 《湖心亭看雪》补录与声音剪辑

先听[定稿混音](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)，或只听[对白](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0)。[时间表](../../huxin/render/voice_edit.json)按 27 组句子列出了录音文件名、文件散列、剪入和剪出位置，以及逐字起止时间。第 20 句“湖中焉得更有此人！”采用温和版 echo3，字幕从 101.280 秒开始。亭中声场、炉火和衣料声已经混入[成片片段](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Guest_Revised.mp4)。

| 角色 | 调用名 | 定稿声线样本 | 表演 |
|---|---|---|---|
| 余 | yu | [yuB](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) | 贴近听者，回想往事 |
| 金陵客 | ke | [echo3](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) | 看到来人的意外和欣喜放在语气里，句中顺势换气 |
| 舟子 | zhou | [zhouL](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) | 低声自语，隔着水声说完 |

三位都是原创合成声线。raw 文件夹保留入选录音、原始参数、逐字对齐与生成金陵客声线用的 keC 参考音。src/takes 仅放服务开机所需的三对 WAV 和 JSON。新录音使用新文件名，避免覆盖参照样本。

## 录音服务

服务只监听本机 `127.0.0.1:8765`。在安装好模型的 Linux 主机上进入 voice/src，先检查状态，再用以下示例生成一条新录音。

```bash
venv/bin/python session.py
HUXIN_ROLE=ke HUXIN_TEXT='湖中焉得，更有此人！' venv/bin/python session.py
```

`ready=true` 且 `busy=false` 时可录。单次提交一句，返回 24 kHz 单声道 WAV、文字和字头时码，脚本会核对 WAV 的 SHA-256。检查响应中的 `alignment_ok` 以及 `marks`，再听上下文。服务将 WAV 和 JSON 放入 `voice/src/live`，同时在上一级目录写入同名 ZIP。请妥善保存新增录音。重录会改变停顿、字长与音色细节，定稿可直接使用原始 echo3。

同一会话内可通过 `GET /health` 查看状态。`POST /speak` 接受 UTF-8 JSON，如 `{"role":"ke","text":"湖中焉得，更有此人！","temperature":0.76}`。`POST /v1/audio/speech` 用 `voice` 和 `input` 请求 WAV。忙碌时服务返回 409。

## 在其他 Linux GPU 环境复建

启动脚本与三组声线可从本包复制。模型权重和 Python 虚拟环境需另备。运行时用过的版本为 Python 3.11、PyTorch 与 torchaudio 2.8.0+cu126、qwen-tts 0.1.1、accelerate 1.12.0、numpy 2.2.6、soundfile 0.14.0、librosa 0.11.0、SoX 及 sox 1.5.0。对齐目录 align_packages 里提供 qwen-asr 0.0.6 和 transformers 4.57.6，优先于虚拟环境中供单独录音使用的 transformers 4.57.3。另用 nagisa 0.2.11、soynlp 0.0.493 和 qwen-omni-utils 0.0.9。

在 voice/src 下准备 `venv/bin/python`、所需依赖和 SoX 可执行程序。已有模型的机器可直接复用 models 目录。在新实例上可用 `venv/bin/python model_files.py` 下载并校验 [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) VoiceDesign、Base 与 [ForcedAligner](https://github.com/QwenLM/Qwen3-ASR) 三个模型。具体的下载记录存于各模型目录内的 _verified.json。服务未运行时，在该目录执行以下命令。

```bash
nohup bash start_studio.sh > studio.log 2>&1 &
tail -n 12 studio.log
```

## 重新混音

[五条分轨](https://github.com/zhaqian21/westlake-snow/releases/tag/v1.0.0) 已对齐在时间 0，均为 48 kHz 立体声、180 秒。可将它们放进同一个音频工程，从 0 秒同步播放。需要重做时，在工程的 Huxin 目录用 Python 3.9、NumPy、SciPy、FFmpeg 执行 `python voice/final_mix.py`。脚本读取入选的 14 段原声、原始底轨与定稿拟声，输出到 voice/final。原始打点在 `final_mix.py` 的 `cuts` 中。金陵客的口形和温和版录音另有逐字校验。新录音须先对齐原文并另编剪辑表。

只有人声、响度或环境声变化时，保留既有画面和章节即可。在 Huxin 目录执行以下命令，将第三个文件名改成新的输出名。

```bash
python master/redub.py deliverables/Huxin_4K.mp4 voice/final/Huxin_Mix.wav Huxin_remix.mp4
```

若发声字头改变且人物嘴部入镜，请在 Film.blend 中核对口形与须发。金陵客的近景为第 2419–2500 帧。改动分段和重新接片的方法见[制作说明](../../README.md)。

