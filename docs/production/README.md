# 从湖面到席间

![人物试装](../../gallery/huxin/cast-ensemble.jpg)

## 同一片湖的两种时间

《湖山霁雪》只有一次不间断的后退与升空。断桥拱洞的暗部先占住画面，水面反光随后把视线引向堤岸。短片里的晨光在《湖心亭看雪》中换成初更的冷光。旧工程提供岸线和远山，人物与亭阁重新布置。湖心亭附近是新场景的坐标原点。

[![桥下](../../gallery/westlake/arch.jpg)](../../westlake/modeling/) | [![白堤](../../gallery/westlake/causeway.jpg)](../../westlake/modeling/)
:--:|:--:
桥洞附近的低机位 | 抬高后看见的堤岸

第 9 镜从第 1081 帧开始，35 秒里从船边升到约 114 米。近景水纹和船篷先交代尺度，之后靠雾、远山和长堤的明度差保留层次。[湖面与船](../../huxin/modeling/lake.py) · [相机与切镜](../../huxin/animation/story.py)

## 五个人的动作

| 人物 | 镜头中的选择 | 对照 |
|---|---|---|
| 余 | 湖蓝冬衣与毛领。去时看湖，归时回望亭灯 | [人物](../../gallery/huxin/cast-yu.jpg) |
| 舟子 | 布帕、短衫。先用解缆和撑船建立存在感，直到回程才开口 | [人物](../../gallery/huxin/cast-zhou.jpg) |
| 金陵客一 | 赭衣、长须。转身时眉梢先动，招呼来客后再起身 | [人物](../../gallery/huxin/cast-ke.jpg) |
| 金陵客二 | 松绿衣、短须。捧杯侧身让出一席 | [人物](../../gallery/huxin/cast-jin.jpg) |
| 童子 | 双髻、灰绿夹衣。照料炉火，向同一只杯中斟酒三次 | [人物](../../gallery/huxin/cast-tong.jpg) |

## 看一眼第 2458 帧

![金陵客的问句](../../gallery/huxin/2458.jpg)

第 16 镜只占 82 帧。金陵客上唇的 1,720 束髭须按面部三角形上的位置附着。以静止面部为基准，保存每个落点的重心坐标，再将张嘴、圆唇和微笑的变形传给毛发。只在第 2419–2500 帧启用近景版本。检查时也要看前后两帧切换，避免两套毛发同时出现。

[表演时码](../../huxin/animation/guest.py) · [胡须绑定](../../huxin/animation/whiskers.py) · [逐帧检查](../../huxin/animation/audit_edit.py) · [温和版对白](https://github.com/zhaqian21/westlake-snow/releases/download/v1.0.0/Huxin_Guest_Revised.mp4)

## 席间的三个节拍

按原文的“三大白”，三次斟饮分别落在不同的手势和视线上。斟满时刻依次为第 2731、2927、3139 帧。改动作时同步检查杯口与手指、酒面可见性以及三个不同的注酒音段。

[完整分镜](../storyboard/) · [原始创作设想](../history/创作提示词.md) · [考据与推定](../history/美术与考据.md) · [在工程里替换一段](studio.md)
