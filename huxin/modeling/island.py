# SPDX-License-Identifier: GPL-3.0-or-later
"""万历清喜阁的虚拟复原。Historical cues and conjectures are listed in the production notebook."""
from objects import *
from winter import crown,patch
GROUND=1.622
FLOOR=1.804
GY=-2.13
GZ=FLOOR+.026
def tiles(par,w,d,z,rise,topX,topY,sweep=.58,small=False):
 m=palette();p=pivot('檐 • 举折',par,(0,0,z))
 # Four panels meet on the same sloping corner curves. Edge position is never 
 # screen-space warped; the pavilion may be inspected from all sides.
 b=Batch([m.darkwood,m.red,m.gilt,m.tile,m.black,m.snow,m.green,m.blue])
 crests=[];lower=[];snow=[];raised=[];ribs=[];beads=[];ice=[]
 rand=rng(round(w*37))
 for k in range(4):
  W,Dp,wt,dt=(w,d,topX,topY) if k%2==0 else (d,w,topY,topX)
  q=Euler((0.,0.,k*pi/2)).to_quaternion()
  def pt(u,v,h=0):
   # horizontal progression u, slope progression v
   t=(abs(u)**5.6);height=rise*(.37*v+.63*v*v)+sweep*t*(1-v)**2.45
   return q@V((u*lerp(W,wt,v),-lerp(Dp,dt,v),h+height))
  # render the timber soffit, field tiles and thin staggered blanket of snow
  nu=int(ceil(W*13));nv=17
  for label,dh,mat in [('檐底 • 望板',-.073,m.darkwood),('瓦垄',0,m.tile),('宿雪',.093,m.snow)]:
   blanket=dh>0
   rows=[]
   for jj in range(nv+1):
    v=jj/nv;row=[]
    for i in range(nu+1):
     u=2*i/nu-1
     if blanket:
      a=(.012*sin(u*48+k)+.008*cos(u*80+k*.9))*(1-v)**14
      add=.013*sin(u*62+v*1.92)*(.76-v*.5)+.009*sin(v*27-u*14)+.008*cos(u*19+v*7)
      row.append(pt(u,.004*(1-v)+v+a,dh+add))
     else:row.append(pt(u,v,dh))
    rows.append(row)
   ro=surf(label,rows,mat,p,cycle=False,flip=dh<0)
   if blanket:solid(ro,.067);bevel(ro,.022)
  for f in [0,.075,.155,.28,.455,.68,.87]:
   ribs.append([pt(u,f,-.117) for u in np.linspace(-1,1,44)])
  # copper-dripped fascia 
  for a,sz,mark in [(-.141,.052,1),(-.098,.043,4),(-.055,.018,2),(-.183,.018,6)]:
   row=[pt(u,-.001,a) for u in np.linspace(-1,1,55)]
   for i,j in zip(row,row[1:]):b.stick(i,j,sz,mark,8)
  n=max(10,round(2*W/.197))
  for i in range(n+1):
   u=-1+2*i/n
   line=[]
   for v in np.linspace(-.029,1,14):
    # most tiles stay nearly parallel to the centre line until meeting a hip
    bound=lerp(W,wt,v)
    uu=np.sign(u)*min(1.,abs(u)*W/max(.002,bound))
    if abs(u)*W>bound+.004:break
    line.append((*pt(uu,v,.024),1-v*.12))
   if len(line)>1:
    crests.append(line);lower.append([(x,y,h-.176,1.) for x,y,h,_ in line])
   n1=pt(u,-.025,.021)
   b.stick(n1+q@V((0,.067,0)),n1-q@V((0,.001,0)),.066,3,12)
   b.stick(n1,n1-q@V((0,.008,0)),.043,4,10)
   if i%2==0:b.stick(n1-q@V((0,.008,0)),n1-q@V((0,.013,0)),.014,2,7)
   if i<n:
    lip=pt(u+1/n,-.012,-.021);b.stick(lip+q@V((.048,.015,.02)),lip-q@V((.048,0,0)),.023,3,6)
   # irregular rime at the drip line
   if rand.random()<.29:
    aa=n1+V((.003,0,.013));L=rand.uniform(.035,.205)
    ice.append([(*aa,1.2),(*(aa-V((0,0,L*.29))),.72),(*(aa-V((.006,0,L))),.02)])
  seam=[pt(1,u,.13) for u in np.linspace(1,-.11,23)]
  seam.append(seam[-1]+q@V((.137,-.137,.14)))
  seam.append(seam[-1]+q@V((.038,-.038,.162)))
  raised.append(seam);snow.append([(v.x,v.y,v.z+.101) for v in seam])
  # gold line follows the upsweep, ending at the corner bell
  n1=pt(1,-.04,-.107);n2=n1-V((0,0,.215))
  b.stick(n1,n2,.009,2)
  b.stick(n2,n2-V((0,0,.096)),.023,2,12,.054)
  b.stick(n2-V((0,0,.09)),n2-V((0,0,.185)),.008,2,6)
 strands('瓦筒 • 墨',crests,.058,m.tile,p,res=1)
 strands('椽 • 飞',lower,.045,m.red,p,res=0)
 strands('檩 • 逐层',ribs,.064,m.darkwood,p,res=0)
 strands('戗脊 • 起翘',raised,.129,m.tile,p,steps=3,res=2)
 strands('盖脊 • 雪',snow,.103,m.snow,p,steps=3,res=2)
 strands('凌 • 水滴',ice,.012,m.ice,p,2,res=0)
 b.finish('瓦当与檐口',p)
 if topY<.1:
  a=topX+.292
  for j,(off,wd,ht,mt) in enumerate([(.043,.44,.19,m.tile),(.18,.32,.13,m.darkwood),(.235,.33,.045,m.brass),(.34,.39,.18,m.tile),(.452,.36,.137,m.snow)]):
   box('正脊',(0,0,rise+off),(2*a,wd,ht),mt,p,min(.041,ht*.16))
  for sig in [-1,1]:
   for i in range(2):
    vs=[(sig*(a+.019),0,rise+.014),(sig*(a+.212),0,rise+.29),(sig*(a+.28),0,rise+.623),(sig*(a+.12),0,rise+.895),(sig*(a-.079),0,rise+.91),(sig*(a-.117),0,rise+.791)]
    cord('吻 • 回卷',[(x,y,z+.081*i,r) for (x,y,z),r in zip(vs,[1.6,1.58,1.,.61,.4,.12])],.138 if i==0 else .072,m.tile if i==0 else m.snow,p,4)
   ell('鸱尾 • 饰',(sig*a,0,rise+.377),(.161,.191,.253),m.tile,p)
   for side0 in [-1,1]:tor('鸱尾 • 鎏',(sig*a,.174*side0,rise+.38),.052,.011,m.gilt,p,rot=rad(90,0,0),n=20)
 return p
def bracket(b,x,y,z,k=1.):
 # simplified bracket clusters, their load path continuous from cap block to purlins.
 def block(dx,dy,dz,w,d,h,idx=0):b.box((x+k*dx,y+k*dy,z+k*dz),(w*k,d*k,h*k),idx)
 block(0,0,0,.416,.416,.193,1)
 block(0,0,.086,.466,.466,.046,2)
 for i in range(3):
  f=.51+i*.32
  for sig in [-1,1]:
   for j in [0,1]:
    v=V((j,1-j,0))*sig;h=V((0,0,z+(.135+.185*i)*k));o=V((x,y,0))+h
    p=o+v*f*.48*k
    b.stick(o,p+V((0,0,.053*k)),.09*k,3 if i%2 else 0,4)
    b.stick(p-V((0,0,.0)),p+v*.1*k+V((0,0,.105*k)),.085*k,1,4)
    b.box(p+V((0,0,.139*k)),(.16*k,.16*k,.125*k),4 if i==1 else 0)
    b.box(p+V((0,0,.201*k)),(.155*k,.155*k,.028*k),2)
def beanwork(par,xx,yy,z0,H,r=.166,upper=False):
 m=palette()
 b=Batch([m.red,m.darkwood,m.gilt,m.blue,m.green,m.black,m.rail,m.brass])
 motifs=[];arches=[]
 for x in xx:
  for y in yy:
   if x not in (xx[0],xx[-1]) and y not in (yy[0],yy[-1]):continue
   loc=(x,y,z0)
   ring('柱础 • 覆盆',[(0,r*1.54),(.055,r*1.57),(.075,r*1.52),(.088,r*1.29),(.119,r*1.29),(.156,r*1.43),(.192,r*1.41),(.238,r*1.12),(.252,r*1.09)],m.rail,par,loc,n=28,sub=1)
   b.stick((x,y,z0+.233),(x,y,z0+H+.207),r,0,40,r*.88)
   for h,sz,mat in [(.252,.03,1),(.277,.013,7),(.31,.068,5),(.349,.014,7),(H-.312,.018,7),(H-.282,.033,3),(H-.243,.016,7)]:
    z=z0+h;b.stick((x,y,z),(x,y,z+sz),r*(1.058 if h<.5 else .958),mat,40)
   bracket(b,x,y,z0+H+.049,.72 if upper else 1.)
 for X,Y,order in [(xx,yy,0),(yy,xx,1)]:
  for sign,edge in zip([-1,1],[Y[0],Y[-1]]):
   def v(x,y,z):return (x,edge+sign*y,z0+H+z) if not order else (edge+sign*y,x,z0+H+z)
   def dims(x,y,z):return (x,y,z) if not order else (y,x,z)
   mid=(X[0]+X[-1])*.5;L0=X[-1]-X[0]
   for z,w,h,idx in [(-.093,.193,.26,0),(-.199,.211,.041,4),(-.154,.215,.013,2),(0,.228,.038,1),(.041,.252,.031,2),(.361,.217,.112,1),(.517,.249,.109,0)]:
    b.box(v(mid,0,z),dims(L0+.31,w,h),idx)
   for x0,x1 in zip(X,X[1:]):
    C=(x0+x1)*.5;l=x1-x0
    b.box(v(C,.114,-.072),dims(l-.352,.031,.142),3)
    for z in [-.126,-.021]:b.box(v(C,.132,z),dims(l-.351,.014,.009),2)
    b.box(v(C,.14,-.072),dims(l*.262,.076,.159),4)
    for sg in (-1,1):
     # carved cloud corbels below beam
     xi=C+sg*(l*.5-.125)
     arches.append([v(xi,.0,-.722),v(xi-sg*.051,0,-.484),v(xi-sg*.272,0,-.46),v(xi-sg*.482,0,-.457),v(xi-sg*.57,0,-.25),v(xi-sg*.825,0,-.215)])
     for j in range(4):
      a=xi-sg*(.129*j+.08);b.box(v(a,0,-.277-j*-.008),dims(.205,.082,.27-j*.041),1)
     for j in range(2):
      xc=C+sg*l*(.29+j*.07)
      motifs.append([v(xc+sg*(.102+.021*sin(t*4))*cos(t),.145,-.073+.037*sin(t*2)) for t in np.linspace(0,tau,30)])
    for j in range(3):
     xc=C+(j-1)*.207
     motifs.append([v(xc+.065*cos(t),.187,-.073+.043*sin(t)) for t in np.linspace(0,tau,18)])
    for j in range(5):
     b.box(v(C+(j-2)*.12,0,.18),dims(.09,.12,.27),0)
 b.finish('立柱 • 梁枋斗栱',par,.006)
 strands('雀替 • 曲',arches,.065,m.red,par,steps=4,res=1)
 strands('贴金 • 云气',motifs,.0068,m.gilt,par,steps=1,res=0)
def railing(par,start,end,z,stone=True,step=1.81,omit_ends=False):
 m=palette();a=V((*start,z));e=V((*end,z));L=(e-a).length;n=max(1,round(L/step))
 p=pivot('石栏' if stone else '平坐 • 勾栏',par,a,(0,0,atan2(e.y-a.y,e.x-a.x)))
 b=Batch([m.rail if stone else m.red,m.step if stone else m.blue,m.snow,m.brass]);h=.77 if stone else .692
 for i in range(n+1):
  if omit_ends and i in (0,n):continue
  x=L*i/n
  for k,w,sz in [(0,.218,.1),(.092,.158,h+.11),(h+.153,.183,.062),(h+.215,.137,.11)]:
   b.box((x,0,k+sz/2),(w,w,sz),0)
  b.stick((x,0,h+.309),(x,0,h+.39),.082,0 if stone else 3,8,.024)
  ell('覆雪 • 望柱',(x,0,h+.376),(.107,.103,.079),m.snow,p,n=12)
 for i in range(n):
  x=L*(i+.5)/n;d=L/n
  for k,w,sz,idx in [(.07,.143,.126,0),(.176,.097,.088,0),(.537,.097,.067,0),(h-.059,.129,.121,0),(h+.024,.153,.052,0),(h+.071,.155,.065,2)]:
   b.box((x,0,k),(d-.05,w,sz),idx)
  for j in [-1,1]:
   b.box((x+j*d*.283,0,.367),(.082,.081,.35),0)
   b.box((x+j*d*.329,0,.656),(.103,.094,.18),0)
   b.stick((x,0,.208),(x+j*d*.121,0,.366),.032,0,4)
   b.stick((x,0,.519),(x+j*d*.121,0,.366),.032,0,4)
  b.box((x,0,.633),(.084,.078,.182),0)
 b.finish('栏板 • 华板',p,.009)
 return p

def stones(par,cx,cy,n,key,rad=1.,hmax=1.3):
 m=palette();rand=rng(key)
 b=Batch([m.rock,m.step,m.snow])
 for j in range(n):
  p=V((cx+rand.gauss(0,rad),cy+rand.gauss(0,rad*.44),-.15))
  h=rand.uniform(.35,hmax);wx=rand.uniform(.29,.83);wy=rand.uniform(.32,.88)
  rows=[];shift=rand.uniform(-.12,.24)
  for i,(z,w) in enumerate([(-.34,.73),(.22,1),(.69,.91),(.9,.76),(.908,.78),(1.04,.67),(1.08,.21)]):
   row=[]
   for k in range(9):
    a=tau*k/9;r=w*rand.uniform(.88,1.15);off=h*rand.uniform(-.053,.053)
    row.append(p+V((wx*r*sin(a)+shift*z,wy*r*cos(a),z*h+off+.067*sin(2*a+j*.61))))
   rows.append(row)
  b.add(sum(rows[:5],[]),grid(9,5,True,True,True),rand.randint(0,1))
  b.add(sum(rows[3:],[]),grid(9,4,True,True,True),2)
 stones_obj=b.finish('湖石 • 湿岸',par,.047,True)
 for v in stones_obj.data.vertices:v.co.x+=.092*sin(v.co.y*3.7+v.co.z*2.1)
 subdiv(stones_obj,1)
def pier(par):
 m=palette();b=Batch([m.wall,m.step,m.rail,m.snow,m.melt])
 b.box((0,1.5,.448),(25.12,20.04,1.866),0)
 b.box((0,1.5,1.354),(25.35,20.17,.16),1)
 b.box((0,1.5,1.472),(25.51,20.27,.124),2)
 b.box((0,1.5,1.57),(25.43,20.23,.103),3)
 rand=rng('island')
 # dark wet stone courses at water line
 for j in range(4):
  for k in range(22):
   b.box((-12.075+1.15*k+.193*(j%2),-8.531+rand.uniform(-.021,.021),.116+j*.332),(1.138,.18,.319),rand.choice([0,0,1]))
 # exposed landing steps. Their centre is rubbed clear, with snow retained at each edge.
 for j in range(8):
  z=.347+.1595*j;yc=-11.181+.347*j
  b.box((0,yc,(z-.19)*.5),(3.84,.361,z+.19),1)
  b.box((0,yc,z-.034),(3.9,.361,.085),2 if j>3 else 1)
  for sig in [-1,1]:
   b.box((1.81*sig,yc,z+.091),(.298,.352,.26),0)
   b.box((1.81*sig,yc,z+.231),(.311,.352,.058),3)
   if j>0:
    patch(par,'阶 • 残雪',(1.38*sig,yc,z+.009),rand.uniform(.31,.59),.181,rand.uniform(.038,.089),m.snow,1197+j*sig)
  patch(par,'踏雪',(rand.uniform(-.32,.16),yc,z+.009),rand.uniform(.29,.49),.157,.014,m.melt,365+j)
 for sig in [-1,1]:
  for j in [0,3,6]:
   z=.347+.1595*j;yc=-11.181+.347*j
   b.box((1.81*sig,yc,z+.51),(.254,.261,.61),2)
   b.box((1.81*sig,yc,z+.849),(.281,.282,.091),3)
  b.stick((1.81*sig,-11.32,1.09),(1.81*sig,-8.47,2.36),.097,2,8)
  b.stick((1.81*sig,-11.32,1.19),(1.81*sig,-8.47,2.46),.067,3,8)
  b.stick((sig*1.29,-11.07,.19),(sig*1.29,-11.07,.578),.071,1,14)
  patch(par,'桩 • 残雪',(sig*1.29,-11.07,.58),.068,.068,.022,m.snow,124*sig)
 b.finish('砌石 • 八级',par,b=.016)
 # fresh coat with inset footprints. Each impression uses a small displacement grid.
 track=[]
 for j in range(16):
  y=-8.55+j*.297;x=.34*sin(j*.21)+(-.13 if j%2 else .16)-.31
  track.append((x,y,.044*(-1)**j))
 for j in range(14):track.append((.52+.189*cos(j*3.1),-8.373+j*.30,.12))
 a=np.arange(-1.89,1.91,.009);b=np.arange(-8.657,-4.54,.009)
 x,y=np.meshgrid(a,b);z=np.full_like(x,1.648)
 depth=np.zeros_like(z)
 for xj,yj,d in track:
  foot=(y-yj)/.131;v=(x-xj+d*(y-yj))
  width=.049+.013*np.cos(3.12*foot-.85)+.012*np.exp(-((foot+.64)/.35)**2)
  r=(v/width)**2+foot**4
  depth=np.maximum(depth,.019*np.exp(-r**2)*np.clip((y+8.609)*12,0,1))
 z=z-depth+.0018*np.cos(17*x+6*y)+.0014*np.sin(y*37+x*12)
 ps=np.stack([x,y,z],axis=2);inds=((depth[:-1,:-1]>.013).reshape(-1)).astype(int)
 o=mesh('足迹 • 残雪',ps.reshape(-1,3),grid(len(a),len(b),False),[m.snow,m.melt],par,smooth=True,indices=inds)
 solid(o,.035)
 for i in [-1,1]:
  railing(par,(i*1.82,-8.376),(i*12.411,-8.376),GROUND)
  railing(par,(i*12.411,-8.376),(i*12.411,11.32),GROUND,omit_ends=True)
 railing(par,(-12.411,11.32),(12.411,11.32),GROUND)
 for i,dx in enumerate([-11.35,10.91]):
  stones(par,dx,-8.477,20,str(i),1.16,1.57)
  stones(par,dx*1.15,5.,17,str(i)+'back',1.08,1.74)
def pavilion():
 m=palette();co=group('12  |  清喜阁   •   湖上');par=pivot('亭 • 露台原点')
 pier(par)
 crown(par,(-8.23,-.21,GROUND),7.87,4554,(-.57,.11))
 crown(par,(9.28,4.41,GROUND),6.79,265,(.37,-.23),willow=True)
 crown(par,(-4.11,8.95,GROUND),5.84,82,(.63,.41))
 for j,x in enumerate([-10,-7,7.72,10.3]):
  stones(par,x,-7.86,7,171+j,1.19,1.42)
  for i in range(3):patch(par,'雪畦',(x,i*4.61-4.23,GROUND),2.15,2.49,.171+.036*sin(j*i),m.snow,14*j+i)
 b=Batch([m.step,m.rail,m.snow,m.darkwood,m.wood,m.red,m.black])
 b.box((0,0,1.676),(12.23,8.91,.119),0)
 b.box((0,0,1.742),(12.34,9.04,.052),1)
 for j in range(36):
  for ix in [-1,1]:
   b.box((ix*3.045,(j-17.5)*.245,FLOOR-.021),(6.082,.243,.042),3 if j%4!=1 else 6)
 for ix in (-1,1):
  b.box((5.81*ix,0,FLOOR+.026),(.569,8.83,.052),2)
  for j in range(3):b.box(((1.676+j*1.695)*ix,-4.276,FLOOR+.016),(1.72,.281,.052),2)
 b.box((0,4.251,FLOOR+.028),(12.04,.293,.062),2)
 b.box((0,0,FLOOR+3.96),(10.39,6.67,.176),3)
 b.box((0,0,FLOOR+4.395),(8.51,5.323,.16),0)
 b.box((0,0,FLOOR+6.974),(7.73,4.44,.16),3)
 for j in range(21):
  b.box(((j-10)*.5,0,FLOOR+3.749),(.086,7.98,.184),3)
 for j in range(15):b.box((0,(j-7)*.45,FLOOR+3.817),(11.41,.041,.215),5)
 b.finish('台明 • 木地栿',par,b=.009)
 beanwork(par,[-5.13,-2.19,2.19,5.13],[-3.362,.0,3.362],FLOOR,2.989,.174)
 tiles(par,6.848,5.152,FLOOR+3.63,.94,4.021,2.442,.645)
 bot=FLOOR+4.435
 beanwork(par,[-3.754,-1.439,1.439,3.754],[-2.097,0,2.097],bot,2.081,.134,True)
 for i in [-1,1]:
  railing(par,(-4.016,2.413*i),(4.016,2.413*i),bot+.109,False,1.4)
  railing(par,(4.016*i,-2.413),(4.016*i,2.413),bot+.109,False,1.28,True)
  railing(par,(5.123*i,-3.344),(5.123*i,3.355),FLOOR,False,1.55,True)
  railing(par,(2.188*i,-3.344),(5.13*i,-3.344),FLOOR,False,1.4)
 railing(par,(-5.13,3.355),(5.13,3.355),FLOOR,False,1.52)
 tiles(par,5.328,3.941,bot+2.679,2.401,2.737,.034,.62)
 screen=Batch([m.darkwood,m.black,m.red,m.blue,m.gilt])
 for j in range(8):
  x=(j-3.5)*.832
  for z,w,h,k in [(bot+.882,.836,1.582,1),(bot+.349,.784,.502,2),(bot+.638,.824,.073,0),(bot+1.845,.794,.087,0)]:
   screen.box((x,0,z),(w,.081,h),k)
  for i in range(6):
   y=(i-2.5)*.134
   screen.box((x+y,-.048,bot+1.232),(.023,.043,1.183),0)
   screen.box((x,-.048,bot+1.244+y*1.39),(.771,.041,.023),0)
  screen.box((x+.41,-.041,bot+.974),(.079,.092,1.856),2)
 screen.finish('阁门 • 纱隔',par,.005)
 # the asymmetry of these local points is retained across all takes
 anchor=pivot('相逢 • 毡心',par,(0,GY,GZ))
 layout(anchor)
 lattice_lamp(anchor,(-2.191,.025,.001),1.29,8.21)
 lattice_lamp(par,(2.13,-.757,FLOOR+.003),1.14,7.1)
 return NS(root=par,stage=anchor,co=co)

