# SPDX-License-Identifier: GPL-3.0-or-later
"""湖心亭看雪 • shared construction kit / metres, RGB swatches in sRGB."""
import bpy,sys,os,math,random,time,json,pickle
import numpy as np
from math import pi,cos,sin,tan,sqrt,atan2,acos,exp,hypot,radians,degrees,ceil,floor,tau
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler
from pathlib import Path
from types import SimpleNamespace as NS
R=Path(__file__).resolve().parents[1]; A=R/'assets'
sc=bpy.context.scene; D=bpy.data
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
t0=time.perf_counter()
def status(*a):print('HUXIN',round(time.perf_counter()-t0,2),*a,flush=True)
def opt(k,d=None):return arg[arg.index(k)+1] if k in arg else d
def rad(*v):return tuple(radians(x) for x in v)
def lerp(a,b,u):return a+(b-a)*u
def sat(f):return min(1,max(0,f))
def ease(f):f=sat(f);return f*f*(3-2*f)
def rng(s):return random.Random(s)
def norm(v):return V(v).normalized()
def srgb(s):
 if type(s)!=str:return tuple(s)[:3]
 return tuple((u/12.92 if u<=.04045 else ((u+.055)/1.055)**2.4) for u in [int(s.lstrip('#')[j:j+2],16)/255 for j in (0,2,4)])
def rgba(s):return (*srgb(s),1)
def scaled(c,f):return tuple(x*f for x in srgb(c))
def ftime(t):return 1+round(24*t)
def kf(o,path,t,value):
 setattr(o,path,value);o.keyframe_insert(data_path=path,frame=ftime(t))
def anim(o,path,keys):
 for t,v in keys:kf(o,path,t,v)
def show(o,start,end):
 for k in ('hide_render','hide_viewport'):
  anim(o,k,[(0,True),(start,False),(end,True)])
def active_channels(o):
 ad=o.animation_data
 if not ad or not ad.action:return []
 # Actions with mesh deformation and transforms have separate Key and Object slots.
 return [fc for layer in ad.action.layers for st in layer.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for fc in bag.fcurves]
def linear(o):
 if o.animation_data and o.animation_data.action:
  for fc in active_channels(o):
   for k in fc.keyframe_points:k.interpolation='LINEAR'
def group(name,parent=None):
 global active
 co=D.collections.new(name);(parent or sc.collection).children.link(co);active=co;return co
active=sc.collection
def use(co):
 global active
 active=co
def obj(name,data=None,par=None,pos=(0,0,0),rot=(0,0,0)):
 o=D.objects.new(name,data);active.objects.link(o);o.parent=par;o.location=pos;o.rotation_euler=rot
 if data is None:o.empty_display_size=.045;o.empty_display_type='PLAIN_AXES'
 return o
def pivot(name,par=None,pos=(0,0,0),rot=(0,0,0)):return obj(name,None,par,pos,rot)
def linked(name,source,par=None,pos=(0,0,0),rot=(0,0,0)):
 o=source.copy();o.name=name;active.objects.link(o);o.parent=par;o.location=pos;o.rotation_euler=rot
 return o
def mesh(name,v,f,mat=None,par=None,pos=(0,0,0),rot=(0,0,0),smooth=False,uv=None,indices=None):
 me=D.meshes.new(name)
 if isinstance(v,np.ndarray):v=v.tolist()
 me.from_pydata(v,[],f);me.update()
 o=obj(name,me,par,pos,rot)
 if mat:
  for m in mat if isinstance(mat,(tuple,list)) else [mat]:me.materials.append(m)
 if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 if uv is not None:me.uv_layers.new(name='织纹 UV').data.foreach_set('uv',np.asarray(uv,'f').ravel())
 if indices is not None:me.polygons.foreach_set('material_index',np.asarray(indices,np.int32))
 return o
def smooth(o):o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));return o
def bevel(o,w=.003,n=2):
 if w<=0:return o
 m=o.modifiers.new('磨边 • arris','BEVEL');m.width=w;m.segments=n;m.harden_normals=True;m.limit_method='ANGLE';m.angle_limit=.5
 return o
def subdiv(o,n=1,view=1):
 if n>0 and '--nosub' not in arg:
  m=o.modifiers.new('柔化 • catmull','SUBSURF');m.levels=min(n,view);m.render_levels=n;m.show_only_control_edges=True
 return o
def solid(o,w):
 m=o.modifiers.new('双层 • lining','SOLIDIFY');m.thickness=w;m.offset=-1
 return o
def shape(o,name,coords,relative=True):
 if o.data.shape_keys is None:o.shape_key_add(name='Basis',from_mix=False)
 sk=o.shape_key_add(name=name,from_mix=False)
 p=np.asarray(coords,'f').ravel().copy()
 if relative:
  z=np.zeros_like(p);o.data.vertices.foreach_get('co',z);p+=z
 sk.data.foreach_set('co',p)
 return sk
cubeF=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def cubev(d):
 x,y,z=[i*.5 for i in d]
 return [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
boxes={}
def box(name,p,d,mat,par=None,b=0,rot=(0,0,0),n=2):
 k=(tuple(d),mat)
 if k not in boxes:
  o=mesh(name,cubev(d),cubeF,mat,par,p,rot);boxes[k]=o.data
 else:o=obj(name,boxes[k],par,p,rot)
 return bevel(o,b,n)
def beam(name,p,q,w,h,mat,par=None,b=.002):
 a=V(p);c=V(q);o=box(name,(a+c)*.5,((c-a).length,w,h),mat,par,b)
 o.rotation_euler=(c-a).to_track_quat('X','Z').to_euler();return o
def grid(n,h,cycle=True,flip=False,caps=False):
 f=[]
 for j in range(h-1):
  for i in range(n if cycle else n-1):
   a=j*n+i;b=j*n+(i+1)%n
   f.append((a,b,b+n,a+n))
 if caps:f.extend([tuple(reversed(range(n))),tuple(range(n*(h-1),n*h))])
 return [tuple(reversed(fl)) for fl in f] if flip else f
def surf(name,rows,mat,par=None,pos=(0,0,0),rot=(0,0,0),cycle=True,caps=False,flip=False,smooth=True,sub=0):
 n=len(rows[0]);k=len(rows)
 return subdiv(mesh(name,[v for row in rows for v in row],grid(n,k,cycle,flip,caps),mat,par,pos,rot,smooth),sub)
def ring(name,profiles,mat,par=None,pos=(0,0,0),rot=(0,0,0),n=32,sub=0,caps=True,jit=None,smooth=True):
 rows=[]
 for i,profile in enumerate(profiles):
  z,x,*etc=profile;y,dx,dy=(etc+[0]*(3-len(etc)))[:3];y=y if y!=0 else x
  row=[]
  for j in range(n):
   u=j*tau/n
   v=V((dx+x*sin(u),dy-y*cos(u),z))
   if jit:v=jit(v,u,i)
   row.append(v)
  rows.append(row)
 return surf(name,rows,mat,par,pos,rot,True,caps,False,smooth,sub)
def lathe(name,p,profile,mat,par=None,n=48,sub=1,rot=(0,0,0)):
 return ring(name,profile,mat,par,p,rot,n,sub)
uvs={}
def ell(name,p,d,mat,par=None,rot=(0,0,0),n=20,h=None):
 h=h or max(7,n//2);k=(n,h,mat)
 if k not in uvs:
  o=ring(name,[(sin(v*pi/h),cos(v*pi/h)) for v in np.arange(1,h)-h*.5],mat,par,p,rot,n)
  uvs[k]=o.data
 else:o=obj(name,uvs[k],par,p,rot)
 o.scale=d if type(d) not in (float,int) else (d,)*3
 return o
def cyl(name,p,r,h,mat,par=None,rot=(0,0,0),b=.001,n=24):
 return bevel(ring(name,[(-h*.5,r),(h*.5,r)],mat,par,p,rot,n,smooth=False if n<16 else True),b)
def rod(name,a,b,r,mat,par=None,n=16,bev=.0004):
 v=V(b)-V(a);return cyl(name,V(a)+v*.5,r,v.length,mat,par,v.to_track_quat('Z','Y').to_euler(),bev,n)
def tor(name,p,r,w,mat,par=None,rot=(0,0,0),n=40,m=8):
 row=[(w*sin(i*tau/m),r+w*cos(i*tau/m)) for i in range(m+1)]
 return ring(name,row,mat,par,p,rot,n,caps=False)
def strands(name,paths,w,mat,par=None,steps=0,loop=False,res=1):
 cu=D.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=w;cu.resolution_u=max(1,steps);cu.bevel_resolution=res
 cu.use_fill_caps=True;cu.materials.append(mat)
 for pts in paths:
  if len(pts)<2:continue
  s=cu.splines.new('NURBS' if steps else 'POLY');s.points.add(len(pts)-1)
  p=np.asarray(pts,'f')
  s.points.foreach_set('co',np.column_stack((p[:,:3],np.ones(len(p),'f'))).ravel())
  if p.shape[1]>3:s.points.foreach_set('radius',np.ascontiguousarray(p[:,3]))
  s.use_cyclic_u=loop
  if steps:s.order_u=min(4,len(pts));s.use_endpoint_u=not loop;s.resolution_u=steps
 return obj(name,cu,par)
def cord(name,pts,w,mat,par=None,steps=3,loop=False,res=2):return strands(name,[pts],w,mat,par,steps,loop,res)
class Batch:
 def __init__(self,m):self.v=[];self.f=[];self.i=[];self.mat=m if isinstance(m,(tuple,list)) else [m]
 def add(self,v,f,i=0):
  j=len(self.v);self.v.extend(v);self.f.extend(tuple(j+int(u) for u in face) for face in f);self.i.extend([i]*len(f))
 def box(self,p,d,i=0,rot=None):
  q=V(p);mm=Euler(rot).to_matrix() if rot is not None else None
  self.add([(mm@V(w) if mm else V(w))+q for w in cubev(d)],cubeF,i)
 def stick(self,a,b,r,i=0,n=8,r2=None):
  a=V(a);b=V(b);m=(b-a).to_track_quat('Z','Y');u=[m@V((cos(j*tau/n),sin(j*tau/n),0)) for j in range(n)]
  self.add([a+x*r for x in u]+[b+x*(r if r2 is None else r2) for x in u],grid(n,2,True,False,True),i)
 def finish(self,name,par=None,b=0,smooth=False,pos=(0,0,0),rot=(0,0,0)):
  return bevel(mesh(name,self.v,self.f,self.mat,par,pos,rot,smooth,indices=self.i),b)

def node(tree,typ,x=0,y=0,**kw):
 n=tree.nodes.new(typ);n.location=(x,y)
 for k,v in kw.items():setattr(n,k,v)
 return n
def send(t,v,n,key):
 if hasattr(v,'is_output'):t.links.new(v,n.inputs[key])
 else:n.inputs[key].default_value=v
def mathnode(t,op,a,b=None,x=0,y=0):
 n=node(t,'ShaderNodeMath',x,y,operation=op);send(t,a,n,0)
 if b is not None:send(t,b,n,1)
 return n.outputs[0]
def mix(t,a,b,fac=.5,mode='MIX',x=-230,y=0):
 n=node(t,'ShaderNodeMixRGB',x,y,blend_type=mode);send(t,fac,n,0);send(t,a,n,1);send(t,b,n,2);return n.outputs[0]
def newmat(name,col,rough=.48,metal=0,glow=0,coat=0,sheen=0):
 if name in D.materials:return D.materials[name]
 m=D.materials.new(name);m.diffuse_color=rgba(col);m.roughness=rough;m.metallic=metal;m.use_nodes=True
 t=m.node_tree;p=t.nodes.get('Principled BSDF');p.location=(90,200);t.nodes['Material Output'].location=(465,200)
 for k,v in [('Base Color',rgba(col)),('Roughness',rough),('Metallic',metal),('Coat Weight',coat),('Sheen Weight',sheen),('Sheen Roughness',.6),('Emission Color',rgba(col)),('Emission Strength',glow)]:send(t,v,p,k)
 return m
def tp(m):return m.node_tree,m.node_tree.nodes['Principled BSDF']
def tex(t,path,x=-800,y=0,non=False,coord=None):
 im=D.images.load(str(path),check_existing=True)
 if non:im.colorspace_settings.name='Non-Color'
 n=node(t,'ShaderNodeTexImage',x,y,image=im)
 if coord is not None:
  n.projection='BOX';n.projection_blend=.23
  send(t,coord,n,0)
 return n
def coords(t,scales=(1,1,1),key='Object',xyz=(-1150,0)):
 x,y=xyz;c=node(t,'ShaderNodeTexCoord',x-210,y);cc=c.outputs[key]
 if scales!=(1,1,1):
  m=node(t,'ShaderNodeVectorMath',x,y,operation='MULTIPLY');send(t,cc,m,0);send(t,scales,m,1);cc=m.outputs[0]
 return cc
def noise(t,cc,scale,detail=3.8,rough=.62,x=-820,y=0):
 n=node(t,'ShaderNodeTexNoise',x,y)
 if cc is not None:send(t,cc,n,0)
 for k,v in [('Scale',scale),('Detail',detail),('Roughness',rough)]:send(t,v,n,k)
 return n.outputs[0]
def bump(t,p,val,d,s=.3,x=-150,y=-240):
 n=node(t,'ShaderNodeBump',x,y);send(t,s,n,'Strength');send(t,d,n,'Distance');send(t,val,n,'Height');send(t,n.outputs[0],p,'Normal')
 return n
def patina(name,c,rough=.55,metal=0,scale=15,d=.002,amount=.36,sheen=0,coat=0,stretch=(1,1,1)):
 if name in D.materials:return D.materials[name]
 m=newmat(name,c,rough,metal,coat=coat,sheen=sheen)
 t,p=tp(m);cc=coords(t,stretch);v=noise(t,cc,scale,4.5)
 send(t,mix(t,rgba(scaled(c,1-amount)),rgba(scaled(c,1+amount)),v,x=-460,y=270),p,'Base Color')
 if d:bump(t,p,noise(t,cc,scale*4,2.8,x=-780,y=-330),d,.37)
 return m
def mapped(name,stem,col,scale=1,rough=.54,intensity=.84,bstrength=.3,dist=.003,stretch=(1,1,1),metal=0,sheen=0,coat=0):
 if name in D.materials:return D.materials[name]
 m=newmat(name,col,rough,metal,sheen=sheen,coat=coat);t,p=tp(m)
 cc=coords(t,tuple(i*scale for i in stretch))
 def fn(kind):
  a=A/(stem+'_'+kind+'.jpg')
  return a if a.exists() else R.parent/'ref'/a.name
 if fn('diff').exists():
  color=tex(t,fn('diff'),-860,610,False,cc).outputs[0]
  send(t,mix(t,rgba(col),color,intensity,'MULTIPLY',-360,380),p,'Base Color')
 if fn('rough').exists():
  rf=tex(t,fn('rough'),-860,270,True,cc).outputs[0]
  send(t,mix(t,(rough,rough,rough,1),rf,.33,'MIX',-420,140),p,'Roughness')
 if fn('disp').exists() and dist:
  m1=tex(t,fn('disp'),-860,-120,True,cc)
  bump(t,p,m1.outputs[0],dist,bstrength)
 return m
def cloth(name,col,variant=0,thick=.0008):
 if name in D.materials:return D.materials[name]
 m=mapped(name,['poly_wool_herringbone','quatrefoil_jacquard_fabric','wool_boucle'][variant],col,[2.8,2.4,3.7][variant],.67 if variant!=1 else .52,[.51,.545,.61][variant],.51,thick,sheen=[.085,.074,.14][variant])
 t,p=tp(m);p.inputs['Specular IOR Level'].default_value=.24
 col0=p.inputs['Base Color'].links[0].from_socket
 cc=coords(t,(1,1,.54),xyz=(-1450,-674))
 v=noise(t,cc,89,3,.64,-1160,-640);fine=noise(t,cc,624,2.1,.59,-900,-887)
 ink=mix(t,(.55,.52,.51,1.),(1.39,1.35,1.27,1.),v,x=-819,y=-585)
 send(t,mix(t,col0,ink,.383,'MULTIPLY',-117,553),p,'Base Color')
 normal=p.inputs['Normal'].links[0].from_socket
 warp=bump(t,p,fine,.000239,.35,-143,-576);send(t,normal,warp,'Normal')
 return m
def light(name,p,power,col,diam=.1,par=None,aim=None,size_y=None):
 l=D.lights.new(name,'AREA' if aim is not None else 'POINT');l.color=srgb(col);l.energy=power
 ob=obj(name,l,par,p)
 ob.visible_glossy=False;ob.visible_transmission=False
 if aim is not None:
  ob.rotation_euler=(V(aim)-V(p)).to_track_quat('-Z','Y').to_euler()
  l.shape='DISK' if not size_y else 'RECTANGLE';l.size=diam
  if size_y:l.size_y=size_y
 else:l.shadow_soft_size=diam
 return ob
def camera(name,pos,target,lens=50,par=None,stop=0,shift=0):
 c=D.cameras.new(name);c.lens=lens;c.sensor_width=36;c.clip_start=.017;c.clip_end=13500;c.shift_y=shift
 o=obj(name,c,par,pos);o.rotation_euler=(V(target)-V(pos)).to_track_quat('-Z','Y').to_euler()
 c.dof.use_dof=bool(stop)
 if stop:c.dof.focus_distance=(V(target)-V(pos)).length;c.dof.aperture_fstop=stop;c.dof.aperture_blades=9
 sc.camera=o;return o
def mark(cam,t,title=None):
 m=sc.timeline_markers.new(title or cam.name,frame=ftime(t));m.camera=cam;return m
def setup(w=1280,h=720,samples=12):
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples
 sc.cycles.use_denoising=True;sc.cycles.denoiser='OPENIMAGEDENOISE'
 sc.cycles.max_bounces=5;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.transmission_bounces=3;sc.cycles.transparent_max_bounces=8;sc.cycles.volume_bounces=0
 sc.cycles.sample_clamp_indirect=4;sc.cycles.use_light_tree=True
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100;sc.render.fps=24;sc.render.fps_base=1
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.render.image_settings.compression=12
 sc.render.film_transparent=False;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=0
 sc.render.use_motion_blur=False
def world(col='cddcf0',strength=.4):
 w=D.worlds.new('天光 • Softbox');w.use_nodes=True;sc.world=w
 n=w.node_tree.nodes['Background'];n.inputs[0].default_value=rgba(col);n.inputs[1].default_value=strength
def expose(path,f=1):
 sc.frame_set(f);sc.render.filepath=str(R/path);bpy.ops.render.render(write_still=True)
def clear():
 bpy.ops.object.select_all(action='SELECT')
 bpy.ops.object.delete(use_global=True)
 for co in list(D.collections):D.collections.remove(co)
 D.orphans_purge(do_recursive=True)

