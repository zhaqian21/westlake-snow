# SPDX-License-Identifier: GPL-3.0-or-later
group('11  |  余雪   •   Waterline and fittings')
# Ordered bank samples in the local causeway coordinate frame
def boundary(points):
 p0=np.array(points)
 line=[];nr=[]
 for a,b in zip(p0,p0[1:]):
  d=math.dist(a,b)
  if d<.15:continue
  v=(b-a)/d
  for t in np.linspace(0,d,int(d/3)+1,endpoint=False):
   line.append(a+t*v);nr.append((-v[1],v[0]))
 nr=np.array(nr);nr=(np.roll(nr,1,axis=0)+nr)*.5;nr[0]=nr[1]
 nr=nr/np.maximum(np.linalg.norm(nr,axis=1)[:,None],.63)
 for name,zlo,zhi,m,w in [('湖堤 • Lake wall',-.85,1.06,trim,2.82),('岸雪',1.048,1.25,snow,2.84)]:
  rings=[]
  for i,(pt,no) in enumerate(zip(line,nr)):
   rings.append([(*(pt+no*u),z) for u,z in [(-3,zlo),(w,zlo),(w,zhi+sin(i*2)*.014),(-3,zhi)]])
  loft(name,rings,m)
 return np.array(line),nr
shoreline,normals=boundary(places['shore'][21:])
# Low shore posts seen against the lake and an open walkway. Shore trees are linked.
B=Batch()
for i,((x,y),n) in enumerate(zip(shoreline,normals)):
 if i%2:continue
 B.cube((x+n[0]*1.34,y+n[1]*1.34,1.61),(.19,.19,.87),trim)
 B.cube((x+n[0]*1.34,y+n[1]*1.34,2.07),(.215,.215,.11),snow)
B.finish('岸栏')
# a small open pavilion on the far waterfront, and a gabled tea pavilion on the island
for i,sz in [(136,1.16),(262,1.10)]:
 x,y=shoreline[i]+normals[i]*2
 ang=atan2(normals[i,0],-normals[i,1])
 j=box('临水 • 石台',(x,y,.19),(sz*15,sz*11,2.3),trim,b=.07);j.rotation_euler.z=ang
 j=box('临水 • 余雪',(x,y,1.41),(sz*15,sz*11,.18),snow,b=.068);j.rotation_euler.z=ang
 instance('临水 • 亭',pav,(x,y,1.51),sz,ang)
# Snow drifts, localized contact darkening under branches and raised walkways along the causeway
def drifts():
 xs=np.linspace(-470,-70,721);ys=np.linspace(-14.73,14.73,97)
 X,Y=np.meshgrid(xs,ys)
 Z=1.30+.018*np.cos(Y*3.63+X*.6)+.027*np.sin(1.2*X-.4*Y)*np.cos(1.3*Y)+.012*np.sin(5.4*X+2.7*Y)
 Z+=.115*np.sin(np.abs(Y)*.8+X*.04)**2+.088*np.cos(X*.35)*np.sin(.48*Y)
 Z-=np.clip((6-np.abs(Y))*.36,0,1)*.5
 Z-=np.clip((np.abs(Y)-13.6)*.24,0,1)
 Z-=np.maximum(0,np.minimum(Y-14.5,-Y-14.5))
 Z[:,0]=1.21;Z[:,-1]=1.21;Z[0,:]=1.20;Z[-1,:]=1.2
 Y+=(-61-X)*2.7/418
 grid('白堤 | Drifts',np.stack([X,Y,Z],axis=-1),snow)
drifts()
# Low bollards near the arched waterway and round rubbing strips
for sig in [-1,1]:
 for u in [-1,1]:
  pos=(u*3.105,sig*4.984,0)
  h=.673+.041*sin(2.4*sig+u)
  revolve('护桩 | Oak',pos,[(-.8,.115),(.13,.121),(h-.10,.124),(h,.112)],bark,n=10,b=.007)
  revolve('缆箍 | Band',pos,[(h-.168,.127),(h-.075,.127)],metal,n=12)
  revolve('桩头积雪',pos,[(h-.017,.113),(h+.027,.129),(h+.064,.082),(h+.072,.019)],snow,n=11,b=.008)
  rail('拱脚 | Buffer', [[(u*3.065,sig*y,z) for y,z in [(5,.27),(4.33,.27),(.08,.27)]]],.052,metal)
# Stone curb cap joints follow the elevation and keep the abutment widths
for sig in [-1,1]:
 pths=[]
 for u in np.arange(-60.5,61,1.69):
  pths.append([(u,sig*4.339,deck(u)+.123),(u+.009,sig*4.36,deck(u)+.58),(u,sig*4.398,deck(u)+.709)])
 rail('栏板缝 | Spandrel joints',pths,.009,seam,res=0)
 # irregular patches of unmelted snow at foot
 x=np.linspace(-61,61,781)
 def toe(t):
  fw=.015*sin(2.1*t)+.018*cos(6*t)+.004*sin(32*t)
  return [(sig*(4.542+u+fw),z+.016*sin(4*t)+.015*sin(t*2.7)+.011*cos(10*t)) for u,z in [(-.156,.359),(-.158,.424),(-.069,.45),(.06,.43),(.1,.38),(.06,.355)]]
 for h in [-1,1]:linear_loft('墙脚 • 水雪',np.linspace(3.68,61,462)*h,toe,snow)
# Subtle snow deposits along the projecting moulding
for sig in [-1,1]:
 linear_loft('边线 • Powder',[x for x in np.linspace(-60.94,60.94,644)],lambda t:[(sig*(4.32+u+.012*sin(t*1.6)),deck(t)+z+.017*sin(t*3.45)+.011*cos(t*6.6)+.012*sin(t*9)) for u,z in [(.025,.062),(.036,.181),(.09,.179),(.123,.142),(.127,.103)]],snow)
# Shore plant beds and exposed rockwork
def stones():
 global G
 save,src=kit('Shore • Natural rock')
 for k in range(5):
  b=Batch()
  for i in range(5):
   x=R(-.86,.86);y=R(-.75,.7);z=R(.2,.64);r=R(.34,1.36)
   tuft(b,(x,y,z),(r,r*.87,r*.72),7,trim,.8,.22)
  b.finish('岩石 %02d'%k,sm=True)
 G=save
 pp=[]
 for i,(pt,no) in enumerate(zip(shoreline,normals)):
  if i<5 or rng.random()>.62+.34*cos(i*.27):continue
  pp.append([*(pt+no*R(2.34,4.32)),R(-.24,.01)])
 forest('坡脚 | Crags',src,pp,.32,1.46)
stones()

