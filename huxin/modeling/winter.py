# SPDX-License-Identifier: GPL-3.0-or-later
"""Dormant trees, snow patches, and suspended ice; metres per second."""
from objects import *
def crown(par,where,h,seed,lean=(0,0),scale=1.,willow=False):
 m=palette();r=rng(seed);parent=pivot('柳 • 垂雪' if willow else '老树 • 结凇',par,where)
 branches=[];tips=[];snow=[];small=[];ice=[]
 H=h;rad0=.034*H*scale;up=V((0,0,1))
 def limb(start,d,a,depth):
  turns=5 if depth>3 else 3
  cur=V(start);delta=V(d);l=delta.length
  p=[(*cur,a)]
  for i in range(1,turns+1):
   t=i/turns;k=(1-t*.46)
   v=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.72,.79)))
   delta+=v*l*(.12 if depth>2 else .182)
   if depth<=1 and willow:delta-=up*l*.49
   elif depth>1:delta+=up*(.017*l)
   delta=delta.normalized()*l
   v0=cur.copy();cur+=delta/turns
   p.append((*cur,a*k))
   if abs(delta.z)<.84*l and r.random()>.23:
    offset=up*(.62*k*a)
    w=(v0+cur)*.5
    arr=[(*(v0+offset),a*k*.46),(*(w+up*a*k),a*k*.89),(*(cur+offset),a*k*.49)]
    (snow if a>rad0*.11 else small).append(arr)
    if depth<=1 and r.random()<.063:ice.append([(*w,.96),(*(w-up*r.uniform(.06,.18)),.08)])
  (branches if depth>=2 else tips).append(p)
  if depth<=0:return
  ray=norm(delta)
  samples=([.51,.78,1.] if depth>3 else [.57,1.] if r.random()<.53 else [.42,.71,1.])
  ang=r.random()*tau
  for j,t in enumerate(samples):
   ang+=2.39+r.uniform(-.6,.6)
   o=V(p[round(t*turns)][:3])
   f=V((cos(ang),sin(ang),r.uniform(.14,.74)))
   if depth==1 and willow:f.z=-2.
   if j==len(samples)-1:f=ray.lerp(f,.48)
   else:f=f+ray*.57
   v=norm(f)*l*r.uniform(.52,.79)
   if depth==1 and willow:v.z*=1.35
   limb(o,v,a*r.uniform(.42,.69),depth-1)
 # low fork and uneven canopy silhouette
 trunk=V((lean[0],lean[1],H*.34))
 cur=V((0,0,0));path=[]
 for i in range(8):
  f=i/7;cur=trunk*f+V((sin(4*f)*.058*H,sin(6*f)*.031*H,0))
  path.append((*cur,rad0*(1.15-f*.47+.04*sin(i*2))))
 branches.append(path)
 for i in range(7):
  t=4+i%4;pos=V(path[t][:3]);a=2.399*i
  ray=V((cos(a),sin(a),r.uniform(.36,1.56)))+trunk.normalized()*.57
  limb(pos,ray.normalized()*r.uniform(.193,.346)*H,rad0*r.uniform(.32,.55),4 if h>4.8 else 3)
 for lines,mt,n,lev,wd in [(branches,m.bark,'干 • 湿褐',2,1),(tips,m.darkwood,'枝 • 细',0,1),(snow,m.snow,'覆枝 • 雪',1,1.06),(small,m.powder,'覆梢 • 雪',0,1.04),(ice,m.ice,'悬冰',0,.008)]:
  if lines:strands(n,lines,wd,mt,parent,lev,res=0)
 for j in range(5):
  a=tau*j/5
  ell('树根 • 雪',(cos(a)*.22,sin(a)*.26,.029),(.32,.37,.111*r.uniform(.65,1.34)),m.snow,parent,n=14)
 return parent
def patch(par,name,p,w,h,z,m,seed,dyn=False):
 r=rng(seed);phi=r.uniform(-2.,2.);N=48
 rows=[]
 for j in range(7):
  rr=[.73,.955,1.,.983,.881,.59,.138][j];dz=[-.037,-.014,.0,.21,.47,.88,1.][j]
  row=[]
  for a in np.linspace(0,tau,N,endpoint=False):
   cr=rr*(.98+.055*cos(5*a+phi)+.041*sin(9*a-phi)+.023*sin(18*a+phi))
   row.append((w*cr*sin(a),-h*cr*cos(a),z*(dz+(.06*sin(a*8+2*j)+.034*cos(a*17+j))*rr)))
  rows.append(row)
 o=surf(name,rows,m,par,p,caps=True,sub=1)
 if dyn:
  for t,v in [(0,.12),(3.4,.29),(6,.45),(8.4,.69),(12.42,1.)]:kf(o,'scale',t,(.79+v*.21,.77+v*.23,v))
 return o
def flurry(par,pt,dims,count,seed,strong=False):
 m=palette();r=rng(seed);b=Batch([m.powder,newmat('雪 • 落英','e7eeff',.71,glow=.23)])
 for j in range(count):
  x,y,z=[r.uniform(-u*.5,u*.5) for u in dims]
  u=.002*r.uniform(.72,3.95)*(1.5 if strong else 1)
  a=r.random()*tau
  vs=[(x+u*cos(a),y+u*sin(a),z),(x-u*cos(a),y-u*sin(a),z),(x,y,z+u*1.46),(x+u*sin(a),y-u*cos(a),z-.5*u)]
  b.add(vs,[(0,1,2),(3,1,0),(3,2,1),(0,2,3)],j%2)
 o=b.finish('飞雪 • 第 '+str(seed)+' 阵',par,0,True,pt)
 return o
def blowsnow(par,center,dims,n=5):
 for i in range(n):
  # several loose layers adrift, each one completely clear of the ground by the fade
  p=flurry(par,center,dims,int(1450*(1.+i*.27)),813+i,True)
  for t in np.arange(0,20.25,.5):
   kf(p,'location',t,V(center)+V((1.16*sin(t*.79+.85*i)+t*.123-.82,.35*cos(.62*t+i),5.9-t*(.74+.057*i))))
  show(p,0,17 if i==0 else 13.44+.3*i)
def vapor(par,pos,name='汽',height=.28,density=.79):
 # small translucent volume with advected density, shaped by a quadratic plume mask
 q=pivot('薄雾 • '+name,par,pos)
 m=D.materials.new('汽 • '+name);m.use_nodes=True;t=m.node_tree;t.nodes.clear()
 end=node(t,'ShaderNodeOutputMaterial',620,90);vol=node(t,'ShaderNodeVolumeScatter',349,-40)
 cc=coords(t,key='Generated');s=node(t,'ShaderNodeVectorMath',-935,194,operation='SUBTRACT')
 send(t,cc,s,0);send(t,(.52,.5,.47),s,1)
 d=node(t,'ShaderNodeVectorMath',-693,270,operation='LENGTH');send(t,s.outputs[0],d,0)
 envelope=mathnode(t,'MAXIMUM',mathnode(t,'SUBTRACT',.525,d.outputs[1],-518,283),0,-319,227)
 adv=node(t,'ShaderNodeVectorMath',-1010,-120,operation='ADD');send(t,cc,adv,0)
 for tt in (0,180):kf(adv.inputs[1],'default_value',tt,(-.21*tt,.06*tt,-.68*tt))
 linear(t)
 air=noise(t,adv.outputs[0],4.33,2.2,.56,-737,-301)
 a=mathnode(t,'MAXIMUM',mathnode(t,'SUBTRACT',air,.458,-470,-230),0,-283,-236)
 val=mathnode(t,'MULTIPLY',mathnode(t,'MULTIPLY',envelope,a,-99,54),density*160,86,70)
 send(t,val,vol,'Density');send(t,rgba('ebf1ff'),vol,'Color');send(t,.12,vol,'Anisotropy')
 send(t,vol.outputs[0],end,'Volume')
 f=box('水汽',(0,0,height*.43),(height*.53,height*.48,height),m,q,rot=rad(3,11,0))
 f.display_type='WIRE';f.visible_shadow=False
 return q

