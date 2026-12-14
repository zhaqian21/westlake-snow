# SPDX-License-Identifier: GPL-3.0-or-later
"""Two hands on a real cylinder and a moving water-line on the blade."""
from core import *
from skiff import PIN
def loom(s,sig,small=False):
 sd='L' if sig>0 else 'R';hand=s.hands[sig]
 data=s.head.d['hand'+sd];v=data['v']
 x,y,z=v.T;x=-sig*x
 L=-y;xc=.0236 if small else .033;yc=.0817 if small else .072;rr=np.maximum(.01275 if small else .0224,xc-x)
 a=(L-yc)/(.02378 if small else .0328)
 qx=xc-rr*np.cos(a);qy=yc+rr*np.sin(a)
 thumb=(z>(.026+.157*(L-.079)))&(x>.014)&(L<.104)
 # Thumb approaches the shaft across the palm. Keep flesh off the wood.
 qx[thumb]=xc+(x[thumb]-.022)*.839+.003
 qy[thumb]=np.minimum(yc-.011,.008+.429*L[thumb])
 qy[thumb]=np.minimum(qy[thumb],yc-np.sqrt(np.maximum(0,.024**2-(qx[thumb]-xc)**2)))
 wz=np.clip((L-.028)/.044,0,1)
 p=v*(1.-wz[:,None])+np.stack([-sig*qx,-qy,z],axis=1)*wz[:,None]
 edges=np.array([(i,j) for row in data['f'] for i,j in zip(row,row[1:]+row[:1])]);i,j=edges.T
 for _ in range(3):
  g=np.zeros_like(v);np.add.at(g,i,p[j]);p=(9*p+g)/(9+np.bincount(i,minlength=len(v))[:,None])
  r=p[:,:2]-np.array([xc*-sig,-yc]);R=np.linalg.norm(r,axis=-1);p[:,:2]+=np.maximum((.0133 if small else .0227)/R-1,0)[:,None]*r
 return shape(hand,'握柄' if small else '握橹',p,False)
def ripple(boat,water):
 lake=water.water;m=lake.active_material;t=m.node_tree
 gloss=next(n for n in t.nodes if n.type=='BSDF_GLOSSY')
 s=gloss.inputs['Normal'];prior=s.links[0].from_socket if s.links else None
 x,y=gloss.location;x-=640;y-=1100
 # A short wake trails the scull pivot. Solve the waterline in the boat basis.
 ctrl=pivot('橹 • 水花原点',boat.root)
 from performance import sway
 action=boat.oar.animation_data.action
 def rot(t):return Euler(tuple(action.fcurves.find('rotation_euler',index=i).evaluate(ftime(t)) for i in range(3))).to_quaternion()
 def leaf(t):
  dz,angle=sway(t);n=Euler(angle).to_quaternion().inverted()@V((0,0,1))
  v=rot(t)@V((1,0,0));return PIN-v*((n.dot(PIN)+dz)/v.dot(n))
 for i in [0,*range(20*24,88*24,3),*range(147*24,180*24+1,3)]:
  kf(ctrl,'location',i/24,leaf(i/24))
 linear(ctrl)
 c=node(t,'ShaderNodeTexCoord',x-1410,y,object=ctrl);c.label='橹叶 • 贴水坐标'
 scale=node(t,'ShaderNodeVectorMath',x-1185,y,operation='MULTIPLY')
 send(t,c.outputs['Object'],scale,0);send(t,(.79,1.,0.),scale,1)
 length=node(t,'ShaderNodeVectorMath',x-967,y,operation='LENGTH');send(t,scale.outputs[0],length,0);r=length.outputs[1]
 damp=mathnode(t,'POWER',2.71828183,mathnode(t,'MULTIPLY',r,-3.45,x-690,y-174),x-420,y-174)
 phase=mathnode(t,'MULTIPLY',r,57.,x-650,y)
 wt=mathnode(t,'ADD',phase,0.,x-435,y+53)
 for ball in (0.,180.):kf(wt.node.inputs[1],'default_value',ball,-17.56*ball)
 desc=mathnode(t,'SINE',wt,None,x-242,y)
 h=mathnode(t,'MULTIPLY',damp,desc,x-56,y)
 b=node(t,'ShaderNodeBump',x+173,y+251);b.label='贴水 • 涟纹'
 send(t,h,b,'Height');send(t,.0082,b,'Distance')
 if prior:send(t,prior,b,'Normal')
 for sec,v in [(0,0),(30.17,.06),(30.87,.69),(33,.49),(47,.38),(84.5,.21),(86,.01),(154.,.01),(154.62,.68),(156.1,.52),(179.99,.45)]:kf(b.inputs['Strength'],'default_value',sec,v)
 send(t,b.outputs[0],gloss,'Normal')
 # Flecks and a thin catenary of bubbles are visible only in the two cutaways.
 tint=newmat('微澜 • 反银','bcced4',.175,.31,glow=.105,coat=.43)
 r=rng(734)
 for st,en in [(30.66,32.91),(154.41,155.71)]:
  for n in range(98):
   first=r.uniform(st-.3,en-.194);place=leaf(first)
   a=r.uniform(.1,tau);size=r.uniform(.00079,.0038);l=r.uniform(.21,.73)
   p=ell('碎沫 • 橹边',place,(.001,)*3,tint,boat.root,n=8)
   dist=r.uniform(.057,.141);b0=V((cos(a),sin(a),0))
   show(p,first,first+l)
   for j in range(6):
    f=j/5;v=place+b0*(dist+f*.126)+V((-.191*f,0,.003+.00128*sin(f*7)))
    kf(p,'location',first+l*f,v)
    kf(p,'scale',first+l*f,V((1.63,.821,.368))*max(.0001,sin(pi*f)*size))

