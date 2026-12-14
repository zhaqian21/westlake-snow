# SPDX-License-Identifier: GPL-3.0-or-later
from geo import *
import shapely as shp
from pathlib import Path
import json
# The tile is posted in geographic coordinates. Clip the DSM to surveyed shorelines.
outer=ways['583622117'][76:]+[(-1490,710),(-2000,720),(-2450,550),(-2750,610),(-3950,880),(-4500,700),(-5000,-500),(-4500,-3000),(-4000,-6000),(2000,-6000),(1200,2000)]
shore=ways['583622117'][76:]+[(-1490,710),(-1930,700),(-2230,610),(-2430,720),(-2590,510),(-3200,480),(-3500,-1000),(-2000,-3600),(180,-2100),(140,-1180),(170,-900),(200,-800),(175,-650),(260,-468)]
isle=ways['4338555']+ways['1466923701'][1:]
shape=shp.Polygon(shore).buffer(0).difference(shp.Polygon(isle).buffer(0))
main=shp.Polygon(shore).buffer(0)
shp.prepare(shape)
def zmap(x,y):
 d=sample(x,y)-7.48
 z= np.where(shp.contains_xy(shape,x,y),-4,np.maximum(1,np.maximum(d*.72,d-7)))
 # blend shorelines and reduce rooftop bias
 z=np.where((x>42)&(y<130)&(x<280),np.maximum(1,z*.4),z)
 z=np.where(shp.contains_xy(shape,x,y),-4,z)
 z=np.where((x<-2450)|(y<-1800),np.maximum(-4,d-6),z)
 z=np.where((x<-850)&(x>-1560)&(y>14)&(y<500)&(z>0),np.maximum(z,28*np.exp(-(((x+1124)/184)**2+((y-221)/141)**2))),z)
 return z
rng=np.random.default_rng(670)
def grid(x,y,amplitude=1):
 X,Y=np.meshgrid(x,y);Z=zmap(X,Y)
 # fractal, small canopy-level detail
 noise=sum(cv2.resize(rng.normal(size=(max(2,len(y)//s),max(2,len(x)//s))),(len(x),len(y)),interpolation=cv2.INTER_CUBIC)*amp for s,amp in [(16,.75),(5,.9),(2,.48),(1,.28)])
 Z+=noise*np.clip((Z-1)/12,0,1)*amplitude
 return np.c_[X.ravel(),Y.ravel(),Z.ravel()].astype('f').reshape(X.shape+(3,))
def axis(a,b,c,d,e,f):return np.r_[np.arange(a,b,c),np.arange(b,d,e),np.arange(d,f,c)]
for name,s0 in [('proxy',6),('land',1)]:
 x=axis(-7350,-1550,14*s0,500,2.5*s0,2300)
 y=axis(-3850,-160,15*s0,960,2.5*s0,3860)
 g=grid(x,y)
 np.save('work/'+name+'.npy',g)
 print(name,g.shape)
p=grid(np.arange(-1910,480,4),np.arange(-175,1380,4))
def build():
 buildings=[]; polygons=[]
 for w in osm.findall('way'):
  tags={u.get('k'):u.get('v') for u in w.findall('tag')}
  if 'building' not in tags:continue
  pts=ways[w.get('id')]
  if len(pts)<4:continue
  poly=shp.Polygon(pts).buffer(0)
  if poly.area<22:continue
  rect=poly.minimum_rotated_rectangle
  x,y=rect.centroid.coords[0]
  if x<-1620 or x>339 or y<-143 or y>892 or (x>0 and y>590) or (x>0 and y<125) or (abs(x)<140 and y<230):continue
  z=zmap(x,y)[0][0]
  if z<.1 or (x<0 and y<55 and x>-858) or math.hypot(x-7,y-444)<24: continue
  a,b,c,d,_=rect.exterior.coords
  dx=math.dist(a,b);dy=math.dist(b,c)
  if dy>dx: dx,dy=dy,dx;a,b=b,c
  if dx>80 or min(dy,dx)<2.4:continue
  buildings.append([x,y,float(z),dx,dy,math.atan2(b[1]-a[1],b[0]-a[0])])
  polygons.append(poly.buffer(.55))
 return buildings,shp.union_all(polygons)
buildings,mask=build()
shp.prepare(mask)
json.dump(dict(buildings=buildings,shore=shore[:65],isle=isle),open('work/places.json','w'))
pts=p.reshape((-1,3)).copy()
pts[:,:2]+=rng.uniform(-1.55,1.55,pts[:,:2].shape)
x,y,z=pts.T
pts=pts[(z>0)&(~shp.contains_xy(mask,x,y))&(np.hypot(x-7,y-444)>7)&(np.hypot(x-77,y-14)>11)&(x<410)&(y> -100)]
np.save('work/forest.npy',pts)
print(len(buildings),len(pts))
