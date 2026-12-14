# SPDX-License-Identifier: GPL-3.0-or-later
"""江南小舟 • chines, caulking, deck, braided rope, scull and low awning."""
from winter import *
DOCK=(15.65,-1320.,0.)
ARRIVE=(-.48,-12.186,0.)
BSEAT=(.446,0,.25)
BMAN=(-1.863,.023,.242)
PIN=V((-2.409,.306,.844))
def shapeX(x):
 u=abs(x)/2.823;w=.763-(.426 if x<0 else .623)*u**2.47
 z=.435+(.234 if x>0 else .134)*u**2.9
 return w,z
def riverboat():
 m=palette();co=group('11  |  一芥   •   木舟')
 base=pivot('分段航迹 • Spline');h=pivot('吃水 • 船体',base)
 v=[float(x) for x in np.linspace(-2.798,2.812,82)]
 # A compound section. Each strake is laid along the changing beam.
 def pos(x,f,sig):
  w,top=shapeX(x);bottom=-.264+.169*(abs(x)/2.79)**3
  return V((x,sig*w*(.636+.364*max(0.,sin(f*1.507))**.81),lerp(bottom,top,f)))
 for sig in [-1,1]:
  for j in range(6):
   v0=j/6;v1=(j+1)/6;rows=[]
   for x in v:
    u=pos(x,v0,sig);w=pos(x,v1,sig);d=V((0,sig*.027,0))
    rows.append([u-d,u,w,w-d])
   a=surf('舷板 • 第%d道'%(j+1),rows,[m.black,m.wetwood,m.wetwood,m.darkwood,m.wood,m.darkwood][j],h,caps=True,flip=sig<0,smooth=False);bevel(a,.004)
   cord('嵌缝 • 油灰',[pos(x,v1,sig) for x in v],.004,m.black,h,0,res=0)
  for i,(t,r,mt) in enumerate([(1,.031,m.black),(.776,.016,m.darkwood),(.855,.012,m.red)]):
   cord('护舷',[pos(x,t,sig) for x in v],r,mt,h,0,res=2)
  r=rng('rime'+str(sig));paths=[]
  for i in range(10):
   x0,x1=r.uniform(-2.76,2.71),r.uniform(.2,.77)
   if abs(x0)<.648:x0+=.91
   paths.append([(*(pos(min(2.793,x0+u*x1),1,sig)+V((0,0,.032))),.15+sin(pi*u)*r.uniform(.56,.96)) for u in np.linspace(0,1,11)])
  strands('舷 • 残雪',paths,.026,m.snow,h,2,res=1)
 bottom=[[pos(x,0,-1),pos(x,0,1)] for x in v]
 solid(surf('龙骨 • 杉底',bottom,m.wetwood,h,cycle=False,flip=True),.026)
 for x in [-2.796,2.804]:
  rows=[]
  for k in np.linspace(0,1,12):rows.append([pos(x,k,-1),pos(x,k,1)])
  a=surf('艏封板' if x>0 else '艉封板',rows,m.darkwood,h,cycle=False,flip=x<0)
  solid(a,.041);bevel(a,.009)
  w,z=shapeX(x)
  box('艏枋',(x,0,z),(.092,2*w+.059,.068),m.black,h,.014)
  box('积雪',(x,0,z+.046),(.085,2*w+.061,.038),m.snow,h,.017)
 b=Batch([m.darkwood,m.wetwood,m.wood,m.black,m.bronze,m.iron])
 for x in np.linspace(-2.687,2.69,17):
  w,z=shapeX(x)
  b.box((x,0,.083),(.094,1.82*w,.088),0)
  for sig in [-1,1]:
   p=pos(x,.434,sig);q=pos(x,1,sig)
   b.stick(p-V((0,sig*.039,.0)),q-V((0,sig*.039,0)),.034,0,6)
   b.stick(q,q+V((0,sig*.013,0)),.009,5,8)
 for j in range(38):
  x=-2.594+j*.14;w,z=shapeX(x)
  b.box((x,0,.133),(.135,w*1.83,.044),1 if j%5 else 2)
  for i in [-1,1]:b.stick((x,i*w*.802,.147),(x,i*w*.802,.157),.006,5,8)
 for x in [-2.26,-1.85,-1.48,.434,1.991]:
  w,z=shapeX(x)
  b.box((x,0,.198),(.299,w*1.81,.085),2)
 for i in [-1,1]:
  for x in [-2.331,2.199]:
   w,z=shapeX(x);p=(x,w*i*.949,z)
   b.stick((x,w*i*.938,z-.122),(x,w*i*.941,z+.104),.032,1,10)
   b.stick((x,w*i*.939,z+.069),(x,w*i*.945,z+.081),.043,4,10)
 b.finish('横舱板 • 肋材与销',h,.005)
 for x in [-1.851,2.15]:
  w,z=shapeX(x);box('夹舱',(x,0,.188),(.899,w*1.65,.093),m.wetwood,h,.012)
 for j in range(7):
  rr=rng(57+j);x=rr.uniform(1.72,2.39);patch(h,'草雪',(x,rr.uniform(-.27,.27),.24),.223,.134,.036,m.snow,384+j)
 box('舟客 • 木蒲座',(.446,0,.197),(.69,1.19,.092),m.wood,h,.019)
 box('褥',(.446,0,.24),(.719,.968,.033),m.felt2,h,.013)
 # Two narrow bamboo hoops; a cut reed mat tied over the stern baggage only.
 slats=Batch([m.darkwood,m.rope,m.wood])
 for x in [-1.249,-1.162,-.762,-.414,-.342]:
  cord('篷 • 竹骨',[(x,.625*sin(a),.391+.593*cos(a)) for a in np.linspace(-pi/2,pi/2,26)],.019,m.darkwood,h,2)
 rows=[]
 for x in np.linspace(-1.218,-.382,14):
  rows.append([(x,.63*sin(a),.399+.607*cos(a)-.019*sin((x+1.218)*pi/.836)**2) for a in np.linspace(-1.46,1.46,34)])
 cover=surf('篷 • 箬席',rows,cloth('箬篷','785d38',0,.003),h,cycle=False,flip=True);solid(cover,.012)
 for a in np.linspace(-1.43,1.43,77):
  slats.stick((-1.22,.632*sin(a),.402+.606*cos(a)),(-.382,.632*sin(a),.402+.606*cos(a)),.007,1 if cos(7*a)>.6 else 0,5)
 slats.finish('篾条',h)
 for x in [-1.173,-.793,-.431]:
  cord('篷绳',[(x,.652*sin(a),.4+.623*cos(a)) for a in np.linspace(-1.54,1.54,29)],.0103,m.rope,h,3)
 rows=[]
 for i,x in enumerate(np.linspace(-1.235,-.368,18)):
  rows.append([(x+.008*sin(a*19+i*.4),.645*sin(a),.433+.641*cos(a)+.010*sin(11*x+3*a)+.004*cos(45*a)) for a in np.linspace(-.74+.12*sin(15*x),.77+.089*sin(23*x),21)])
 blanket=surf('篷 • 积雪',rows,m.snow,h,cycle=False,flip=True);solid(blanket,.036);bevel(blanket,.015)
 # coiled hemp cable
 pts=[]
 for t in np.linspace(0,10.6*pi,152):
  rr=.083+.0028*t;pts.append((1.904+rr*sin(t),-.194+rr*cos(t),.26+.0034*cos(1.21*t)))
 pts.extend([(2.165,-.279,.279),(2.218,-.469,.564),(2.167,-.449,.644),(2.109,-.355,.413)])
 cable('缆 • 搓麻',pts,.012,m.rope,h,22)
 heater=warmer(h,(1.044,.053,.16))
 for x,y in [(-.098,.491),(2.147,.287),(-2.28,-.366)]:
  ell('系缆 • 环座',(x,y,.356),(.047,.043,.023),m.iron,h)
 # sculling pivot fixed to aft starboard cleat
 rod('橹支 • 桩',(-2.409,.306,.238),PIN,.045,m.wood,h,n=14,bev=.004)
 tor('橹支 • 环',PIN,.063,.011,m.bronze,h,rot=rad(0,90,0))
 oar=pivot('橹 • 轴',h,PIN)
 rod('橹 • 柄',(-1.882,0,0),(.651,0,0),.031,m.wood,oar,n=22,bev=.003)
 rod('橹 • 手把',(.631,0,0),(1.117,0,0),.021,m.darkwood,oar,n=24,bev=.002)
 for x in [-.093,-.069,-.044,.071,.101,.598,.623]:
  tor('箍',(x,0,0),.032,.005,m.rope,oar,rot=rad(0,90,0),n=18,m=5)
 rows=[]
 for x,w in [(-2.69,.061),(-2.64,.089),(-2.32,.101),(-1.889,.085),(-1.45,.047),(-1.29,.023)]:
  rows.append([(x,w*cos(t),.022*sin(t)) for t in np.linspace(0,tau,14,endpoint=False)])
 for x in [.873,.893,1.064,1.08]:tor('手把 • 缠索',(x,0,0),.022,.0026,m.rope,oar,rot=rad(0,90,0),n=18,m=5)
 a=surf('橹 • 叶',rows,m.wetwood,oar,caps=True,sub=1)
 return NS(base=base,root=h,heater=heater,oar=oar,co=co)

def wharf():
 from island import tiles,stones
 m=palette();co=group('10  |  十锦塘   •   水埠')
 par=pivot('临湖 • 住处',None,DOCK,rad(0,0,90))
 b=Batch([m.wetwood,m.wood,m.bark,m.darkwood,m.brass,m.iron,m.step,m.rail,m.wall])
 for x in (-2.95,-1.87,-.87,.69,1.94):
  b.box((x,-1.754,.298),(.174,1.923,.188),0)
  for y in (-.989,-2.54):
   h=.771 if x==-1.87 and y==-.989 else .798 if x in (-2.95,1.94) else .45
   b.stick((x,y,-.374),(x,y,h),.111,2,12,.087)
   if h>.5:
    b.stick((x,y,h-.129),(x,y,h-.086),.092,5,12)
    patch(par,'埠 • 桩雪',(x,y,h),.095,.095,.057,m.powder,int(x*14),True)
 for j in range(10):
  y=-.916-j*.179;b.box((-.477,y,.429),(5.212,.175,.083),1 if j%3 else 0)
  for x in (-2.971,-1.832,-.923,.666,1.93):b.stick((x,y,.466),(x,y,.474),.009,5,8)
 for j in range(6):
  h=.604+.14*j;y=-2.76-.382*j
  b.box((.084,y,(h-.12)*.5),(3.25,.388,.12+h),8)
  b.box((.084,y,h-.057),(3.28,.405,.121),6)
  for sig in [-1,1]:
   b.box((.084+1.59*sig,y,h+.029),(.204,.397,.186),7)
   patch(par,'阶 • 积雪',(.084+1.36*sig,y,h+.006),.456,.188,.078,m.snow,sig*631-j,True)
 b.box((0,-6.68,.505),(12.06,4.08,1.39),8)
 b.box((0,-6.665,1.277),(12.13,4.12,.159),6)
 for i in range(28):
  b.box(((i-13.5)*.429,-6.69,1.357),(.422,4.06,.032),7 if i%4 else 6)
  if abs(i-13.5)>4:
   b.box(((i-13.5)*.429,-4.63,1.244),(.42,.091,.374),6)
 # timbered waterside lodge on the causeway
 plaster=patina('垩 • 粉壁','beb8a8',.78,scale=1.26,d=.012,amount=.51)
 panel=newmat('窗 • 夜读','ffae56',.57,glow=.51)
 box('粉壁 • 门内',(0,-9.611,2.866),(10.163,4.897,3.119),plaster,par,.037)
 for j,x in enumerate([-4.8,-2.4,0,2.4,4.8]):
  b.stick((x,-5.491,1.372),(x,-5.491,4.252),.118,3,20,.113)
  b.stick((x,-5.491,1.366),(x,-5.491,1.579),.159,6,12,.154)
  b.stick((x,-7.097,1.372),(x,-7.097,4.263),.097,3,16)
  for k in [1,2]:
   b.box((x,-5.648,3.88+.13*k),(.45*k,.49,.141),3)
  if j<4:
   xc=x+1.2
   box('纸窗 • 微明',(xc,-7.068,2.705),(1.922,.073,1.717),panel if j in [0,2] else plaster,par,.003)
   for dx in np.linspace(-.981,.981,13):
    b.box((xc+dx,-6.996,2.71),(.046,.083,1.808),3)
   for z in (1.798,1.928,2.076,2.412,2.846,3.346,3.551,3.642):
    b.box((xc,-6.997,z),(2.026,.069,.043),3)
   for dx in np.linspace(-.89,.89,6):b.box((xc+dx,-6.964,1.627),(.337,.104,.499),3)
 for y in (-5.492,-6.967):
  b.box((0,y,4.069),(10.66,.192,.32),3);b.box((0,y,4.219),(11.38,.241,.092),0)
 for x in np.linspace(-5.632,5.62,35):b.box((x,-7.863,4.38),(.108,5.985,.135),0)
 b.finish('水埠 • 木石',par,.008)
 tiles(pivot('小屋',par,(0,-9.231,0)),6.21,4.58,4.352,1.822,3.36,.033,.442)
 for x in [-3.59,3.72]:lattice_lamp(par,(x,-5.425,3.232),.77,3.95,True)
 for x,y in [(4.73,-4.834),(-4.61,-5.713)]:
  crown(par,(x,y,1.362),7.01 if x>0 else 6.1,int(x*97),(1.15 if x>0 else -1.12,1.68),.73,True)
  stones(par,x,-4.13,18,int(x*193),1.867,1.78)
  for i in range(5):patch(par,'岸 • 新雪',(x*.83+.509*sin(i*3.12),y-.85*cos(i*2.4),1.37),1.63,1.11,.146,m.snow,284*i+int(x*11),True)
 for j in [-1,1]:
  for i in range(3):
   patch(par,'板 • 雪沿',(-.407+1.78*j,-1.217-.486*i,.472),.851,.465,.064,m.snow,i*74+13*j,True)
 # Stamped tracks slowly fill during the time lapse. The board remains wet at the waterline.
 for j in range(6):
  o=ell('旧迹',(.3+.141*(-1)**j,-1.05-.247*j,.4718),(.066,.117,.006),m.melt,par,n=18)
  for t,v in [(0,1),(4.41,.76),(9.9,.21),(12,0)]:kf(o,'scale',t,(.066*v,.117*v,.006))
 patch(par,'板 • 细雪',(.385,-1.621,.471),1.062,.86,.021,m.powder,820,True)
 for i in range(6):
  v0=.609+.14*i
  patch(par,'阶 • 残霰',(.083,-2.761-i*.382,v0),.961,.207,.031,m.powder,22+i,True)
  o=ell('印',((.236 if i%2 else -.085),-2.75-i*.382,v0+.024),(.061,.116,.005),m.step,par,n=16)
  for t,v0a in [(0,1.),(6.,.97),(11,.0)]:kf(o,'scale',t,(.061*v0a,.116*v0a,.005))
 blowsnow(par,(.0,-2.69,2.2),(12.1,9.8,12.1),7)
 # a diagonal branch entering the water shot
 crown(par,(-6.443,-1.426,.217),5.21,726,(2.581,.84),.68,True)
 return NS(root=par,co=co)

