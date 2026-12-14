# SPDX-License-Identifier: GPL-3.0-or-later
"""Bind the pavilion guest's moustache to his deforming upper lip.
An extra camera-detail groom is active from shot 16's cut until the next camera.
The actor's chosen voice, body motion and expressions remain locked."""
from pathlib import Path
import sys,os,json,hashlib,time,math,bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector as V
start=time.time()
D=bpy.data;s=bpy.context.scene
def say(*xs):print('GROOM',round(time.time()-start,2),*xs,flush=True)
path=Path(D.filepath);deck=Path(__file__).resolve().parent
remote='--unit' in sys.argv
trial='--trial' in sys.argv
sha=lambda q:hashlib.sha256(q.read_bytes()).hexdigest()
if trial:
 up=Path(__file__).resolve().parents[1]
 src=(deck/'guest.py').read_text('utf-8-sig').split('bpy.context.preferences.filepaths.save_version=0')[0]
 exec(compile(src,str(deck/'guest.py'),'exec'),{'__file__':str(deck/'guest.py')})
else:assert sha(path)=='497f67ab2bef0960411d77a46c3c8c8f68362dba51f8a7e2adca0ff6ae0bbd90'
tgt=deck if remote else (path.parent.parent/'test'/'beard' if trial else path.parent)
tgt.mkdir(exist_ok=True,parents=True)
out=tgt/('Huxin.blend' if remote else 'Portrait.blend')
guest=D.objects['面部 • 客一 · 赭']
head=guest.parent;face=guest.data
keys=face.shape_keys
rng=np.random.default_rng(17535)
s.frame_set(2439)
def read_arr(q):
 y=np.empty(len(q)*3,dtype='f');q.foreach_get('co',y);return y.reshape(-1,3)
face.calc_loop_triangles()
poly=np.array([t.vertices[:] for t in face.loop_triangles],dtype=int)
states=np.array([read_arr(q.data) for q in keys.key_blocks])
names=list(keys.key_blocks.keys())
ref=states[0]
tree=BVHTree.FromPolygons(ref,poly,all_triangles=True)
# Draw each follicle on a triangle of undeformed skin. Keep barycentric coordinates,
# not a closest point recalculated every frame. This prevents a root sliding to another lip.
def mapping(x,z):
 q,normal,i,dist=tree.ray_cast(V((float(x),-.185,float(z))),V((0,1,0)))
 if q is None or q.y>-.040:return None
 return i,q.y
def binds(coord):
 coord=np.array(coord)
 sel=np.empty(len(coord),'i')
 hits=np.empty_like(coord)
 for i,(x,y,z) in enumerate(coord):
  val=mapping(x,z)
  if val:fid,Y=val;p=(x,Y,z)
  else:
   q,n,fid,d=tree.find_nearest(V((float(x),float(y),float(z))))
   p=q[:]
  hits[i]=p;sel[i]=fid
 tri=poly[sel]
 a,b,c=ref[tri].transpose(1,0,2)
 u=b-a;v=c-a;d=hits-a
 mul=lambda x,y:(x*y).sum(1)
 uu=mul(u,u);uv=mul(u,v);vv=mul(v,v)
 du=mul(d,u);dv=mul(d,v);det=np.maximum(1e-22,uu*vv-uv*uv)
 p=(du*vv-dv*uv)/det;q=(dv*uu-du*uv)/det
 weights=np.stack((1-p-q,p,q),axis=-1).clip(0,1)
 weights=weights/weights.sum(1)[:,None]
 delta=np.einsum('bntj,nt->bnj',(states-ref)[:,tri,:],weights)
 return hits,delta
def set_range(obj,main):
 for f,m in [(1,False),(2418,False),(2419,True),(2500,True),(2501,False),(4320,False)]:
  for k in ('hide_render','hide_viewport'):
   setattr(obj,k,(not m) if main else m)
   obj.keyframe_insert(data_path=k,frame=f,group='第十六镜')
def setup(parent,name):
 t=D.objects.new(name,None)
 parent.users_collection[0].objects.link(t)
 t.parent=head;t.empty_display_size=.014;t.empty_display_type='PLAIN_AXES'
 return t
meta=[];clumps=[]
for kind,label in [('lip','髭 • 上唇.002'),('chin','须根 • 颌.002')]:
 old=D.objects[label]
 fresh=setup(old,'客一 • 近景'+('髭' if kind=='lip' else '颏须'))
 for source in sorted(old.children,key=lambda o:o.name):
  lower=kind=='chin'
  whisk=source.name.startswith('须 • 鬓')
  ob=source.copy();ob.data=source.data.copy();ob.name='客一近景 • '+source.name
  source.users_collection[0].objects.link(ob);ob.parent=fresh
  cu=ob.data
  n=len(cu.splines)
  m=len(cu.splines[0].points)
  assert not cu.shape_keys and source.animation_data is None
  spine=np.array([[pt.co[:3]for pt in seg.points] for seg in cu.splines])
  rad=np.array([[pt.radius for pt in seg.points] for seg in cu.splines])
  t=np.arange(m)[None,:]/(m-1)
  x0=spine[:,0,0];z0=spine[:,0,2]
  if not lower:
   # Leave a small central parting. The swept hairs overlap naturally above the mouth.
   sign=np.where(x0<0,-1.,1.)[:,None]
   u=np.abs(x0)/.023
   z=np.clip(z0+rng.normal(0,.00068,n),-.0233-.0029*u,-.0124-.0042*u)
   spine[:,:,2]+=(z-z0)[:,None]*(1-.84*t)
   shift=np.clip((.0235-np.abs(x0))/.0235,0,1)
   spine[:,:,0]+=sign*(rng.normal(0,.00051,(n,1))*np.sin(t*2.96)+.0007*shift[:,None]*(1-t))
   spine[:,:,2]+=rng.normal(0,.00088,(n,1))*t
   rad*=np.interp(t,[0,.16,.46,.99],[.49,.90,.94,.89])
  elif not whisk:
   # Feather the old geometric chin edge. Free tips narrow and vary in length.
   u=np.clip(abs(x0)/.048,0,1)
   side=np.clip((u-.66)/.33,0,1)
   stretch=np.clip(.997+rng.normal(0,.068,n)-.22*side,.64,1.15)
   spine[:,:,2]=z0[:,None]+(spine[:,:,2]-z0[:,None])*stretch[:,None]
   spine[:,:,0]+=rng.normal(0,.00063,(n,1))*t
   spine[:,:,1]+=(rng.normal(0,.00154,(n,1))-.0013)*t
   rad*=np.interp(t,[0,.15,.4,1],[.36,.84,.94,.87])*(1.-.34*side[:,None])
  # Roots under the skin by 0.09 mm, with the next guide above it. Bend around the
  # surface in the first third. Fade the local correction towards the unsupported tip.
  surface,delta=binds(spine[:,0])
  if whisk:
   spine[:,:,1]+=(surface[:,1]-spine[:,0,1]+.00009)[:,None]
   disp=np.broadcast_to(delta[:,:,None,:],(len(names),n,m,3)).copy()
  elif lower:
   # Follow the local jaw animation rather than the mouth's rigid centre.
   dy=surface[:,1]-spine[:,0,1]+.00008
   spine[:,:,1]+=dy[:,None]*(1.-t*.59)
   for j in [1,2,3]:
    touch,_=binds(spine[:,j])
    spine[:,j,1]=np.minimum(spine[:,j,1],touch[:,1]-.0011*j)
   disp=np.broadcast_to(delta[:,:,None,:],(len(names),n,m,3)).copy()
  else:
   surf,flow=binds(spine.reshape(-1,3))
   surf=surf.reshape(n,m,3);flow=flow.reshape(len(names),n,m,3)
   # Avoid sampling lower jaw or the lip interior across a mouth opening.
   rel=(spine[:,:,2]<-.0252)&(abs(spine[:,:,0])<.0248)
   w=np.interp(t,[0,.12,.45,.86,1],[1,.83,.57,.22,.04])*(~rel)
   disp=flow*w[None,:,:,None]+delta[:,:,None,:]*(1.-w[None,:,:,None])
   rough=rng.uniform(.00031,.00142,(n,1))*np.sin(t*2.89)
   lift=np.interp(t,[0,1/6,.54,1],[-.00012,.00122,.00215,.00107])+rough
   center=surface[:,1,None]+.00008-.0032*np.sin(t*2.36)+.0037*t*t
   depth=np.minimum(surf[:,:,1]-lift,center)
   spine[:,:,1]=np.minimum(depth,spine[:,:,1]-.00048)
   spine[:,0,1]=surface[:,1]+.00009
   # Gently sweep the ends toward the corners instead of making a hard, uniform stripe.
   spine[:,:,0]+=rng.normal(0,.0006,(n,1))*t**1.45
   b=names.index('round')
   disp[b,:,:,1]-=np.sin(t*2.96)*.00132
   clumps.append(ob)
  for idx,seg in enumerate(cu.splines):
   seg.points.foreach_set('co',np.ascontiguousarray(np.column_stack((spine[idx],np.ones(m))),dtype='f').ravel())
   seg.points.foreach_set('radius',np.ascontiguousarray(rad[idx],dtype='f'))
  # Shared action slots maintain the same Bézier tangents as the actual lip and jaw.
  for k,name in enumerate(names):
   block=ob.shape_key_add(name=name,from_mix=False)
   assert len(block.data)==n*m
   if k:block.data.foreach_set('co',np.ascontiguousarray(spine+disp[k],dtype='f').ravel())
  ad=cu.shape_keys.animation_data_create();ad.action=keys.animation_data.action;ad.action_slot=keys.animation_data.action_slot
  set_range(source,False);set_range(ob,True)
  meta.append(dict(original=source.name,object=ob.name,strands=n,controls=m))
  say(ob.name,n,m)
  assert np.isfinite(spine).all() and np.isfinite(disp).all()
for frame in (2418,2419,2439,2451,2460,2482,2499,2500,2501):
 s.frame_set(frame);bpy.context.view_layer.update()
 for row in meta:
  ob=D.objects[row['object']]
  assert bool(ob.hide_render)==(frame<2419 or frame>2500) and ob.hide_render!=D.objects[row['original']].hide_render
  for k in names:
   assert abs(keys.key_blocks[k].value-ob.data.shape_keys.key_blocks[k].value)<.00001,(frame,ob.name,k)
s.frame_set(2439)
s.camera=next(m.camera for m in s.timeline_markers if m.frame==2419)
bpy.context.preferences.filepaths.save_version=0
if not trial or '--save' in sys.argv:
 temp=out.with_name('next.blend')
 bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=False)
 os.replace(temp,out)
 report=dict(sha256=sha(out),input_sha256=sha(path),strands=meta,first=2419,last=2500,voice='echo3')
 (tgt/'portrait.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
 say('saved',sha(out))
if '--preview' in sys.argv:
 s.render.resolution_x=2320;s.render.resolution_y=1305;s.render.resolution_percentage=100
 s.render.use_border=True;s.render.use_crop_to_border=True
 s.render.border_min_x=.363;s.render.border_max_x=.646;s.render.border_min_y=.223;s.render.border_max_y=.592
 s.cycles.samples=6;s.cycles.adaptive_min_samples=3;s.cycles.max_bounces=3
 s.cycles.device='CPU';s.render.use_persistent_data=True;s.cycles.denoising_use_gpu=False
 s.render.image_settings.color_depth='8';s.render.image_settings.file_format='PNG'
 for f in [2439,2451,2419,2482,2494]:
  s.frame_set(f);s.camera=next(m.camera for m in s.timeline_markers if m.frame==2419)
  s.render.filepath=str(tgt/('detail_%04d.png'%f))
  bpy.ops.render.render(write_still=True)
  say('preview',f)

