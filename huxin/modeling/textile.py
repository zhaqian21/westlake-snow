# SPDX-License-Identifier: GPL-3.0-or-later
"""Stable cloth coordinates and an understated repeating interlaced cuff."""
from core import *
def brocade(s):
 m=s.m
 if m.id not in ('ke','yu','jin'):return m.trim
 name=m.name+' • 缠枝窄锦'
 if name in D.materials:return D.materials[name]
 mat=m.trim.copy();mat.name=name
 t,p=tp(mat);old=p.inputs['Base Color'].links[0].from_socket
 uv=node(t,'ShaderNodeTexCoord',-2310,1310).outputs['UV']
 xy=node(t,'ShaderNodeSeparateXYZ',-2050,1310);send(t,uv,xy,0)
 u,v=xy.outputs[:2]
 def op(a,b,c=None,x=-1550,y=985):return mathnode(t,a,b,c,x,y)
 phase=op('MULTIPLY',u,tau,-1815,1510)
 sinu=op('SINE',phase,None,-1572,1543)
 q=op('MULTIPLY',sinu,.291,-1331,1551)
 dy=op('SUBTRACT',v,.5,-1620,1144)
 a=op('ABSOLUTE',op('SUBTRACT',dy,q,-1100,1506),None,-880,1490)
 b=op('ABSOLUTE',op('ADD',dy,q,-1100,1217),None,-880,1240)
 p1=op('MINIMUM',a,b,-663,1173)
 flower=op('LESS_THAN',p1,.044,-447,1270)
 trim=op('GREATER_THAN',op('ABSOLUTE',dy,None,-1067,932),.419,-692,974)
 val=op('MAXIMUM',flower,trim,-181,1200)
 q=mix(t,(.61,.544,.474,1.),(1.124,1.014,.912,1.),val,x=17,y=1278)
 res=mix(t,old,q,.87,'MULTIPLY',232,992);send(t,res,p,'Base Color')
 normal=p.inputs['Normal'].links[0].from_socket
 n=bump(t,p,val,.000285,.4,431,976);send(t,normal,n,'Normal')
 p.location.x=746;t.nodes['Material Output'].location.x=1124
 return mat
def stitch_coords():
 # Rest-space vectors remain fixed across armature deformation and the seated shape keys.
 names=('袍袖 •','交领 •','衣 • 右衽','贴里 • 腕','腿布','绦带 • ','肩衣 • ','披肩','领 • ','领圈 • ')
 decorated=set()
 for o in D.objects:
  if o.type!='MESH' or not (o.name.startswith(names) or '下裳' in o.name):continue
  mesh=o.data
  if '裁片 • 布纹' not in mesh.attributes:
   attr=mesh.attributes.new('裁片 • 布纹','FLOAT_VECTOR','POINT')
   pts=np.zeros(len(mesh.vertices)*3,'f')
   mesh.vertices.foreach_get('co',pts)
   attr.data.foreach_set('vector',pts)
  for m in mesh.materials:
   if m in decorated or not m.use_nodes:continue
   t=m.node_tree
   for n in list(t.nodes):
    if n.type!='TEX_COORD':continue
    links=list(n.outputs['Object'].links)
    if not links:continue
    a=node(t,'ShaderNodeAttribute',n.location.x-84,n.location.y-196,attribute_name='裁片 • 布纹')
    a.label='绑定前的布面'
    for l in links:send_to=l.to_socket;t.links.new(a.outputs['Vector'],send_to)
   decorated.add(m)

