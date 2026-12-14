# SPDX-License-Identifier: GPL-3.0-or-later
group('05  |  北山街   •   West Lake Heritage')
def roof(name,r,h,eaves,mat,par=None,n=8,z0=0,rotation=pi/8,sweep=.075):
 rings=[]
 for u in (0,.18,.58,.86,1.0):
  rr=r*(.1+.9*u)
  ring=[]
  for i in range(n*6):
   a=(i//6)*2*pi/n+rotation
   t=(i%6)/6
   ring.append((rr*((1-t)*cos(a)+t*cos(a+2*pi/n)),rr*((1-t)*sin(a)+t*sin(a+2*pi/n)),z0+h*(1-u)**1.9+eaves*u*u*(t*2-1)**4))
  rings.append(ring)
 rings.append([(x,y,z-sweep) for x,y,z in rings[-1]])
 return loft(name,rings,mat,par)
def pagoda():
 global G
 rootp=empty('保俶塔   •   Baochu Pagoda',(6.736,443.779,61.55))
 revolve('基座',(0,0,0),[(-7,6),(0,5.8),(.5,5),(2,4.7),(2.32,4.95),(2.82,4.65)],trim,rootp,8,ang=pi/8)
 batch=Batch()
 for j in range(7):
  z=2.82+6.05*j;r=4.03-.338*j
  revolve('砖塔 | 第%d层'%(j+1),(0,0,z),[(0,r),(.5,r),(.65,r-.17),(4.69,r-.33),(4.89,r-.13),(5.05,r-.12),(5.32,r+.23),(5.54,r+.3),(5.65,r+.44),(6.05,r-.16)],stone,rootp,8,ang=pi/8)
  revolve('飞檐 • Slate',(0,0,z+5.52),[(0,r+.51),(.18,r+.53),(.38,r+.21)],tiles,rootp,8,ang=pi/8)
  revolve('檐雪',(0,0,z+5.71),[(0,r+.51),(.29,r+.1),(.35,r-.1)],snow,rootp,8,ang=pi/8)
  for a in [0,pi/2,pi,3*pi/2]:
   pt=(r-.219)*cos(pi/8);w1=.18*r
   verts=[(x*cos(a)-pt*sin(a),x*sin(a)+pt*cos(a),z+zz) for x,zz in [(-w1,1),(w1,1),(w1,3.48),(0,4.08),(-w1,3.48)]]
   batch.add(verts,[(0,4,3,2,1)],tiles)
 batch.finish('塔窗',par=rootp)
 roof('宝顶',2.55,2.2,.16,snow,rootp,z0=45.25)
 revolve('塔刹',(0,0,47),[(0,.94),(.72,.76),(1.25,.96),(2,.43),(4.3,.18),(4.68,.36),(5,.2),(7.6,.043)],metal,rootp,10)
def chinese_home(pav=False,variant=0):
 global G
 save,src=kit('水榭' if pav else '江南民居 %d'%variant)
 key0=empty('Timber')
 box('石基',(0,0,-.94),(12,7.7,2.27),trim,b=.04)
 h=4 if pav else 4.5+(variant%2)*2.5
 if pav:
  for side in [-1,1]:
   col=revolve('圆柱',(-5.35,side*3.1,.1),[(0,.234),(h,.199)],wood,n=10)
   array(col,5,(2.675,0,0))
   box('雀替',(0,side*3.1,h-.32),(12,.26,.56),wood)
   box('栏杆',(0,side*3.1,.92),(11,.095,.09),wood)
   post=box('栏杆 • Baluster',(-5.3,side*3.1,.54),(.045,.06,.75),wood)
   array(post,38,(.286,0,0))
 else:
  box('粉墙',(0,0,h/2),(11.32,6.64,h),housemat)
  for side in [-1,1]:
   windows=box('木窗',(-4.25,side*3.34,h-1.8),(1.76,.14,2.06),tiles)
   array(windows,5,(2.12,0,0))
   shoji=box('窗格',(-4.86,side*3.42,h-1.8),(.21,.05,1.8),wood if variant!=2 else paper)
   array(shoji,4,(.383,0,0));array(shoji,5,(2.12,0,0))
 box('檐枋',(0,0,h),(12.3,7.26,.4),tiles)
 # sill and curved hipped eaves
 ang=pi/4
 ro=roof('江南 • 瓦',6.76,3.3,1.1 if pav else .46,tiles,n=4,z0=h+.15,rotation=ang,sweep=.23);ro.scale.x=1.51
 ro=roof('江南 • 雪',6.83,3.3,1.1 if pav else .46,snow,n=4,z0=h+.34,rotation=ang,sweep=.175);ro.scale.x=1.51
 if pav:
  ro=roof('重檐',4.63,2.4,1,snow,n=4,z0=h+2.08,rotation=ang,sweep=.21);ro.scale.x=1.22
  revolve('攒尖',(0,0,h+4.46),[(0,.41),(.5,.27),(1.4,.04)],metal,n=8)
 else:
  box('正脊',(0,0,h+3.56),(3.87,.28,.27),trim,b=.06)
 G=save;return src
pagoda()
pav=chinese_home(True)
instance('断桥 • 水榭',pav,(74,14,1.285),.88,-.45)
homes=[chinese_home(False,i) for i in range(3)]
for x,y,z,dx,dy,ang in places['buildings']:
 instance('Houses',rng.choice(homes),(x,y,z-.4),(min(3,dx/13.5),min(2.62,dy/9),R(.76,1.35)),ang)
for xyz in [(-324,370,16),(-824,471,24),(-1011,343,11),(-1113,91,21)]:
 instance('亭',pav,xyz,1.18,.1)
group('06  |  木舟   •   Sculling boat')
boat=empty('Boat')
def vessel():
 sect=[]
 for x in np.linspace(-4.37,4.37,33):
  t=x/4.37;w=(1-.79*t**4)*1.03;z=.31*abs(t)**3
  sect.append([(x,y*w,z+h) for y,h in [(-.94,.52),(-1,.42),(-.88,-.04),(-.51,-.35),(.51,-.35),(.88,-.04),(1,.42),(.94,.52)]])
 loft('杉木船体',sect,hullmat,boat,.034)
 rail('舷缘',[[ring[i] for ring in sect] for i in (0,-1)],.05,wood,boat)
 box('木舱',(-.3,0,.54),(5.35,1.68,.22),wood,boat,.07)
 for side in [-1,1]:
  o=box('篷柱',(-2.44,side*.773,1.2),(.052,.052,1.35),wood,boat)
  array(o,5,(1.14,0,0))
  box('靠背',(-.14,side*.78,.876),(4.62,.07,.342),wood,boat)
  box('舷 • Shadows',(-.14,side*.767,.884),(4.02,.072,.143),tiles,boat)
 for z,m in [(1.83,tiles),(1.913,snow)]:
  profile=[(y,z+.36*(1-(y/1.05)**2)) for y in np.linspace(-1.08,1.08,17)]
  roof0=loft('篷顶',[[(x,y,h) for y,h in profile]+[(x,y,h-.092) for y,h in profile[::-1]] for x in [-2.8,2.44]],m,boat,.016)
  for side in [-1,1]:
   rail('篷边',[[(side*2.62-.18,y,h+.016) for y,h in profile]],.028,wood,boat)
 revolve('艄公 • 棉衣',(-3.34,.12,.58),[(0,.11),(.65,.145),(.7,.23),(1.19,.214),(1.31,.125)],tiles,boat,n=10)
 revolve('斗笠',(-3.34,.12,1.89),[(0,.14),(.19,.14),(.22,.37),(.37,.06)],hullmat,boat)
 oar=empty('摇橹',(-3.56,-.34,1.16),boat)
 rail('橹 • Sweep',[[(-3.1,-1.06,-1.48,.95),(-2.46,-.98,-1.07,1.6),(0,0,0,.65),(.59,.25,.32,.6)]],.065,wood,oar)
 for f in range(1,726,4):
  t=(f-1)/24
  key(boat,f,'location',boattr(t));key(boat,f,'rotation_euler',(.014*sin(t*2.4),.008*sin(1.93*t),atan2(.25,1.16)+.006*cos(t*2)))
  key(oar,f,'rotation_euler',(.07*cos(2*t),.06*sin(4*t),.28*sin(2*t)))
vessel()
group('07  |  Bridge lamps')
def lampkit():
 global G
 gg,L=kit('花灯 • Bronze')
 revolve('灯座',(0,0,0),[(0,.199),(.15,.19),(.22,.152),(.7,.105),(.78,.133),(.85,.083),(1,.056),(2.68,.044),(2.77,.082),(2.81,.06),(2.94,.164)],metal,n=12)
 revolve('琉璃灯罩',(0,0,2.94),[(0,.17),(.51,.265)],glass,n=6)
 rail('筋', [[(cos(a)*.18,sin(a)*.18,2.94),(cos(a)*.27,sin(a)*.27,3.47)] for a in np.linspace(0,2*pi,7)[:-1]],.019,metal)
 revolve('铜盖',(0,0,3.448),[(0,.326),(.046,.331),(.188,.072)],metal,n=6)
 revolve('霜',(0,0,3.496),[(0,.331),(.161,.059)],snow,n=6)
 revolve('灯尖',(0,0,3.587),[(0,.058),(.081,.073),(.138,.03),(.165,.016)],metal,n=10)
 G=gg;return L
L=lampkit()
for side in [-1,1]:
 for x in [-51,-34,-17,0,17,34,51]:
  instance('桥灯',L,(x,side*3.654,deck(x)+.039),1,pi/6)
  box('栏柱',(x,side*4.115,deck(x)+.496),(.42,.53,.919),trim,b=.035)
  box('柱头雪',(x,side*4.115,deck(x)+.976),(.45,.527,.097),snow,b=.04)
 for j in range(20):instance('堤灯',L,(-74-j*20,2+side*6.02,1.28),1.1)

