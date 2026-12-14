# SPDX-License-Identifier: GPL-3.0-or-later
"""Secondary lights are aligned to the snow, lamps and brazier in the set."""
from core import *
from island import GY,FLOOR
def bounced(boat,isle,dock):
 co=group('15  |  借雪与炉火  •  摄影灯')
 # varied amber key and cold back edge for the pavilion
 g=isle.stage
 light('灯 • 左侧纸光',(-2.463,-.353,1.152),13.62,'ffc386',.837,g,(.28,.10,.53))
 light('炉 • 近地反照',(-.107,-.72,.468),3.1,'ffc487',.49,g,(-.157,.416,.66))
 light('廊 • 雪面反照',(.43,-3.17,1.788),28.4,'adcbea',2.371,g,(0,0,.72))
 light('疏影 • 轮廓',(.742,2.76,2.45),85.8,'b3d4ff',1.817,g,(0,-.09,.94))
 light('顶 • 栏外银光',(-1.65,-5.2,5.74),115,'c7e0ff',6.25,g,(0,0,1.15))
 light('檐 • 金漆折返',(-1.373,.22,.147),13,'fdb471',.76,g,(0,0,2.9))
 light('窗 • 背光',(-2.699,1.395,1.679),12,'ffcf95',1.1,g,(0,0,.78))
 light('来客 • 银边',(-2.386,-3.241,2.433),25.5,'c5d5e4',1.73,g,(-1.471,-.494,1.289))
 # broad upper sky reaching below the roof edge, dimmed beneath the actors
 light('石栏 • 掠光',(-5.9,-9.7,7.85),186,'d0e2f8',4.2,isle.root,(.9,-1.7,3.7))
 # Controlled lamps reproduce the upward spill from the moving portable heater.
 p=boat.root
 light('舟炉 • 袖面回辉',(1.081,.061,.468),1.65,'ff9e62',.34,p,(.3,0,1.01))
 light('船头 • 雪天侧照',(.38,1.83,2.15),21.9,'c1daff',1.88,p,(-.35,.04,.93))
 light('风口 • 一线冷光',(-1.62,-1.72,2.742),18.5,'94b8df',1.7,p,(-.69,.04,.79))
 light('微光 • 相扶',(.937,.434,1.902),6.76,'b4cdef',1.15,p,(-.143,.284,1.08))
 light('舟尾 • 水光',(-1.019,.512,1.26),5.1,'dfebf8',.91,p,(-1.81,0,1.621))
 # soft eye bounce from the lamp papers; a small controlled catchlight
 eye=light('反光 • 眼光',(-.344,-1.051,1.344),1.91,'ffcc97',.19,g,(-.38,.011,.763));eye.visible_glossy=True
 light('来客 • 眼底余光',(1.974,-.996,1.475),4.07,'b4c8e3',.845,p,(.446,-.102,1.07))
 light('橹 • 受光',(-3.651,.13,1.817),7.75,'bed6e4',1.08,p,(-3.89,.375,.058))
 light('阶下 • 残雪',(1.561,-10.838,2.548),8.3,'cde1f3',1.313,isle.root,(0,-10.561,.83))
 if dock:
  light('门 • 余光',(-1.49,-4.13,2.934),29.8,'ffbf85',1.44,dock.root,(.29,-1.21,.92))
  light('岸 • 雪返',(.4,1.838,3.157),48,'afd2ec',2.96,dock.root,(.087,-2.01,1.164))

