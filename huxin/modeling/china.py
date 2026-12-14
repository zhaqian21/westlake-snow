# SPDX-License-Identifier: GPL-3.0-or-later
from core import *
def porcelain():
 name='釉下彩 • 缠枝莲'
 if name in D.materials:return D.materials[name]
 m=newmat(name,'e7e5d5',.222,coat=.27);t,p=tp(m)
 w,h=512,768
 y,x=np.indices((h,w),dtype='f');x=(x/w-.5)*.049;y=y/h*.09-.045
 rng=np.random.default_rng(525)
 ink=np.zeros_like(x)
 def paint(dist,sz,strength=1):
  nonlocal ink
  a=np.clip(1.29-np.abs(dist)/sz,0,1)
  ink=np.maximum(ink,a*strength)
 for z,d,st in [(-.039,.00067,.89),(-.0334,.0007,.68),(-.030,.00137,.72),(-.022,.00068,.78),(-.0185,.00029,.7),(.020,.00057,.8),(.026,.00103,.95),(.029,.00039,.72),(.033,.00038,.9)]:
  paint(y-z-.000076*np.cos(x*240),d,st)
 X=x/.022;Y=(y-.001)/.017
 a=np.arctan2(X,Y);r=np.hypot(X*1.15,Y)
 paint(np.hypot(X,Y)-.129,.05)
 paint(np.hypot(X,Y),.125,.74)
 for j in range(6):
  a=tau*j/6
  u=X*cos(a)-Y*sin(a);v=X*sin(a)+Y*cos(a)
  z=np.hypot(u/.205,(v-.388)/.25)
  paint(z-1,.18,.84);paint(z,.94,.48);paint(z-.637,.13,.9)
  paint((u-.036*sin(j))**2+(v-.76)**2,.005,.94)
  b=a+pi/6
  u=X*cos(b)-Y*sin(b);v=X*sin(b)+Y*cos(b)
  k=np.hypot((u+.163*np.sin(5*v-1.67))/.059,(v-.64)/.23)
  paint(k,.96,.84)
  k=np.hypot((u+.151*np.sin(5*v-1.67)-.083)/.038,(v-.65)/.203)
  paint(k,1,.61)
 for sig in (-1,1):
  rr=np.hypot(X-1.108*sig,Y-.11)
  qa=np.arctan2(Y-.11,X-1.108*sig)
  paint(rr-.242-.123*np.sin(qa),.054,.86)
  paint(rr,.075,.91)
 paint((y+.0262)-.00165*np.cos(11*X),.00061,.82)
 paint((y-.023)-.00076*np.sin(14*X),.00036,.63)
 ink=np.clip(ink*(.995+rng.normal(0,.046,x.shape)+.041*np.cos(x*1304+np.sin(830*y))),0,1)
 for _ in range(3):ink=.4*ink+.15*(np.roll(ink,2,0)+np.roll(ink,-2,0)+np.roll(ink,2,1)+np.roll(ink,-2,1))
 texim=D.images.new('青花釉下 • 纹样',width=w,height=h,alpha=False);texim.colorspace_settings.name='Non-Color'
 pix=np.ones((h,w,4),'f');pix[:,:,:3]=ink[:,:,None]
 texim.pixels.foreach_set(pix.ravel());texim.update();texim.pack()
 img=node(t,'ShaderNodeTexImage',-810,280,image=texim);pig=img.outputs[0]
 c=mix(t,rgba('e9eadb'),rgba('184782'),pig,x=-590,y=300)
 c=mix(t,c,rgba('0a2245'),mathnode(t,'POWER',pig,2.83,-560,45),x=-285,y=350)
 send(t,c,p,'Base Color')
 cc=coords(t,xyz=(-1000,-210));bump(t,p,noise(t,cc,196,3,x=-682,y=-240),.000088,.24)
 return m
def ceramic_bowl(par,profile,inside):
 n=112;vs=[];uv=[];inds=[]
 for i,(z,r) in enumerate(profile):
  for j in range(n):
   a=j*tau/n
   vs.append((r*sin(a),-r*cos(a),z))
   if i<len(profile)-1:
    u=j*7/n;v=(z+.045)/.09;v1=(profile[i+1][0]+.045)/.09
    uv.extend([(u,v),(u+7/n,v),(u+7/n,v1),(u,v1)])
    inds.append(int(i>11))
 uv.extend([(0.,0.)]*n*2);inds.extend([1,1])
 b=mesh('白 • 缠枝莲',vs,grid(n,len(profile),caps=True),[porcelain(),inside],par,smooth=True,uv=uv,indices=inds)
 return subdiv(b,1)

