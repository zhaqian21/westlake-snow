# SPDX-License-Identifier: GPL-3.0-or-later
"""Ash-blackened split wood with incandescent fissures. All pieces are actual meshes."""
from core import *
def cinder_material(hot):
 mname='松炭 • '+('暗红' if hot else '灰衣')
 if mname in D.materials:return D.materials[mname]
 m=newmat(mname,'44342e',.84);t,p=tp(m)
 v=coords(t,(2.8,2.6,.75),'Generated',(-2330,-118))
 fiss=node(t,'ShaderNodeTexVoronoi',-1940,-190)
 fiss.feature='DISTANCE_TO_EDGE';send(t,v,fiss,'Vector');send(t,3.34,fiss,'Scale');send(t,.974,fiss,'Randomness')
 split=fiss.outputs[0]
 n=noise(t,v,4.4,4.35,.66,-1890,345)
 grain=noise(t,v,25.3,4,.68,-1830,720)
 def op(a,x,y,u,z):return mathnode(t,a,x,y,u,z)
 q=op('ADD',split,op('MULTIPLY',grain,.107,-1450,345),-1220,520)
 gap=op('SUBTRACT',.106 if hot else .078,q,-979,531)
 warm=op('MULTIPLY',gap,17.,-731,547)
 wave=op('MAXIMUM',0.,warm,-539,572)
 factor=op('MULTIPLY',op('MAXIMUM',0.,op('SUBTRACT',n,.43 if hot else .578,-1116,-290),-847,-264),6.7,-552,-249)
 glow=op('MULTIPLY',op('ADD',factor,wave,-380,612),2.31 if hot else 1.23,-171,599)
 c=mix(t,rgba('241d19'),rgba('c6b6a7'),op('MULTIPLY',grain,n,-985,-740),'MIX',-444,-822)
 send(t,c,p,'Base Color');send(t,rgba('ff4715') if hot else rgba('ec360f'),p,'Emission Color');send(t,glow,p,'Emission Strength')
 g=op('ADD',n,op('MULTIPLY',grain,.65,-927,-1006),-735,-1064)
 bump(t,p,op('SUBTRACT',g,wave,-574,-1235),.0026,.773)
 p.location.x=407;t.nodes.get('Material Output').location.x=856
 return m
def embers(parent):
 r=rng('split pine')
 for j in range(45):
  a=j*2.39996;rr=.103*sqrt(j/44);x,y=sin(a)*rr,cos(a)*rr
  half=r.uniform(.018,.033);w=r.uniform(.012,.023)
  z=.19+.012*(1-rr/.104)+r.uniform(-.006,.013)
  rot=rad(r.uniform(9,85),r.uniform(25,89),r.uniform(0,360))
  n=r.randint(6,10);twist=r.uniform(-.43,.36)
  base=[(cos(i*tau/n)*w*r.uniform(.68,1.17),sin(i*tau/n)*w*r.uniform(.64,1.17)) for i in range(n)]
  rows=[]
  for t in np.linspace(0,1,5):
   edge=.84+.16*sin(t*pi);row=[]
   for X,Y in base:
    u=twist*t
    row.append((edge*(cos(u)*X+sin(u)*Y)+r.gauss(0,.00124),edge*(-sin(u)*X+cos(u)*Y)+r.gauss(0,.00112),(t*2.-1.)*half+r.gauss(0,.00185)))
   rows.append(row)
  q=surf('炭 • 裂松',rows,cinder_material(r.random()<.37),parent,caps=True,sub=0)
  q.location=(x,y,z);q.rotation_euler=rot
  b=q.modifiers.new('碎边','BEVEL');b.width=.00057;b.segments=2
  for f in q.data.polygons:f.use_smooth=False

