# SPDX-License-Identifier: GPL-3.0-or-later
"""Timber, ceramic ware, handheld heater, lanterns and wine warmer."""
from core import *
def palette():
 global _palette
 if '_palette' in globals():return _palette
 m=NS()
 m.darkwood=mapped('木 • 乌褐','oak_veneer_01','59392a',1.5,.51,.61,.27,.0016,stretch=(.4,2.3,2.3),coat=.13)
 m.wood=mapped('木 • 柏','rough_wood','b48a66',1.14,.54,.86,.42,.004,stretch=(.55,1.3,1.4))
 m.wetwood=mapped('木 • 沾水','weathered_brown_planks','7a563b',.77,.32,.77,.6,.007,coat=.23)
 m.bark=mapped('木 • 湿枝','rough_wood','674d3b',.72,.57,.86,.39,.007,stretch=(3,3,.5))
 m.red=mapped('漆 • 赭','lacquered_cherry_wood','8a3f28',1.31,.47,.48,.32,.002,stretch=(1,1,.37),coat=.16)
 m.black=mapped('漆 • 玄','oak_veneer_01','272321',1.92,.39,.63,.26,.0016,coat=.3)
 m.rail=mapped('石 • 阑干','japanese_stone_wall','c4bfb0',.32,.69,.47,.52,.007)
 m.step=mapped('石 • 临水','stone_block_wall','92928d',.4,.59,.6,.5,.008,coat=.21)
 m.wall=mapped('石 • 岛基','stone_wall_05','c3beb0',.34,.72,.78,.67,.023)
 m.rock=mapped('石 • 太湖','japanese_stone_wall','857e71',.41,.76,.68,.7,.043)
 m.ice=patina('冰 • 檐滴','c4d6dc',.21,.22,scale=72,d=.001,coat=.4)
 m.snow=mapped('雪 • 新积','snow_02','edf4fc',.41,.77,.53,.35,.024)
 m.powder=patina('雪 • 翻卷','e2e9ed',.73,scale=47,d=.007,amount=.23)
 m.melt=patina('雪 • 压实','85939a',.45,scale=17,d=.017,amount=.63,coat=.13)
 m.brass=patina('铜 • 旧鎏','d6a749',.36,.81,scale=51,d=.0016,amount=.57)
 m.bronze=mapped('铜 • 褐锈','rusty_metal_03','9b623d',2.82,.34,.47,.38,.0017,metal=.71,coat=.15)
 m.iron=mapped('铁 • 炉','rusty_metal_03','38312c',3.56,.46,.71,.34,.0024,metal=.67)
 m.gilt=patina('金 • 沥粉','d1a05c',.34,.65,scale=132,d=.001,amount=.55)
 m.blue=patina('彩 • 石青','294046',.52,scale=44,d=.002)
 m.green=patina('彩 • 石绿','336861',.59,scale=63,d=.002)
 m.tile=patina('瓦 • 青灰','323939',.56,scale=22,d=.004)
 m.rope=patina('索 • 麻','98734b',.76,scale=270,d=.001,amount=.41,sheen=.21)
 m.porcelain=patina('釉 • 白地','e5e7db',.185,scale=188,d=.00013,amount=.09,coat=.38)
 m.cobalt=patina('釉 • 青花','1d3977',.22,scale=160,d=.00025,amount=.45,coat=.3)
 m.felt=cloth('毡 • 深赭','63372d',2,.002)
 m.felt2=cloth('毡 • 赭黑','331f20',0,.0014)
 m.edge=cloth('毡 • 织边','bd8c53',1)
 m.coal=patina('炭 • 余灰','453635',.76,scale=77,d=.003,amount=.87)
 m.ember=newmat('炭 • 明火','ff5212',.52,glow=1.37)
 m.fire=newmat('芯 • 炽热','ffab45',.5,glow=5.7)
 m.paper=newmat('纸 • 透火','ffc77a',.7,glow=1.7)
 m.liquor=newmat('酒 • 绍色','c9954b',.092,coat=.47)
 t,p=tp(m.liquor);p.inputs['IOR'].default_value=1.35;p.inputs['Transmission Weight'].default_value=.61
 _palette=m;return m
def cable(name,pts,r,mat,par,twist=38):
 # three true helical strands about a resampled polyline, with transported frames
 from mathutils import geometry
 path=[V(p) for p in pts];ds=np.cumsum([0]+[(b-a).length for a,b in zip(path,path[1:])])
 paths=[[],[],[]];L=ds[-1]
 a=None
 for d in np.linspace(0,L,min(2800,max(10,int(L*twist*9)))):
  i=min(len(path)-2,max(0,int(np.searchsorted(ds,d))-1))
  pp=path[i].lerp(path[i+1],(d-ds[i])/max(.000001,ds[i+1]-ds[i]))
  t=norm(path[i+1]-path[i]);a=(t.orthogonal().normalized() if a is None else (a-t*t.dot(a)).normalized());b=t.cross(a)
  for j in range(3):
   u=d*tau*twist+j*tau/3
   paths[j].append(pp+(a*cos(u)+b*sin(u))*r*.5)
 return strands(name,paths,.55*r,mat,par,0,res=0)
def lattice_lamp(par,pt,scale=1,energy=7.5,hang=False):
 m=palette();p=pivot('笼灯 • 竹骨',par,pt);p.scale=(scale,)*3
 for z in [.012,.307]:
  cyl('灯座',(0,0,z),.094,.024,m.black,p,b=.003,n=8)
  cyl('灯座 • 铜包',(0,0,z+.012),.089,.004,m.brass,p,b=.0008,n=8)
 ring('素纸 • 柔光',[(.021,.079),(.041,.09),(.269,.09),(.296,.079)],m.paper,p,n=8,smooth=False)
 ribs=Batch([m.darkwood,m.brass])
 for i in range(8):
  a=tau*i/8;x=sin(a);y=-cos(a)
  ribs.stick((.09*x,.09*y,.02),(.09*x,.09*y,.297),.0058,0,6)
  for z in [.046,.066,.249,.27]:
   b=a+tau/8
   ribs.stick((.091*x,.091*y,z),(.091*sin(b),-.091*cos(b),z),.0025,0,5)
  for z,d in [(.066,.019),(.249,-.019)]:
   b=a+tau/8
   for u in (0,1):
    ribs.stick((.092*x,.092*y,z) if not u else (.092*sin(b),-.092*cos(b),z),(.0855*sin(a+pi/8),-.0855*cos(a+pi/8),z+d),.0018,1,5)
 ribs.finish('灯棂',p)
 lathe('灯 • 顶',(0,0,.319),[(0,.063),(.013,.065),(.02,.04),(.025,.024),(.04,.02)],m.bronze,p,24)
 tor('提环',(0,0,.389),.043,.004,m.brass,p,rad(90,0,0))
 if hang:cord('悬索',[(0,0,.43),(0,0,.93)],.0045,m.rope,p)
 # an exterior line source approximates transmission through the paper
 for i in [-1,1]:
  q=light('灯晕 • 暖纸',(0,.139*i,.162),energy*.5,'ffb764',.084,p)
  for t in np.arange(0,180,.69):kf(q.data,'energy',float(t),energy*.5*(1+.026*sin(t*6)+.023*sin(t*8.3)))
 return p
def warmer(par,pt,big=False):
 m=palette();p=pivot('温酒 • 亭炉' if big else '暖手 • 舟炉',par,pt)
 if not big:p.scale=(.79,)*3
 cyl('炉盘',(0,0,.012),.172,.024,m.darkwood,p,b=.008,n=48)
 for i in range(3):
  a=tau*i/3
  ell('兽足',(.106*sin(a),-.106*cos(a),.052),(.024,.024,.043),m.bronze,p)
 base=m.iron if big else m.bronze
 lathe('炉腹',(0,0,0),[(.051,.081),(.054,.091),(.077,.139),(.132,.157),(.18,.142),(.193,.138),(.2,.147),(.212,.147),(.215,.13),(.2,.122),(.15,.12),(.134,.007)],base,p,60)
 for z,w,d in [(.043,.089,.004),(.081,.129,.003),(.089,.136,.002),(.18,.14,.004),(.21,.144,.004)]:
  tor('弦纹',(0,0,z),w,d,m.bronze if big else m.brass,p)
 for j in range(18):
  a=tau*(j+.5)/18
  pos=(.151*sin(a),-.151*cos(a),.131)
  ell('风眼',pos,(.009,.0035,.014),m.ember,p,rot=(0,0,a),n=10)
  b=tor('风眼 • 镶口',pos,.0103,.0028,m.bronze,p,(pi/2,0,a),n=18,m=6);b.scale.y=1.4
 for sign in (-1,1):
  tor('耳环',(.162*sign,0,.171),.028,.0049,m.bronze,p,rad(0,90,0),n=24)
  ell('耳钉',(.142*sign,0,.178),(.021,.014,.013),m.brass,p)
 cyl('炉 • 炽心',(0,0,.175),.123,.014,m.ember,p,n=42)
 from brazier import embers
 embers(p)
 if big:
  for j in range(3):
   a=tau*j/3
   rod('锅支',(.133*cos(a),.133*sin(a),.202),(.088*cos(a),.088*sin(a),.255),.009,m.iron,p,n=12)
  lathe('烫壶 • 水浴',(0,0,.235),[(0,.061),(.01,.093),(.063,.119),(.105,.115),(.109,.121),(.114,.12),(.116,.109),(.058,.1),(.053,.011)],m.bronze,p,n=44)
  cyl('热水',(0,0,.325),.107,.002,m.liquor,p,n=42)
  for j in [-1,1]:tor('水浴 • 耳',(j*.113,0,.315),.025,.004,m.brass,p,rot=rad(0,90,0),n=24)
 q=light('炭火 • 照袖',(0,-.029,.257 if not big else .231),2.32 if big else 3.74,'ff712d',.058,p)
 for t in np.arange(0,180,.41):
  kf(q.data,'energy',float(t),(2.32 if big else 3.74)*(.94+.08*sin(t*6+.2)+.13*sin(t*9.5)+.062*cos(t*3.98)))
 return p
def winecup(par,name='白',scale=1):
 m=palette();p=pivot('青花 • '+name,par);p.scale=(scale,)*3
 # origin at mid-height. The high rim meets the lower lip as the bowl tilts.
 profile=[(-.044,.018),(-.044,.028),(-.04,.029),(-.034,.026),(-.032,.026),(-.029,.036),(-.020,.045),(-.002,.052),(.022,.055),(.034,.057),(.038,.058),(.039,.0575),(.039,.055),(.036,.054),(.019,.052),(-.004,.048),(-.018,.041),(-.024,.029),(-.024,.007)]
 from china import ceramic_bowl
 ceramic_bowl(p,profile,m.porcelain)
 wine=cyl('酒面',(0,0,.018),.051,.0016,m.liquor,p,b=.0004,n=44)
 return p,wine
def pot(par):
 m=palette();p=pivot('执壶 • 温酒',par)
 lathe('壶身',(0,0,0),[(.002,.028),(.003,.048),(.011,.048),(.016,.041),(.034,.067),(.065,.079),(.097,.076),(.134,.062),(.162,.035),(.19,.027),(.204,.03),(.208,.037),(.212,.035),(.215,.03)],m.porcelain,p,48)
 for z,w in [(.01,.047),(.025,.054),(.046,.072),(.051,.074),(.106,.073),(.112,.071),(.185,.028),(.202,.03)]:
  tor('壶 • 青花双线',(0,0,z),w,.0016,m.cobalt,p)
 lathe('壶盖',(0,0,.21),[(0,.039),(.006,.041),(.009,.038),(.015,.024),(.021,.01),(.024,.007)],m.porcelain,p,36)
 ell('钮',(0,0,.238),.011,m.cobalt,p)
 cord('流',[(.049,0,.064,1.61),(.097,0,.081,1.22),(.106,0,.137,.97),(.125,0,.178,.86),(.158,0,.191,.62)],.016,m.porcelain,p,7)
 tor('壶嘴',(.158,0,.191),.009,.0018,m.cobalt,p,rot=(0,1.17,0),n=24)
 cyl('壶口',(.1585,0,.191),.008,.001,m.black,p,rot=(0,1.17,0),n=16)
 cord('执柄',[(-.042,0,.041),(-.108,0,.051),(-.114,0,.125),(-.086,0,.182),(-.024,0,.174)],.0098,m.porcelain,p,6)
 paths=[]
 for j in range(9):
  a=tau*j/9
  for sign in (-1,1):
   paths.append([((.0773-.0004*cos(t*4))*cos(a+sign*.161*sin(t*pi)),(.0773-.0004*cos(t*4))*sin(a+sign*.161*sin(t*pi)),.063+.035*t,1.-.66*t) for t in np.linspace(0,1,11)])
 strands('缠枝 • 瓷',paths,.0025,m.cobalt,p,res=1)
 return p

def layout(par):
 m=palette()
 # Ground textiles. Seat ridges and the selvage remain visible along the short sides.
 for x,y,w,h,clr,az in [(0,.065,2.61,1.98,m.felt,-.025),(-.865,.01,.85,.89,m.felt2,.083),(.855,-.018,.89,.83,m.felt2,-.043)]:
  z=-.014 if w>1 else .002
  p=pivot('毡 • 席',par,(x,y,z),(0,0,az))
  box('铺毡',(0,0,0),(w,h,.026),clr,p,b=.012,n=3)
  for j in [-1,1]:
   for off,d in zip([.031,.043,.082,.092],[.004,.003,.008,.003]):
    box('经线',(j*(w*.5-off),0,.014),(d,h-.012,.002),m.edge,p,b=.0007)
    box('纬线',(0,j*(h*.5-off),.014),(w-.012,d,.002),m.edge,p,b=.0007)
   if w>1:
    r=rng('fringe');paths=[]
    for i in range(154):
     v=lerp(-w*.49,w*.49,i/153)
     paths.append([(v,j*(h*.5-.015),.004),(v+.01*sin(i),j*h*.5,.002),(v+r.uniform(-.013,.013),j*(h*.5+r.uniform(.027,.07)),-.009)])
    strands('毡穗',paths,.0026,m.felt,p,2,res=0)
 t=pivot('矮几',par,(0,-.026,0))
 box('几面',(0,0,.225),(.805,.46,.044),m.darkwood,t,.009,n=3)
 box('几 • 镶面',(0,0,.248),(.741,.398,.008),m.red,t,.004)
 for j in [-1,1]:
  for i in [-1,1]:
   leg=(.337*i,.176*j,0)
   ring('足',[(0,.035),(.012,.034),(.024,.026),(.037,.029),(.173,.029),(.199,.039),(.214,.038)],m.darkwood,t,leg,(0,0,pi*.25),n=4,sub=0,smooth=False)
  for z,w,mat in [(.191,.045,m.darkwood),(.218,.007,m.bronze)]:
   box('牙条',(0,.182*j,z),(.694,.038,w),mat,t,.003)
   box('牙条 • 短',(.345*j,0,z),(.038,.36,w),mat,t,.003)
   for i in [-1,1]:
    cord('壸门',[(i*.331,.177*j,.076),(i*.339,.179*j,.151),(i*.254,.182*j,.138),(i*.187,.182*j,.179),(0,.182*j,.17)],.012,m.darkwood,t)
 # Dish of pine kernels
 dish=pivot('小碟',t,(-.193,-.11,.254))
 lathe('白瓷碟',(0,0,0),[(0,.05),(.009,.058),(.025,.091),(.029,.09),(.013,.058),(.009,.03)],m.porcelain,dish,n=36,sub=1)
 tor('碟 • 弦',(0,0,.025),.088,.0015,m.cobalt,dish)
 r=rng(271);nut=patina('果 • 松仁','b47e43',.57,scale=81,d=.00054)
 for i in range(21):ell('果',(.047*cos(2.4*i)*sqrt(i/21),.046*sin(2.4*i)*sqrt(i/21),.017+.009*(1-i/21)),(.008,.014,.006),nut,dish,(0,r.random()*.56,r.random()*pi),n=10)
 # lantern is below eyeline at camera left
 return t

