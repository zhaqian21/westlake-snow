# SPDX-License-Identifier: GPL-3.0-or-later
"""Macro portrait accents whose roots follow the performance, in metres."""
from core import *
from mathutils.bvhtree import BVHTree

def brows(s):
 # Each hair is a tapering strip which inherits the neighbouring forehead deformation.
 k=s.key;d=s.d['face'];r=rng(k+'hairs')
 pos=np.asarray(d['v']);polys=d['f'];tree=BVHTree.FromPolygons(pos,polys)
 w={'yu':.038,'ke':.041,'zhou':.039,'jin':.0385,'tong':.033}[k]
 h={'ke':.0065,'zhou':.0069,'jin':.0051,'yu':.0056,'tong':.0043}[k]
 z0=s.d['eye'][2]+{'yu':.0114,'ke':.0119,'zhou':.011,'jin':.0121,'tong':.0102}[k]
 def guide(t):
  return z0+sin(t*2.88)*(.00284 if k in ('ke','yu') else .00384)+(.0014 if k=='yu' else -.0003)*t-.0028*ease((t-.72)/.31)
 v=[];f=[];assoc=[];colors=[]
 def surf(x,z,rise):
  a=tree.ray_cast(V((x,-.209,z)),V((0,1,0)))
  if a[0] is None:return (x,-.09,z),[0,0,0,0]
  pq=list(polys[a[2]])
  return (x,a[0].y-rise,z),(pq+[pq[0]])[:4]
 for sign in (-1,1):
  for i in range(302 if k!='tong' else 187):
   u=r.uniform(.0,.99);x0=(.010+.0008*sign if k!='tong' else .0085)
   dz=r.gauss(0,.305)*h*(1-u*.45)
   zroot=guide(u)+dz
   if u<.18:zroot-=.001*(1-u/.18)
   l=r.uniform(.094,.255)*min(1,.45+(1-u)*2.63)
   space=r.uniform(.00032,.00113);width=r.uniform(.000055,.000145)
   shade=r.random()
   for j in range(4):
    t=j/3;v0=u+l*t;x=sign*(x0+w*v0)
    z=guide(v0)+dz*(1-t*.7)+.00105*sin(t*2.7)+.00185*t*max(0,1-5*u)+sign*.00024
    q,idx=surf(x,z,space*(.86+.37*sin(3*t)))
    vi=len(v);wd=width*(1.-t*.958)
    for dr in (-wd,wd):
     v.append((q[0],q[1],q[2]+dr));assoc.append(idx)
    if j:
     f.append((vi-2,vi,vi+1,vi-1) if sign>0 else (vi-1,vi+1,vi,vi-2))
     colors.append(1 if shade<{'ke':.13,'zhou':.23}.get(k,.017) else 0)
 layer=mesh('眉锋 • 随脸',v,f,[s.m.hair,newmat('眉 • 泛白','635446',.58)],s.root,smooth=True,indices=colors)
 assoc=np.array(assoc)
 p=pos[assoc];dist=np.linalg.norm(p-np.asarray(v)[:,None,:],axis=-1)
 weight=1./np.maximum(.0003,dist)**1.75;weight=weight/np.sum(weight,axis=1)[:,None]
 for key in ('raise','tense','smile','blink'):
  shape(layer,key,(d['shapes'][key][assoc]*weight[:,:,None]).sum(1))
 s.parts.append(layer)

def incisor(s):
 # Darkened dentine in the mouth. The gum line follows the upper jaw.
 if s.key not in ('ke','zhou','yu','jin'):return
 k=s.key
 m=newmat('瓷白 • 齿内','b2977e',.42,glow=.076,coat=.1)
 z0={'ke':-.0344,'yu':-.0302,'zhou':-.0356,'jin':-.0302}[k]
 y0={'ke':-.091,'yu':-.0879,'zhou':-.0905,'jin':-.0877}[k]
 for sign in (-1,1):
  prev=0.
  for i,w in enumerate((.00759,.00614,.00581)):
   x=prev+w*.5;y=y0+.00437*(x/.012)**2
   z=z0+(.0,.00049,.00025)[i]+.0002*sign
   tooth=box('齿 • 上颌',(sign*x,y,z+.005),(w+.00031,.0045,.0107),m,s.root,b=.00096,rot=rad(-6,sign*(i-1)*1.5,sign*degrees(atan2(.0087*x,.012**2))),n=3)
   prev+=w
 # curved tongue, moving back in a narrow syllable
 s.tongue=ell('口腔 • 舌',(0,y0+.014,z0+.0003),(.020,.014,.0039),newmat('舌色','81382d',.44,glow=.11),s.root)
 s.tz=z0;s.ty=y0

def eye_light(s):
 # Small, off-axis pin reflections on the cornea, occluded by the eyelids.
 shine=newmat('眼 • 雪面微光','e5e4dc',.12,glow=1.47)
 for sig,o in zip((1,-1),s.eyes):
  d=s.d['eyeL' if sig==1 else 'eyeR']
  tree=BVHTree.FromPolygons(d['v'],d['f'])
  for j,(x,z,w) in enumerate([(-.00224,.00168,.00061),(.0021,.00079,.000278)]):
   y=tree.ray_cast(V((x,-.06,z)),V((0,1,0)))[0]
   if y:
    ob=ell('瞳 • 映光',(x,y.y-.000086,z),(w,w*.49,w*.93),shine,o,n=12)
    ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False

def face_detail(s):
 brows(s);eye_light(s);incisor(s)

