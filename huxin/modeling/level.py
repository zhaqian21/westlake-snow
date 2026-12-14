# SPDX-License-Identifier: GPL-3.0-or-later
"""The bowl is a body of revolution. Find the free surface at its present tilt,
clip it at the lower rim, and bind the solutions as interpolated mesh keys."""
from core import *
def lake_in_a_cup(cup,w):
 mat=w.active_material
 D.objects.remove(w,do_unlink=True)
 pours=[(112.24,113.76,116.76,117.71),(120.38,121.91,125.98,126.86),(129.35,130.77,133.38,134.75)]
 theta=np.linspace(0,tau,88,endpoint=False)
 uv=np.stack([np.cos(theta),np.sin(theta)],axis=1)
 r=np.linspace(.014,1,11)
 # Inner profile of the white-glaze vessel in metres
 def curve(z):return np.interp(z,[-.0244,-.024,-.018,-.004,.019,.036,.039],[.001,.029,.041,.048,.052,.0548,.0555],left=-1,right=-1)
 rot=cup.animation_data.action.fcurves.find('rotation_euler',index=0)
 def surface(f,s,e,b,c):
  t=(f-1)/24
  fill=sat((t-s-.051)/(e-s));tilt=-rot.evaluate(f)
  # Equal feed fills the foot of this flared bowl faster than its lip.
  h=-.02345+.0467*(.42*fill+.58*fill**.5)
  drain=ease((t-b)/(c-b));sl=math.tan(tilt)
  if drain>0:
   h=min(h-.017*drain, .03735-.055*sl)
   h-=.004*ease((drain-.94)/.06)
  # Bisect the boundary, allowing for the asymmetric ellipse that appears on sipping.
  axis=np.linspace(-.056,.056,104)
  left=axis[np.abs(axis)<curve(h+sl*axis)]
  if len(left)<1:return None
  mid=left.mean()
  lo=np.zeros(len(uv));hi=lo+.125
  for j in range(16):
   radius=(hi+lo)*.5
   x,y=(uv*radius[:,None]).T;y+=mid
   inside=np.hypot(x,y)<curve(h+sl*y)+.00047
   lo=np.where(inside,radius,lo);hi=np.where(inside,hi,radius)
  xy=(uv*lo[:,None])[None,:,:]*r[:,None,None]
  x=xy[:,:,0];y=xy[:,:,1]+mid;z=h+sl*y
  if t<e+.21:
   d=np.sqrt(x*x+y*y);tv=t-s
   z+=.00097*np.cos(419*d-tv*37)*np.exp(-34*d)*ease(tv/.14)*(1.-ease((t-e)/.21))
  z[:,-1]+=.00044
  return np.stack([x,y,z],-1).reshape(-1,3)
 for j,row in enumerate(pours):
  s,e,b,c=row
  keys=[];frames=list(range(ftime(s+.05),ftime(e+.22),2))+[ftime(b)]+list(range(ftime(b)+1,ftime(c)+1))
  for f in sorted(set(frames)):
   v=surface(f,*row)
   if v is None:break
   keys.append((f,v))
  assert len(keys)>12
  # Face winding of the polar strip is outward in the positive Z direction.
  faces=grid(len(theta),len(r),True,True)+[tuple(range(len(theta)))]
  o=mesh('杯中酒 • 第%d白'%(j+1),keys[0][1],faces,mat,cup,smooth=True)
  for l,(f,v) in enumerate(keys[1:],1):
   k=shape(o,'酒面 • %04d'%f,v,False)
   kf(k,'value',(keys[l-1][0]-1)/24,0.);kf(k,'value',(f-1)/24,1.)
   if l<len(keys)-1:kf(k,'value',(keys[l+1][0]-1)/24,0.)
  linear(o.data.shape_keys)
  show(o,(keys[0][0]-1)/24,min(c,keys[-1][0]/24))
  o['满杯帧']=ftime(e);o['举饮帧']=ftime(b);o['见底帧']=min(ftime(c),keys[-1][0]+1)
  status('酒面',j+1, '分段',len(keys),'见底',o['见底帧'])

