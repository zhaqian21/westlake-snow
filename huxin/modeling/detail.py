# SPDX-License-Identifier: GPL-3.0-or-later
"""The final fitting. Coordinates in metres and in the actor's neutral pose."""
from core import *
from mathutils.bvhtree import BVHTree
ANCHOR=(-.107,.096,.078)
def support(s,verts,faces):
 """Map the palm onto the convex ewer and keep the original distal phalanges.
 The fit is applied in the vessel coordinate system so it travels with the handle."""
 R=np.array(Euler(rad(-2,-8,82)).to_matrix());anchor=np.array(ANCHOR)
 x,y,z=verts.T
 scale=s.m.h
 p=anchor+(verts@R.T)*scale
 lengths=-y
 xx=lengths*1000
 table=[50,68,78,88,98,108,118,128,138,151,157]
 profile=np.array([
 [-14,-14,-12,-16,-21,-24,-22,-21,-23,-21,-20],
 [-15,-15,-14,-12,-13,-16,-20,-22,-23,-21,-20],
 [-16,-15,-16,-16,-15,-17,-21,-23,-26,-26,-25],
 [-15,-15,-15,-15,-16,-20,-24,-27,-29,-23,-22],
 ])*.001
 floor=np.stack([np.interp(xx,table,row) for row in profile])
 ind=np.clip(np.searchsorted([-.024,-.006,.018],z),0,3)
 lo=floor[ind,np.arange(len(x))]
 f=np.clip((lengths-.049)/.039,0.,1.);f=f*f*(3.-2.*f)
 thumb=((z>.041)&(x<-.020))|((lengths<.059)&(x<-.022))
 f[thumb]=0.
 depth=(x-lo)*scale
 depth=np.maximum(-.0006,depth)
 height=p[:,2]
 # The ring at the foot, curved shoulder and cobalt slip all contribute to the support surface.
 radius=np.interp(height,[.003,.011,.016,.034,.046,.051,.063,.075,.098,.112,.134,.162,.19],[.048,.048,.041,.067,.074,.076,.080,.080,.079,.073,.062,.035,.027])
 rr=radius+.00122+depth
 az=(lengths-.125)*scale/.079
 flex=.0022*np.tanh(z/.012)
 px=rr*np.sin(az)+flex;py=rr*np.cos(az)
 p[:,0]=p[:,0]*(1.-f)+px*f
 p[:,1]=p[:,1]*(1.-f)+py*f
 # The thumb braces the shoulder beside the handle.
 p[thumb,0]+=.0022
 edges=np.array([(i,j) for face in faces for i,j in zip(face,face[1:]+face[:1])]);i,j=edges.T
 count=np.bincount(i,minlength=len(x))
 for it in range(4):
  u=np.zeros_like(p);np.add.at(u,i,p[j])
  w=13 if it>0 else 7
  p=(p*w+u)/(w+count)[:,None]
  rr=np.maximum(np.linalg.norm(p[:,:2],axis=1),1e-6)
  required=radius+.0011
  p[:,:2]*=np.maximum(1.,required/rr)[:,None]
 return (p-anchor)@R/scale
def wrist(s,sig):
 """Soft gathers in the under-robe. Rolled inner edge and narrow woven piping."""
 m=s.m;k=s.key
 fac=.917 if k=='tong' else 1.
 def jig(v,a,i):
  r=.00145*sin(9*a+i*.3)+.00093*cos(5*a+i*.91)+.00084*sin(12*a+.47*i)+.00128*sin(3*a-i*1.24)
  r*=1.22-.55*ease(i/15.)
  x=(v.x+r*sin(a))*fac;y=(v.y-r*cos(a))*fac
  x*=.954
  return (x,y,v.z+.0025*sin(a*3+.64*i)+.003*cos(2*a-.36*i))
 profile=[(-.147,.047),(-.125,.047),(-.107,.042),(-.097,.044),(-.088,.041),(-.081,.041),(-.070,.043),(-.061,.042),(-.054,.037),(-.046,.037),(-.037,.038),(-.027,.034),(-.021,.033),(-.018,.034),(-.014,.034),(-.011,.032),(-.008,.031),(-.005,.032),(-.002,.032),(.003,.031),(.004,.030),(.005,.027),(.005,.019)]
 return ring('贴里 • 腕',profile,m.lining,n=42,sub=1,jit=jig)
def winter_wrap(s):
 """Cross the two cloth ends and cut shallow transverse pleats into the rolled edge."""
 m=s.m;par=s.chest
 def fold(v,a,i):
  w=(.0033*sin(i*1.17-1.95*cos(a-.13))+.0024*sin(i*1.8+.35*cos(a*3))+.00177*sin(9*a-.25*i))
  z=v.z-.031*max(0.,cos(a))+.016*sin(a+i*.08)+.0054*sin(4.*a+i*.31)+.004*cos(3.*a+.53*i)
  return (v.x+w*sin(a),v.y-w*cos(a),z)
 profile=[(.493,.122,.135),(.498,.143,.147),(.503,.152,.157),(.512,.155,.16),(.52,.151,.161),(.524,.149,.15),(.531,.151,.155),(.541,.146,.159),(.55,.138,.147),(.558,.133,.144),(.564,.13,.144),(.567,.118,.132),(.572,.128,.139),(.582,.131,.139),(.592,.129,.132),(.6,.118,.125),(.606,.104,.115),(.604,.088,.089),(.594,.081,.087),(.568,.081,.079),(.514,.069,.074),(.491,.084,.075)]
 ob=ring('围颈 • 绞布',profile,m.fur,par,n=84,sub=2,jit=fold,caps=False)
 solid(ob,.004)
 # A hand-folded fabric edge, shallowly twisted.
 for sig in (-1,1):
  rows=[]
  for a in np.linspace(.15,1.77,28):
   row=[]
   for v in np.linspace(-.5,.5,13):
    ang=sig*(a-.38)
    w=.15-.025*(a/1.8)+.0044*sin(6.*v+a)+.0051*sin(17*v+.9*a)
    z=.446+a*.078+.073*v+.009*sin(a*7-v*3)
    row.append((w*sin(ang),-(w+.014+.005*sig)*cos(ang),z))
   rows.append(row)
  cloth=surf('颈 • 绕带',rows,m.fur,par,cycle=False,sub=2,flip=sig<0);solid(cloth,.006)
def nape(s):
 """Taper the swept hair towards the nape. The ellipse breaks around the root of each ear."""
 h={'tong':.92,'jin':.996,'zhou':.967,'ke':1.009,'yu':1.}[s.key]
 rows=[(.101,.075,.109,.98),(.081,.078,.112,1.),(.069,.079,.112,1.10),(.061,.079,.111,1.196),(.054,.079,.111,1.35),(.047,.078,.110,1.49),(.037,.077,.109,1.62),(.025,.075,.106,1.72),(.015,.0725,.101,1.803),(.005,.068,.092,1.847),(-.003,.065,.084,1.905),(-.011,.061,.076,2.09),(-.021,.058,.068,2.35),(-.026,.054,.066,2.48),(-.028,.046,.057,2.55)]
 r=rng('napeC'+s.key)
 def corn(t):
  k=int(sat(t)*(len(rows)-1));u=sat(t)*(len(rows)-1)-k
  return [lerp(v,w,u) for v,w in zip(rows[k],rows[min(len(rows)-1,k+1)])]
 def pos(t,u,extra=0.):
  z,w,depth,mi=corn(t)
  a=lerp(mi,pi,u);fac=1.-.06*max(0,(.024-u)/.024)
  wr=.00082*sin(11*a+6*t)+.00055*sin(19*a+12*t)+extra
  return (h*sin(a)*(w*fac+wr),-h*cos(a)*(depth*fac+wr),h*z+.00178*t*sin(6.6*a)+.00131*t*sin(9.4*a))
 groups=[[],[]]
 for sign in [-1,1]:
  def point(t,u,d=.0):
   x,y,z=pos(t,u,d);return (x*sign,y,z)
  shape=[[point(i/(len(rows)-1),u) for u in np.linspace(0,1,44)] for i in range(len(rows))]
  o=surf('发 • 后颈',shape,s.m.hair,s.root,cycle=False,sub=2,flip=sign>0);solid(o,.00139)
  for k in range(460):
   u=r.uniform(.012,.864);L=r.uniform(.85,1.02);lift=r.uniform(.00014,.0014);sw=r.uniform(-.006,.019)
   w=r.uniform(.57,1.21);pts=[]
   for t in np.linspace(0,1,12):
    v=u-.012+.008*sin(4.2*t+u)+sw*t
    pts.append((*point(L*t,v,lift+.00039*sin(t*5.3+31.*u)),(.92-.89*t**3)*w))
   groups[int(r.random()<.21)].append(pts)
 for mat,paths in zip([s.m.hair,newmat('薄发 • 乌褐','382821',.53,sheen=.17)],groups):strands('耳侧碎发',paths,.000105,mat,s.root,steps=2,res=0)

