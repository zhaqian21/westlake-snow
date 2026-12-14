# SPDX-License-Identifier: GPL-3.0-or-later
from core import *
from mathutils.bvhtree import BVHTree
def facial_hair(s,base):
 """Clustered, variable-radius strands. Group bends vary slowly across the jaw."""
 m=s.m;key=s.key;head=s.root
 if key=='tong':return
 r=rng('groom_3'+key)
 ma=BVHTree.FromPolygons(s.d['face']['v'],s.d['face']['f'])
 s.chin=pivot('须根 • 颌',head);s.browhair=pivot('髭 • 上唇',head)
 def at(x,z):
  vv=ma.ray_cast(V((x,-.2,z)),V((0,1,0)))[0]
  return vv.y if vv else None
 age={'yu':.027,'ke':.176,'jin':.006,'zhou':.292}[key]
 tones=[newmat('须 • 乌褐','201914',.455,sheen=.135),newmat('须 • 煤黑','110f0e',.53,sheen=.10),newmat('须 • 栗黑','3c2c24',.495,sheen=.16),newmat('须 • 花白','958472',.532,sheen=.189),newmat('须 • 灰','57514d',.515,sheen=.18)]
 def shade():
  u=r.random()
  if u<age:return 3 if r.random()<.36 else 4
  return r.choice([0,0,0,0,1,1,2])
 def emit(name,paths,wd,par):
  for i,mat in enumerate(tones):
   section=[q[1:] for q in paths if q[0]==i]
   if section:
    o=strands(name,section,wd,mat,par,steps=2,res=0)
    o.data.use_fill_caps=False
 beard=[];mu=[];stubble=[];cheeks=[]
 is_jin=key=='jin'
 zlip={'yu':-.0302,'ke':-.0344,'zhou':-.0356,'jin':-.0302}[key]
 cover={'yu':.029,'ke':.048,'zhou':.049,'jin':.031}[key]
 length={'yu':.042,'ke':.082,'zhou':.041,'jin':.0106}[key]
 for sig in (-1,1):
  # The sides curl down past the mouth. Centre roots stop below the nose.
  for i in range({'ke':860,'yu':729,'jin':415,'zhou':716}[key]):
   u=r.random()**.85;g=r.gauss(0,1);x=sig*(.0011+.022*u+r.gauss(0,.00096))
   zz=zlip+.0131+.0066*(1.-u)+g*.00223-.0031*u
   zz=min(zz,-.0117-.001*(1.-u))
   sy=at(x,zz)
   if sy is None:continue
   curve=r.uniform(.81,1.14)
   L={'ke':.025,'yu':.0185,'jin':.006,'zhou':.021}[key]*r.uniform(.58,1.165)*(.48+u*.92)
   strand=[shade()];power=r.uniform(.61,1.43);wave=r.uniform(-.0025,.0024)
   for j in range(7):
    t=j/6
    x1=x+sig*((.0126-.0074*u)*sin(t*1.67)+(.0029+wave)*t+.00041*sin(7*t+.6*g)*t)*(.72 if is_jin else 1.)
    z1=zz-L*t*(.45+.53*t)*curve-.0019*sin(3.34*t)+.00044*sin(x*401+6*t)*t
    surf=at(x1,z1);d=surf if surf is not None else sy
    y1=sy+.00058-.00235*sin(2.08*t)+wave*t+.0052*t*t
    y1=min(y1,d+.00037-.00131*t-.00106*sin(pi*t))
    strand.append((x1,y1,z1,power*(1.-t**1.4*.986)))
   mu.append(strand)
  # Each tuft creates a few hairs from the same region with correlated flow.
  for i in range({'ke':550,'yu':357,'zhou':461,'jin':276}[key]):
   u=r.random()**1.06
   tx=sig*cover*u
   jaw_curve=.014*u**2-.0037*sin(3.04*u)
   zz0=zlip-.0216+r.gauss(0,.00585)+jaw_curve
   if .16<u<.61:zz0-=.0041*sin(6.28*(u-.16)*1.1)
   L0=length*(1-.61*u**1.29)*r.uniform(.58,1.21)
   angle=r.uniform(0,6.28)
   direct=.57+.22*sin(4.5*u)+r.gauss(0,.055)
   drift=r.gauss(0,.0036)
   for _ in range(r.randint(3,6)):
    x=tx+r.gauss(0,.00163);zz=zz0+r.gauss(0,.00164)
    if zz>zlip-.0106 and abs(x)<.026:continue
    sy=at(x,zz)
    if sy is None:continue
    L=L0*r.uniform(.71,1.12)
    curl=r.gauss(0,.00257);rise=r.uniform(.003,.013)
    power=r.uniform(.49,1.41)
    strand=[shade()]
    for j in range(8):
     t=j/7.
     flutter=(.00189*sin(6.73*t+x*202+angle*.24)+.00091*sin(14*t+angle)+drift*t+curl*t)*t
     x1=x*(1-(.147 if is_jin else direct)*t)+flutter*(.39 if is_jin else 1.)
     z1=zz-L*(t+.01*sin(t*7+angle)*t)
     y1=sy+.00018-.0058*sin(t*2.48)+rise*t*t+.00074*sin(t*9.3+angle)*t
     if t<.48:
      surf=at(x1,z1)
      if surf is not None:y1=min(y1,surf+.00011-.0025*t)
     strand.append((x1,y1,z1,power*(1.-.983*t**1.11)))
    beard.append(strand)
  # Fine whiskers blend the density at the cheeks. Sparse clipped stubble along the jaw.
  for i in range({'ke':505,'yu':230,'zhou':625,'jin':195}[key]):
   pt=r.uniform(.023,.063);x=sig*pt
   z=zlip-.016+.038*(pt/.066)**2+r.gauss(0,.00888)
   y=at(x,z)
   if y is None:continue
   a=r.uniform(0,tau)
   end=r.uniform(.00083,.00341)*(.67 if key=='jin' else 1.)
   p=[shade(),(x,y+.00013,z,.92),(x+.00053*sin(a),y-.00081,z-end*.44,.53),(x+.00072*sin(a),y-.00092,z-end,.07)]
   stubble.append(p)
 emit('颏须',beard,.000119 if is_jin else .000133,s.chin)
 emit('髭',mu,.000109,s.browhair)
 emit('须 • 鬓颊',stubble,.000073,s.chin)


def temples(s,stage):
 """Tapered fan of tied hair, fitted against each actor's pinna and brow."""
 key=s.key;r=rng('temple '+key);a=.925 if key=='tong' else 1.
 m=s.m;head=s.root
 ma=BVHTree.FromPolygons(s.d['face']['v'],s.d['face']['f'])
 def cowl(v,angle,i):
  z=[-.034,-.012,.020,.054,.088,.114,.125,.156,.166][i]
  c=cos(angle)
  low=-.036+.088*ease((c+.49)/.62)+.021*ease((c-.025)/.53)
  if i<=4:z=lerp(low,.095,[0.,.18,.47,.76,1.][i])
  z+=.0017*sin(7*angle+i*.28)+.001*sin(11*angle)
  return v.x,v.y,z
 ring('发际 • 归拢',[(-.034,.061,.05,0,.058),(-.012,.070,.063,0,.049),(.020,.077,.076,0,.038),(.054,.079,.091,0,.020),(.088,.080,.105,0,.005),(.114,.076,.103,0,.004),(.125,.068,.101,0,.002),(.156,.051,.070),(.166,.017)],m.hair,stage,n=80,sub=2,jit=cowl)
 blend=newmat('鬓 • 天光','2b201a',.51,sheen=.16)
 ivory=newmat('鬓 • 霜丝','695a50',.54,sheen=.21)
 for sig in [-1,1]:
  def pt(t,u,jitter=0,depth=0):
   w=.008+.030*t+.016*t*t
   lo=-.033-.006*t-.025*t*t
   y=lo+w*u+.0033*sin(4.*t+.87*u)+jitter
   z=.009+.076*t+.014*u**2-.0055*cos(u*4.+1.)*(1.-t)
   y*=a;z*=a
   x=ma.ray_cast(V((sig*.178,y,z)),V((-sig,0,0)))[0]
   x=min(.078*a,abs(x.x)) if x is not None else .073*a
   return (sig*(x+depth),y,z)
  rows=[[pt(t,u,0.,.00175*min(1,9*u,9.*(1-u),14.*t)-.00034) for u in np.linspace(0,1,14)] for t in np.linspace(0,1,24)]
  o=surf('鬓 • 贴肤',rows,m.hair,head,cycle=False,sub=1,flip=sig<0);solid(o,.00073)
  paths=[[],[],[]]
  for i in range(521):
   u=r.uniform(-.22,1.03);start=r.gauss(.061,.084)
   shift=r.uniform(-.14,.1);off=r.gauss(0,.0017);k=r.uniform(.00115,.00324)
   if u<0:start+=abs(u)*1.07
   path=[]
   for j in range(9):
    t=j/8.
    zt=start+(1-start)*t
    x,y,z=pt(zt,u+t*shift+.071*sin(4*t+u),off+.00059*sin(5*t+6*u),k*ease((t+.12)*2.7)-.00027+.00038*sin(12*t))
    path.append((x,y,z,(.16+ease((t+.064)*3.)*.89)*r.uniform(.73,1.27)))
   paths[2 if r.random()<(.052 if key=='zhou' else .018 if key=='ke' else .001) else int(r.random()<.26)].append(path)
  for mat,group in zip([m.hair,blend,ivory],paths):
   if group:strands('耳前鬓丝',group,.000098,mat,head,steps=2,res=0)

