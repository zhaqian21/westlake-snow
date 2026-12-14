# SPDX-License-Identifier: GPL-3.0-or-later
import sys,xml.etree.ElementTree as et,math
sys.path.insert(0,'work/lib')
import cv2, numpy as np
osm=et.parse('ref/duanqiao.osm').getroot()
m=96240
n=110856
u=(120.1466496+120.1474111)/2; v=(30.2604573+30.2613444)/2
a=math.atan2(.0008871*n,.0007615*m)
c,s=math.cos(a),math.sin(a)
def local(x,y):return (x-u)*m*c+(y-v)*n*s,-(x-u)*m*s+(y-v)*n*c
def coords(x,y):return u+(x*c-y*s)/m,v+(y*c+x*s)/n
dem=cv2.imread('ref/dem.tif',-1)
def sample(x,y):
 lo,la=coords(x,y)
 return cv2.remap(dem,np.array(3600*(lo-120),np.float32),np.array(3600*(31-la),np.float32),cv2.INTER_CUBIC)
nodes={q.get('id'):local(float(q.get('lon')),float(q.get('lat'))) for q in osm.findall('node')}
ways={q.get('id'):[nodes[i.get('ref')] for i in q.findall('nd') if i.get('ref') in nodes] for q in osm.findall('way')}
if __name__=='__main__':
 for i in ('1466925249','28538286','28538285','29416781','4326974','975870009'):
  print(i,np.round(ways[i],1).tolist())
 for i in ('5312284654','9035381272','1468743794'):
  print(i,nodes[i], sample(*nodes[i]))
 print('profiles',sample(*np.meshgrid(np.arange(-700,300,100),np.arange(600,-500,-100))).round().astype(int))
 lake=next(q for q in osm.findall('relation') if q.get('id')=='2308774')
 for r in lake.findall('member'):
  i=r.get('ref');p=ways.get(i,[])
  if p and r.get('role')=='outer' and min(map(lambda a:math.hypot(*a),p))<1200: print(i,len(p),np.round([p[0],p[-1]],1).tolist())
 img=np.zeros((880,1400,3),np.uint8)
 for elem in osm.findall('way'):
  p=np.array(ways[elem.get('id')])
  if len(p)<2:continue
  t={i.get('k'):i.get('v') for i in elem.findall('tag')}
  k=bool('highway' in t)
  pts=np.int32(p*[.8,-.8]+[1040,670])
  cv2.polylines(img,[pts],False,(100,100,100) if k else (60,130,70),1)
  if 'building' in t:cv2.fillPoly(img,[pts],(90,133,240))
 for r in lake.findall('member'):
  p=np.array(ways.get(r.get('ref'),[]))
  if len(p)>1: cv2.polylines(img,[np.int32(p*[.8,-.8]+[1040,670])],False,(250,150,60),2)
 for i in range(-1200,500,100):
  for j in range(-200,900,100):
   cv2.circle(img,(1040+int(i*.8),670-int(.8*j)),2,(250,250,250),-1)
 cv2.imwrite('review/local.png',img)
