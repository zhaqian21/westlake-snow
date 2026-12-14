# SPDX-License-Identifier: GPL-3.0-or-later
"""Reproject the user's existing WestLake.blend with the pavilion as origin.
Old +X points NE. New +Y points directly away from Broken Bridge."""
from core import *
from objects import palette
PIV=(-1517.0605844883771,-252.79174337604752);AZ=atan2(-PIV[1],-PIV[0])+pi/2
def wpos(x,y,z=0):
 return Euler((0,0,-AZ)).to_quaternion()@V((x-PIV[0],y-PIV[1],z))
def sky():
 w=D.worlds.new('初更  |  云中雪光');sc.world=w;w.use_nodes=True;w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=192
 t=w.node_tree;t.nodes.clear()
 end=node(t,'ShaderNodeOutputWorld',810,90);bg=node(t,'ShaderNodeBackground',582,84)
 cc=coords(t,key='Generated',xyz=(-1200,220))
 v=node(t,'ShaderNodeSeparateXYZ',-910,246);send(t,cc,v,0)
 z=mathnode(t,'ABSOLUTE',v.outputs[2],x=-664,y=225)
 fall=mathnode(t,'MINIMUM',mathnode(t,'MULTIPLY',z,2.45,-464,239),1,-271,238)
 # coarse and fine veil with a flat silvery horizon; no visible stars or moon disc
 a=noise(t,cc,3.5,5.8,.62,-925,-223)
 cloud=mix(t,rgba('364656'),rgba('81909c'),a,x=-373,y=6)
 horizon=mix(t,rgba('8d9fa8'),rgba('bed0d9'),a,x=-398,y=-246)
 color=mix(t,horizon,cloud,fall,x=-59,y=175);send(t,color,bg,0)
 send(t,bg.outputs[0],end,'Surface')
 for t1,strength in [(0,1.84),(2.56,1.58),(4.27,.225),(6.32,1.54),(8.,.232),(9.92,1.25),(13.01,.348),(44,.348),(55,.64),(68,.82),(79.96,.82),(80,.348),(154,.356),(169,.422),(180,.42)]:
  kf(bg.inputs[1],'default_value',t1,strength*(.398 if 13<=t1<=45 or t1>=80 else .59 if t1>45 else .75))
 l=D.lights.new('云隙  |  冷光','SUN');l.angle=.43;l.color=srgb('bed0df');l.use_shadow=True
 sun=obj('霜光 • 云隙',l,None,(0,0,500),rad(-39,29,33))
 for t1,v in [(0,1.89),(2.6,1.7),(4.27,.188),(6.32,1.44),(8,.21),(9.92,1.39),(13.01,.45),(43,.45),(62,.71),(79.96,.71),(80,.45),(180,.45)]:
  kf(l,'energy',t1,v)
 return sun
def grade_old(m):
 if not m or not m.use_nodes:return
 t=m.node_tree
 for n in t.nodes:
  if n.type=='MIX_RGB':
   v=n.inputs[1].default_value
   if abs(v[0]-.233)<.0002 and abs(v[1]-.309)<.0002:
    n.inputs[1].default_value=rgba('3f515f')
    n.inputs[2].default_value=rgba('607581')
  if n.type=='EMISSION' and n.label.startswith('散射'):n.inputs[1].default_value=.38
  if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value*=.59
def legacy(draft=False):
 co=group('01  |  湖山霁雪   •   实景投影');parent=pivot('坐标 • 断桥至湖心',None,wpos(0,0,0),(0,0,-AZ))
 src=R.parent/'delivery/WestLake.blend'
 with D.libraries.load(str(src),link=False) as (a,b):
  b.collections=[k for k in a.collections if k[:2] in ('03','04','05','08','09')]
  b.materials=['West Lake']
 status('引入',[(k.name,len(k.all_objects)) for k in b.collections if k])
 water=b.materials[0];oldmats=set()
 mistemp=None
 for c in b.collections:
  if not c:continue
  if c.name.startswith('09'):
   for ob in c.objects:
    if ob.modifiers and any(md.type=='OCEAN' for md in ob.modifiers):mistemp=ob
   continue
  co.children.link(c)
  if c.name.startswith('05'):
   # keep the pagoda as a distant silhouette, suppress the street as surveyed in the modern map
   allowed=[ob for ob in c.all_objects if '保俶' in ob.name]
   for ob in list(c.objects):
    if ob in allowed or ob.parent in allowed:continue
    c.objects.unlink(ob)
  for o in c.all_objects:
   if c.name.startswith('08') and o.type=='MESH' and o.modifiers:
    # no projected historic trees inside the new timber dwelling
    import bmesh
    bm=bmesh.new();bm.from_mesh(o.data)
    inside=[v for v in bm.verts if abs(v.co.x+212.52)<14.0 and abs(v.co.y+11.65)<8.5]
    if inside:bmesh.ops.delete(bm,geom=inside,context='VERTS');bm.to_mesh(o.data);o.data.update()
    bm.free()
   if o.type=='MESH':
    for mt in o.data.materials:oldmats.add(mt)
   if o.parent is None:o.parent=parent
  if c.name.startswith('03'):
   for o in c.objects:
    if '堤面' in o.name or 'Walk' in o.name:o.data.materials[0]=palette().snow
 # fill old bridge break with a low, unlit pre-modern arched silhouette
 m=palette()
 rows=[]
 for x in np.linspace(-60,60,71):
  g=1.21+2.31*max(0.,1.-(x/60)**2)**2
  bt=g-.53 if abs(x)<6 else -.26
  rows.append([(x,y,z) for y,z in [(-4.1,bt),(4.1,bt),(4.1,g),(-4.1,g)]])
 surf('堤 • 雪中缺口',rows,m.step,parent,caps=True)
 rows=[[(x,y,z+.113 if j in (2,3) else row[2][2]-.06) for j,(x,y,z) in enumerate(row)] for row in rows]
 surf('桥 • 积雪',rows,m.snow,parent,caps=True)
 for s in (-1,1):
  pts=[(row[2][0],4.1*s,row[2][2]+.47) for row in rows]
  cord('木栅 • 霜',pts,.087,m.darkwood,parent)
  for p in pts[::2]:rod('桥桩',(p[0],p[1],p[2]-.67),p,.082,m.darkwood,parent,7,0)
 # Retain the GN trees and their actual source materials.
 for m0 in list(D.materials):
  if m0.name.startswith(('树皮','松针','枝头雪','积雪 |','山 •','残雪','霁雪 •','窗 •','漆 •','砌石','灰浆')):oldmats.add(m0)
 for m0 in oldmats:grade_old(m0)
 return parent,water,mistemp
def surface(boat,legacy_mat,source):
 co=group('02  |  夜水   •   风场与船迹')
 m=legacy_mat
 t=m.node_tree
 frame=pivot('舟首 • 水迹坐标',boat,(2.685,0,0));frame.scale=(.65,.593,.63)
 for n in list(t.nodes):
  if n.type=='TEX_COORD' and 'Wake' in n.label:n.object=frame
  if n.type=='TEX_ENVIRONMENT':continue
  if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='SCALE' and abs(n.inputs['Scale'].default_value-.64)<.0001:
   for sec,v in [(0,0),(30.3,0),(32.52,.039),(35.7,.156),(44,.171),(49,.199),(56,.286),(78,.372),(79.96,.372),(80,.151),(81,.128),(85.7,0),(154.41,0),(155.8,.033),(161,.162),(180,.167)]:
    kf(n.inputs['Scale'],'default_value',sec,v)
  if n.bl_idname=='ShaderNodeBsdfAnisotropic':n.inputs['Roughness'].default_value=.036
  if n.type=='MIX_RGB' and .64<n.inputs[2].default_value[0]<.65:n.inputs[2].default_value=rgba('6f7c81')
  if n.type=='MIX_RGB' and abs(n.inputs[1].default_value[0]-.024)<.0001:
   n.inputs[1].default_value=rgba('1c2933');n.inputs[2].default_value=rgba('314252')
  if n.type=='EMISSION':
   strength=n.inputs[1].links[0].from_socket
   modulation=mathnode(t,'MULTIPLY',strength,.34,2150,-850)
   send(t,modulation,n,1)
   for sec,f in [(0,.9),(4.3,.24),(6.32,.91),(8,.23),(9.92,.87),(13.01,.24),(45,.24),(56,.71),(66,1.44),(79.96,1.44),(80,.24),(180,.27)]:
    kf(modulation.node.inputs[1],'default_value',sec,f)
  if n.bl_idname=='ShaderNodeVectorMath' and n.operation=='SCALE':
   cur=n.inputs['Scale'].default_value
   if .032<cur<.099 and n.inputs[0].links and n.inputs[0].links[0].from_node.bl_idname=='ShaderNodeVectorMath' and n.inputs[0].links[0].from_node.operation=='SUBTRACT':n.inputs['Scale'].default_value*=.845
  if n.label.startswith('Wind'):
   vel=[(.068,.34,0),(-.073,.19,0),(.086,.103,0)][int(n.label[-1])-1]
   for sec in [0.,719/24,180.]:kf(n.inputs[1],'default_value',sec,tuple(-sec*k*.72 for k in vel))
 ix=0
 for node0 in list(t.nodes):
  if node0.type=='TEX_IMAGE' and node0.image and 'Light_air' in node0.image.name:
   node0.interpolation='Linear'
   cc=node0.inputs[0].links[0].from_socket
   x,y=node0.location
   v=node(t,'ShaderNodeVectorRotate',x-292,y-73,rotation_type='Z_AXIS')
   send(t,cc,v,'Vector');send(t,[.113,-.846,1.342][ix%3],v,'Angle')
   send(t,v.outputs[0],node0,0);ix+=1
 linear(t)
 box('西湖 • 深水',(0,0,-1.39),(14000,15000,2),m)
 X,Y=np.meshgrid(np.unique(np.r_[np.linspace(-5050,-200,70),np.linspace(-199,-26,117),np.linspace(-25.9,57,264),np.linspace(58,5700,110)]),np.unique(np.r_[np.linspace(-4350,-1370,51),np.linspace(-1369,-1266,176),np.linspace(-1265,-226,86),np.linspace(-225,-40,130),np.linspace(-39,32,262),np.linspace(33,5300,83)]))
 # The world is re-tessellated where the boat passes; the source wave spectra stay intact.
 lake=mesh('微波 • FFT',np.stack([X,Y,X*0],axis=-1).reshape(-1,3),grid(X.shape[1],X.shape[0],False),m,smooth=True)
 om=lake.modifiers.new('西湖 • 带限波谱','OCEAN');om.geometry_mode='DISPLACE'
 if source:
  old=next(md for md in source.modifiers if md.type=='OCEAN')
  for k in ['random_seed','spatial_size','wave_alignment','depth','wave_direction','wave_scale_min','choppiness','wind_velocity']:setattr(om,k,getattr(old,k))
 om.wave_scale=.014;om.resolution=11;om.viewport_resolution=5;om.filepath='//wave_cache/'
 for f in [0.,180.]:kf(om,'time',f,1.+.82*f)
 linear(lake)
 return lake
def lake(boat):
 par,wm,src=legacy()
 water=surface(boat,wm,src)
 group('03  |  雪光');sun=sky()
 return NS(base=par,water=water,sun=sun)


def hoarfrost():
 """Shared optical-depth function for lake, tree crowns, terrain and the island.
 The same low-lying air is sampled on reflection rays so that shores don't cut out."""
 g=D.node_groups.new('初更 • 湖上水气','ShaderNodeTree')
 g.interface.new_socket(name='Surface',in_out='INPUT',socket_type='NodeSocketShader')
 g.interface.new_socket(name='Surface',in_out='OUTPUT',socket_type='NodeSocketShader')
 orig=node(g,'NodeGroupInput',381,-528);out=node(g,'NodeGroupOutput',1482,50)
 pos=node(g,'ShaderNodeNewGeometry',-1720,-127).outputs[0]
 cam=node(g,'ShaderNodeCameraData',-1480,370).outputs['View Distance']
 atm=node(g,'ShaderNodeVectorMath',-1445,-109,operation='MULTIPLY');send(g,pos,atm,0);send(g,(.012,.017,.159),atm,1)
 f=noise(g,atm.outputs[0],.74,3.86,.59,-1208,-72)
 a=node(g,'ShaderNodeSeparateXYZ',-1232,-466);send(g,pos,a,0)
 def mm(op,x,y,x0,y0):return mathnode(g,op,x,y,x0,y0)
 low=mm('MULTIPLY',mm('MAXIMUM',a.outputs[2],0,-998,-409),-.0232,-791,-397)
 low=mm('POWER',2.71828183,low,-589,-398)
 # More extinction near the waterline, with sparse, meandering changes in density
 amount=mm('MULTIPLY',mm('MULTIPLY',low,mm('POWER',f,2.31,-904,-86),-605,-77),.00124,-385,-105)
 sigma=mm('ADD',amount,.00031,-174,-101)
 d=mm('MAXIMUM',mm('SUBTRACT',cam,27,-886,319),0,-590,294)
 depth=mm('MULTIPLY',sigma,d,52,153)
 factor=mm('MULTIPLY',depth,-1,258,139)
 for t,v in [(0,-.78),(14,-1),(45,-1),(62,-.86),(79.96,-.77),(80,-1),(171,-1.12),(180,-1.27)]:kf(factor.node.inputs[1],'default_value',t,v)
 trans=mm('POWER',2.71828183,factor,465,140)
 air=node(g,'ShaderNodeEmission',719,-90)
 for t,c in [(0,(.38,.44,.51)),(2.68,(.39,.45,.52)),(4.63,(.039,.063,.089)),(6.18,(.29,.36,.455)),(8,(.031,.051,.081)),(10.1,(.28,.34,.42)),(13.65,(.023,.034,.047)),(45,(.023,.034,.047)),(53,(.066,.091,.109)),(62,(.131,.173,.202)),(71,(.179,.219,.239)),(79.96,(.179,.219,.239)),(80,(.023,.034,.047)),(165,(.026,.043,.063)),(180,(.048,.071,.088))]:
  kf(air.inputs[0],'default_value',t,rgba(c))
 fin=node(g,'ShaderNodeMixShader',1081,50);send(g,trans,fin,0);send(g,air.outputs[0],fin,1);send(g,orig.outputs[0],fin,2);g.links.new(fin.outputs[0],out.inputs[0])
 for m in list(D.materials):
  if not m.use_nodes or any(k in m.name for k in ['汽 •','手 •','png /','眼','绲边','须 •','腕','毳 •','袍袖']):continue
  t=m.node_tree
  end=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output),None)
  if not end or not end.inputs[0].links:continue
  orig=end.inputs[0].links[0].from_socket
  sub=node(t,'ShaderNodeGroup',*end.location,node_tree=g)
  end.location.x+=285;send(t,orig,sub,0);send(t,sub.outputs[0],end,0)
  m.cycles.emission_sampling='NONE'
 return g

