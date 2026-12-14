# SPDX-License-Identifier: GPL-3.0-or-later
"""Read-only Blender 4.5 preflight. Invoke on a saved project with --python-exit-code."""
import bpy,sys,hashlib,json,pathlib,time,collections,datetime
import numpy as np
from mathutils import Vector,Quaternion
D=bpy.data;s=bpy.context.scene
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
file=pathlib.Path(bpy.data.filepath)
jfile=pathlib.Path(a[0]).resolve() if a else file.parent/'shots.json'
out=pathlib.Path(a[1]).resolve() if len(a)>1 else file.parent/'preflight.json'
out.parent.mkdir(parents=True,exist_ok=True)
shots=json.loads(jfile.read_text('utf8'))
markers=sorted((m for m in s.timeline_markers if m.camera),key=lambda x:x.frame)
report={'schema_version':'1.0','generated_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':file.name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'blender':bpy.app.version_string,'checks':[],'not_evaluated':['Exhaustive interpenetration, dynamic surface flicker and artistic approval are separate visual reviews.'],'intentional_exceptions':['Open surfaces for hair, fabric, frozen residue and cutouts. Water, mist, rope and cloth are shaped or procedurally animated for the recorded camera angles.']}
def check(key,ok,data,level='FAIL'):
 row=dict(name=key,status='PASS' if ok else level,result=data);report['checks'].append(row)
 print('HXVERIFY',key,row['status'],str(data)[:166],flush=True)
def fmt(v):return [round(float(x),5) for x in v]
def save():
 flags=[row['status'] for row in report['checks']]
 report['overall_status']='FAIL' if 'FAIL' in flags else 'WARN' if 'WARN' in flags else 'PASS'
 out.with_suffix('.tmp').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
 out.with_suffix('.tmp').replace(out)
check('sequence',s.frame_start==1 and s.frame_end==4320 and s.render.fps==24 and s.render.fps_base==1 and s.render.resolution_x==3840 and s.render.resolution_y==2160,[s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,s.render.resolution_x,s.render.resolution_y])
check('shot boundaries',len(shots)==len(markers)==37 and all(m.frame==r['frame'] and r['shot'] in m.name and int(round(r['end']*24))+1==(markers[i+1].frame if i+1<len(shots) else 4321) for i,(m,r) in enumerate(zip(markers,shots))),[m.frame for m in markers])
check('distinct cameras',len({m.camera.name for m in markers})==37,len(D.cameras))
images=[i for i in D.images if i.source=='FILE']
unpacked=[i.name for i in images if not i.packed_file or i.packed_file.size<1]
check('packed images',not unpacked,dict(count=len(images),missing=unpacked,packed_bytes=sum(i.packed_file.size for i in images if i.packed_file)))
report['images']=[dict(name=i.name,bytes=i.packed_file.size if i.packed_file else 0,filename=pathlib.Path(i.filepath).name,colorspace=i.colorspace_settings.name) for i in images]
check('external dependencies',not D.libraries and not D.cache_files and not [o for o in D.objects if o.library],dict(libraries=[l.name for l in D.libraries],cache_files=[l.name for l in D.cache_files],external_paths=list(bpy.utils.blend_paths(absolute=False,packed=False,local=True))[:10]))
rigs=[o for o in D.objects if o.type=='ARMATURE']
check('five performers',len(rigs)==5 and all(len(o.pose.bones)>=50 and o.animation_data and o.animation_data.action for o in rigs),{o.name:len(o.pose.bones) for o in rigs})
report['stats']=dict(objects=len(D.objects),meshes=len(D.meshes),curves=len(D.curves),actions=len(D.actions),shape_keys=len(D.shape_keys),materials=len(D.materials),lights=len(D.lights),world=s.world.name,render=s.render.engine,samples=s.cycles.samples,threshold=round(s.cycles.adaptive_threshold,5),motion_blur=s.render.use_motion_blur,exposure=round(s.view_settings.exposure,4),view_transform=s.view_settings.view_transform,look=s.view_settings.look,unit=s.unit_settings.system,unit_scale=s.unit_settings.scale_length)
report['collections']={c.name:len(c.objects) for c in D.collections}
report['lights']=[dict(name=o.name,type=o.data.type,power_at_first_frame=round(o.data.energy,4),color_linear=fmt(o.data.color),parent=o.parent.name if o.parent else None) for o in D.objects if o.type=='LIGHT']
report['liquids']=[{key:o.get(key,None) for key in ('满杯帧','举饮帧','见底帧')} for o in D.objects if '满杯帧' in o.keys()]
check('three cups',len(report['liquids'])==3 and all(e['满杯帧']<e['举饮帧']<e['见底帧'] for e in report['liquids']),report['liquids'])
bad=[];invalid=[];keys=0;curves=0;alternate=[]
for ac in D.actions:
 for fc in [fc for l in ac.layers for strip in l.strips for bag in strip.channelbags for fc in bag.fcurves]:
  keys+=len(fc.keyframe_points);curves+=1
  if not fc.is_valid:invalid.append([ac.name,fc.data_path])
  q=np.empty(len(fc.keyframe_points)*2,np.float32)
  for prop in ('co','handle_left','handle_right'):
   fc.keyframe_points.foreach_get(prop,q)
   if not np.all(np.isfinite(q)):bad.append([ac.name,fc.data_path,prop])
for m in markers:
 cam=m.camera
 if cam.animation_data and cam.animation_data.action:
  modes={fc.data_path for fc in cam.animation_data.action.fcurves if fc.data_path.startswith('rotation_')}
  if len(modes)>1:alternate.append([cam.name,cam.rotation_mode,sorted(modes)])
check('animation curves',not bad and not invalid,dict(fcurves=curves,keyframes=keys,invalid=invalid[:20],nonfinite=bad[:20]))
check('camera rotation channels',not alternate,alternate,'WARN')
save()
broken=[];badmat=[];verts=edges=faces=0
for me in list(D.meshes):
 verts+=len(me.vertices);edges+=len(me.edges);faces+=len(me.polygons)
 if not len(me.vertices):continue
 v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v)
 if not np.isfinite(v).all():broken.append([me.name,'nonfinite'])
 if len(me.polygons) and me.materials:
  mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi)
  if mi.min()<0 or mi.max()>=len(me.materials):badmat.append(me.name)
 # Check a copy. Do not strip custom skin, rest position or geometry attributes.
 cp=me.copy()
 if cp.validate(verbose=False,clean_customdata=False):broken.append([me.name,'mesh.validate'])
 D.meshes.remove(cp)
check('mesh data',not broken,dict(unique_base_vertices=verts,unique_base_edges=edges,unique_base_faces=faces,changed_on_copy=broken))
check('material assignments',not badmat,badmat)
noimage=[m.name for m in D.materials if m.node_tree and any(n.type=='TEX_IMAGE' and not n.image for n in m.node_tree.nodes)]
check('image nodes',not noimage,noimage)
save()
# Sample each lens at both cuts and midpoint. Use the actual evaluated cameras.
target=[]
for r in shots:
 a=r['frame'];b=round(r['end']*24);target.extend([a,(a+b)//2,b])
target.extend([805,835,868,951,1456,1789,2152,2458,2693,2712,2811,2903,3119,3210,3667,3916,4135])
samples=[];errors=[];mismatch=set()
for f in sorted(set(target)):
 s.frame_set(f)
 active=max([m for m in markers if m.frame<=f],key=lambda m:m.frame).camera
 cm=active.matrix_world
 if s.camera!=active:errors.append((f,'marker',active.name,s.camera.name))
 if not np.isfinite(np.asarray(cm)).all() or active.data.lens<1 or active.data.dof.focus_distance<=0:errors.append((f,'camera'))
 for rig in rigs:
  if not np.isfinite(np.asarray(rig.matrix_world)).all() or any(not np.isfinite(np.asarray(b.matrix)).all() for b in rig.pose.bones):errors.append((f,rig.name))
 for o in D.objects:
  if o.type=='MESH' and o.hide_viewport!=o.hide_render:mismatch.add(o.name)
 samples.append(dict(frame=f,camera=active.name,xyz=fmt(cm.translation),forward=fmt(cm.to_quaternion()@Vector((0,0,-1))),lens=round(active.data.lens,3),focus=round(active.data.dof.focus_distance,3) if active.data.dof.use_dof else None))
 if len(samples)%24==0:print('SAMPLED',len(samples),flush=True)
report['camera_samples']=samples
check('camera cuts, focus and rig poses',not errors,dict(frame_count=len(samples),errors=errors[:32]))
report['visibility_difference']=sorted(mismatch)
def fcvis(o,which):
 ad=o.animation_data
 if not ad or not ad.action:return None
 return next((c for l in ad.action.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for c in bag.fcurves if c.data_path==which),None)
badvis=[];intervals={}
for o in D.objects:
 a=fcvis(o,'hide_render');b=fcvis(o,'hide_viewport')
 if not a:continue
 if o.name.startswith(('杯中酒','酒线 •','回缆 •','酒面','搓麻 • 绳套')):
  intervals[o.name]=[(int(p.co[0]),bool(p.co[1])) for p in a.keyframe_points]
  if not b or any(abs(a.evaluate(f)-b.evaluate(f))>.001 for f in range(1,4321)):badvis.append(o.name)
  if o.name.startswith(('杯中酒','酒线 •')):
   ix=int(next(c for c in o.name if c in '123'))-1
   f0,f1=((2695,2890,3105)[ix],report['liquids'][ix]['见底帧'])
   if any(a.evaluate(f)<.5 for f in [1,481,805,f0-1,f1,4320]):badvis.append(o.name+' visible outside interval')
   if a.evaluate(f0+5)>.5:badvis.append(o.name+' missing during pour')
check('prop visibility by action slot',not badvis and len(intervals)>=10,dict(errors=badvis,keys=intervals))
save()
print('PREFLIGHT',report['overall_status'],out.name,flush=True)
if report['overall_status']=='FAIL':raise SystemExit(1)
