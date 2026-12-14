# SPDX-License-Identifier: GPL-3.0-or-later
import os,bpy,numpy as np,sys,math,random,json,time,bmesh
from pathlib import Path
from math import pi,sin,cos,radians,exp,sqrt,atan2
from mathutils import Vector,Euler,Matrix
root=Path(os.getenv('WLROOT',Path(__file__).resolve().parent.parent))
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:]
def opt(name,default=''):
 return args[args.index(name)+1] if name in args else default
def include(name):
 f=root/('src/'+name+'.py')
 if opt('id','')=='trialCPU' and (root/('work/trialsrc/'+name+'.py')).exists():f=root/('work/trialsrc/'+name+'.py')
 exec(compile(f.read_text('utf-8-sig'),str(f),'exec'),globals())
mode=opt('mode','block')
block=mode=='block';clay=mode in ['block','gray','wire','steel']
rng=random.Random(991);R=rng.uniform
npgen=np.random.default_rng(51)
st=time.monotonic()
s=bpy.context.scene
s.name='湖山霁雪  |  West Lake'
# New blank background session only
for o in list(s.objects):
 if o.name in {'Cube','Camera','Light'}:bpy.data.objects.remove(o,do_unlink=True)
def coll(name,par=None,linked=True):
 c=bpy.data.collections.new(name)
 if linked:(par or s.collection).children.link(c)
 return c
C=coll('West Lake')
def group(name):
 global G
 G=coll(name,C)
 return G
group('01   |   Camera • 晨航')
def link(o,loc=None,par=None):
 G.objects.link(o)
 if loc is not None:o.location=loc
 if par:o.parent=par
 return o
def empty(name,loc=(0,0,0),par=None):return link(bpy.data.objects.new(name,None),loc,par)
def key(o,fr,prop,val):
 setattr(o,prop,val);o.keyframe_insert(data_path=prop,frame=fr)
def lin(o):
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for pt in fc.keyframe_points:pt.interpolation='LINEAR'
camdata=bpy.data.cameras.new('Optics • 36 mm')
cam=link(bpy.data.objects.new('Aerial | 无人机',camdata));s.camera=cam
camdata.clip_end=24000;camdata.clip_start=.18
s.frame_start=1;s.frame_end=720;s.render.fps=24
def smooth(t,a,b):
 v=max(0,min(1,(t-a)/(b-a)));return v*v*(3-2*v)
def anim(t):
 d1=smooth(t,1,29.8);d2=smooth(t,6,30.8);d3=smooth(t,9,30)
 x=8.6+.96*t+21*d2
 y=-28-1.22*t-145*d1
 z=2.75+.09*t+75*d2
 yaw=-13.8+1.5*smooth(t,0,8)-36.9*d3
 pitch=-3.85-.90*smooth(t,2,10)-9.6*smooth(t,7,27)
 return (x,y,z),(radians(90+pitch),0,radians(-yaw)),28.8-4.8*d1
def flight():
 for f in list(range(1,720,4))+[720]:
  loc,rot,fl=anim((f-1)/24)
  key(cam,f,'location',loc);key(cam,f,'rotation_euler',rot);key(camdata,f,'lens',fl)
 lin(cam);lin(camdata)
flight()
for f,n in [(1,'断桥 · Broken Bridge'),(145,'拉升 · Ascent'),(361,'白堤 · Bai Causeway'),(601,'归舟 · Sculling home')]:s.timeline_markers.new(n,frame=f)
s.render.engine='CYCLES';s.cycles.device='CPU'
s.cycles.samples=int(opt('spp',2));s.cycles.use_adaptive_sampling=False
s.cycles.use_denoising='denoise' in args
s.cycles.max_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=1;s.cycles.transmission_bounces=1
s.cycles.sample_clamp_indirect=6;s.cycles.use_animated_seed=False
s.render.use_persistent_data=True;s.view_settings.view_transform='AgX'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=18
s.render.resolution_x=int(opt('res',800));s.render.resolution_y=round(s.render.resolution_x*9/16);s.render.resolution_percentage=100
s.world.use_nodes=True;w=s.world;w.cycles.sampling_method='NONE'
w.node_tree.nodes.get('Background').inputs[0].default_value=(.82,.88,1,1)
sun=bpy.data.lights.new('Low winter sun','SUN');sun.energy=2.1;sun.angle=.03
light=link(bpy.data.objects.new(sun.name,sun))
light.rotation_euler=Vector((-.65,.75,-.35)).to_track_quat('-Z','Y').to_euler()
def mt(name,color,e=.48):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1)
 p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=e
 p.inputs['Roughness'].default_value=.75
 return m
white=mt('Unshaded clay',(.72,.74,.76))
rock=mt('Grey stone',(.38,.39,.4))
dark=mt('Cold shadows',(.115,.12,.13))
water=mt('West Lake',(.21,.25,.28))
leaf=mt('Branches',(.33,.36,.39))
def assign(o,m):
 if m:o.data.materials.append(m)
 return o
def bev(o,b,seg=2):
 if b:
  mod=o.modifiers.new('Radius %.3fm'%b,'BEVEL');mod.width=b;mod.segments=seg;mod.limit_method='ANGLE';mod.angle_limit=.45;mod.harden_normals=True
 return o
def mesh(name,vs,fs,m=None,loc=None,par=None,b=0,fixed=False,sm=False):
 me=bpy.data.meshes.new(name)
 me.from_pydata(vs,[],fs);me.update()
 if fixed:
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 if sm:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 o=link(bpy.data.objects.new(name,me),loc,par)
 return bev(assign(o,m),b)
def grid(name,data,m=None,sm=True,par=None):
 h,k=data.shape[:2];flat=np.ascontiguousarray(data,dtype='f').ravel()
 q=np.arange(h*k,dtype='i').reshape(h,k)[:-1,:-1].flatten()
 f=np.column_stack([q,q+1,q+k+1,q+k]).astype('i')
 me=bpy.data.meshes.new(name);me.vertices.add(h*k);me.vertices.foreach_set('co',flat)
 me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(q));me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i'))
 if sm:me.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
 me.update()
 return assign(link(bpy.data.objects.new(name,me),None,par),m)
def loft(name,rings,m=None,par=None,b=0,sm=False,loc=None):
 count=len(rings[0]);l=len(rings)
 vs=[v for r in rings for v in r]
 fs=[(j*count+i,j*count+(i+1)%count,(j+1)*count+(i+1)%count,(j+1)*count+i) for i in range(count) for j in range(l-1)]
 fs.extend((tuple(reversed(range(count))),tuple(range(len(vs)-count,len(vs)))))
 return mesh(name,vs,fs,m,loc,par,b,True,sm)
def box(name,loc,dims,m,par=None,b=0):
 x,y,z=[u/2 for u in dims]
 return loft(name,[[(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)] for h in (-z,z)],m,par,b,loc=loc)
def revolve(name,loc,profile,m,par=None,n=16,b=0,sm=False,ang=0):
 phi=[2*pi*i/n+ang for i in range(n)]
 return loft(name,[[(r*cos(a),r*sin(a),z) for a in phi] for z,r in profile],m,par,b,sm,loc)
def cut(obj,cutter):
 q=obj.modifiers.new('Arch • clear opening','BOOLEAN');q.solver='EXACT';q.operation='DIFFERENCE';q.object=cutter
 cutter.display_type='WIRE';cutter.hide_render=True;cutter.hide_set(True)
def instance(name,c,loc,scale=1,rot=0,par=None):
 o=empty(name,loc,par);o.instance_type='COLLECTION';o.instance_collection=c;o.scale=(scale,)*3 if np.isscalar(scale) else scale;o.rotation_euler.z=rot;o.empty_display_size=.1
 return o
def array(o,n,offset):
 a=o.modifiers.new('Bays | 间距','ARRAY');a.use_relative_offset=False;a.use_constant_offset=True;a.constant_offset_displace=offset;a.count=n
def deck(x,L=61):return 1.08+3.27*(1-abs(x/L)**1.42)
def arch(x0,y0,L,mat,name):
 steps=np.linspace(-L,L,61)
 host=loft(name,[[(x,-4.32,-1),(x,4.32,-1),(x,4.32,deck(x,L)),(x,-4.32,deck(x,L))] for x in steps],mat,loc=(x0,y0,0))
 path=[(-3.05,-2)]+[(3.05*cos(a),.27+3.05*sin(a)) for a in np.linspace(pi,0,65)]+[(3.05,-2)]
 cutter=loft(name+' | Cut 6.1 m',[[(x,y,z) for x,z in path] for y in [-6,6]],loc=(x0,y0,0))
 cut(host,cutter);return bev(host,.016 if not block else 0)
def sample_ground(x,y):
 ax=land[0,:,0];ay=land[:,0,1]
 ix=np.clip(np.searchsorted(ax,x)-1,0,len(ax)-2);iy=np.clip(np.searchsorted(ay,y)-1,0,len(ay)-2)
 dx=(x-ax[ix])/(ax[ix+1]-ax[ix]);dy=(y-ay[iy])/(ay[iy+1]-ay[iy])
 dz0=land[iy,ix,2]*(1-dx)+land[iy,ix+1,2]*dx
 dz1=land[iy+1,ix,2]*(1-dx)+land[iy+1,ix+1,2]*dx
 return dz0*(1-dy)+dz1*dy
def bank():
 global land
 land=np.load('work/'+('proxy' if block else 'land')+'.npy')
 if not block:
  X=land[:,:,0];Y=land[:,:,1];Z=land[:,:,2]
  shore=np.asarray(places['shore'][22:])[::-1]
  setback=Y-np.interp(X,shore[:,0],shore[:,1])
  ramp=np.clip((setback-7)/44,0,1)
  w0=(X>-1310)&(X<80)&(setback>-6)&(Z>0)
  Z[w0]=1.095+(Z[w0]-1.095)*(ramp[w0]**2*(3.-2.*ramp[w0]))
  for i,(x,y,z,dx,dy,ang) in enumerate(places['buildings']):
   lands=sample_ground(x,y)
   if lands>0:places['buildings'][i][2]=float(lands)
 return grid('Terrain',land,rock)
def boattr(t):return (-121+1.16*t,-95+.25*t,.0)
places=json.load(open('work/places.json'))
if block:
 group('02   |   Layout')
 bank()
 box('Lake',(-1500,-800,-2.5),(9100,5200,5),water)
 arch(0,0,61,rock,'Bridge');arch(-539,2.5,60,rock,'Jindai')
 for flip in [-1,1]:
  for h in [-1,1]:
   a=box('Parapet',(flip*30.5,h*4.14,3.48),(61.15,.25,.8),rock)
   a.rotation_euler.y=flip*.053
 for x,l in [(-270,418),(-740,282)]:
  box('Causeway',(x,2,-.2),(l,30,2.6),white)
  for side in [-1,1]:
   tr=revolve('Grove',(x-l/2+17,2+side*10,1.1),[(0,.35),(3,.6),(5,4.4),(8,3.2),(11,.6)],leaf,n=7)
   array(tr,int((l-23)/10),(10,0,0))
 for x,y,z,dx,dy,ang in places['buildings'][:150]:
  b=box('Houses',(x,y,z+1.8),(dx,dy,8),white);b.rotation_euler.z=ang
 revolve('Baochu',(6.73,443.77,57),[(-2,6),(10,4.6),(45,2),(50,.25)],dark,n=8)
 box('Boat',boattr(28),(8,1.9,2.3),dark)
 s.cycles.max_bounces=0
else:include('production')
if 'gpu' in args or 'optix' in args:
 engine='OPTIX' if 'optix' in args else 'HIP'
 pref=bpy.context.preferences.addons['cycles'].preferences;pref.compute_device_type=engine;pref.refresh_devices()
 for d in pref.devices:
  d.use=d.type==engine;print('Device',d.name,d.use)
 assert any(d.use and d.type==engine for d in pref.devices),engine+' not available'
 s.cycles.device='GPU'
 if engine=='OPTIX':
  s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
  s.cycles.denoising_use_gpu=True
  print("OPTIX detected",flush=True)
if 'stage' in args:include('stage')
if 'save' in args:
 s.frame_set(int(opt('start',1)));bpy.context.preferences.filepaths.save_version=0
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.overlay.show_overlays=False;area.spaces.active.clip_end=16000;area.spaces.active.shading.color_type='MATERIAL'
 s.render.filepath='//frames/'
 if 'pack' in args:bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(root/opt('save')),compress=True)
print('READY',len(s.objects),'objects',round(time.monotonic()-st,3),flush=True)
for f in opt('frames','1,220,420,720').split(','):
 if not f:continue
 now=time.monotonic();s.frame_set(int(f));s.render.filepath=str(root/('review/'+opt('id',mode)+'_'+f+'.png'))
 if f.startswith('0'):
  cam.animation_data_clear();camdata.animation_data_clear();camdata.type='ORTHO';camdata.ortho_scale=float(opt('ortho',155))
  axis={'01':(0,-73,0),'02':(60,0,0),'03':(0,0,230)}[f]
  cam.location=Vector(axis)+Vector((0,0,2));cam.rotation_euler=(-Vector(axis)).to_track_quat('-Z','Y').to_euler()
 bpy.ops.render.render(write_still=True)
 print('FRAME',f,round(time.monotonic()-now,3),flush=True)
