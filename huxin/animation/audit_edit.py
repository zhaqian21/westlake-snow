# SPDX-License-Identifier: GPL-3.0-or-later
"""Reopen the packed file. Inspect all camera boundaries, three scenes and packed media.
A direct/sequence render pair is optional. The default path never changes the saved file."""
from pathlib import Path
import os,bpy,hashlib,json,sys,math,time
D=bpy.data
scene=bpy.context.scene
where=Path(D.filepath);root=where.parent.parent
qc=root/'proof'/'native'
qc.mkdir(exist_ok=True,parents=True)
read=lambda n:json.loads((root/'master'/n).read_text('utf-8-sig'))
def echo(*a):print('CHECK',*a,flush=True)
scenes={s['huxin_role']:s for s in D.scenes}
assert set(scenes)=={'sequence','opening','main'}
op,sc,edit=map(scenes.get,['opening','main','sequence'])
assert len(D.sounds)==1 and not D.libraries
bpy.ops.file.report_missing_files()
sound=D.sounds[0]
echo(sound.name,sound.filepath,sound.packed_file.size,'external',list(bpy.utils.blend_paths(absolute=False,packed=False,local=True))[:8])
assert sound.packed_file.size==34560044
mix=hashlib.sha256(sound.packed_file.data).hexdigest()
assert mix==read('voice_edit.json')['sha256']
for img in D.images:
 if img.source=='FILE' and img.users and img.type!='RENDER_RESULT':assert img.packed_file,img.name
echo('PACKED',len(D.images),'images',len(D.objects),'objects')
assert len(edit.timeline_markers)==37
assert len(edit.sequence_editor.strips)==3
for s in [op,sc,edit]:
 assert s.render.fps==24 and s.render.resolution_x==3840 and s.render.resolution_y==2160
 echo(s.name,[(p.name,p.type,p.frame_final_start,p.frame_final_end)for p in s.sequence_editor.strips])
 assert sum(p.type=='SOUND' and p.sound==sound for p in s.sequence_editor.strips)==1
report=[]
for n in read('shots.json'):
 f=n['frame'];s=op if f<481 else sc
 m=next(i for i in s.timeline_markers if i.frame==f)
 assert m.camera and n['shot'] in m.name,(n['shot'],m.name)
 report.append(dict(name=m.name,frame=f,lens=round(m.camera.data.lens,4),aperture=round(m.camera.data.dof.aperture_fstop,4) if m.camera.data.dof.use_dof else 0))
assert len(report)==37
echo('CAMERAS',len(report),report[:2])
if where.name=='Film.blend':
 assert sc['huxin_source']==read('portrait.json')['sha256']
 assert op['huxin_source']=='11a9ede5ffd2a51b102288ccaca299505bc52b615b16bb3852e8b6b8ba01acae'
 rows=read('portrait.json')['strands']
 actor=D.objects['面部 • 客一 · 赭'].data.shape_keys.key_blocks
 for f in range(2418,2502):
  sc.frame_set(f)
  for r in rows:
   detail=D.objects[r['object']];old=D.objects[r['original']]
   assert detail.hide_render!=(2419<=f<=2500) and detail.hide_render!=old.hide_render
   for k in ('open','round','smile'):
    assert abs(detail.data.shape_keys.key_blocks[k].value-actor[k].value)<.0001,(f,k)
 echo('GROOM checked 82 portrait frames plus cuts')
if '--sound' in sys.argv:
 bpy.context.window.scene=edit
 edit.frame_set(1)
 path=qc/'mixdown.wav'
 bpy.ops.sound.mixdown(filepath=str(path),container='WAV',codec='PCM',format='S16',split_channels=False)
 echo('MIX',path.stat().st_size)
if '--render' in sys.argv:
 for q in (op,sc,edit):
  q.render.resolution_x=384;q.render.resolution_y=216
  q.cycles.samples=2;q.cycles.adaptive_min_samples=1;q.cycles.max_bounces=2;q.cycles.device='CPU'
  q.render.image_settings.color_depth='8';q.render.use_simplify=True;q.render.simplify_subdivision_render=0
  q.render.use_motion_blur=False;q.render.use_persistent_data=False
 for f in [209,481,2439]:
  orig=op if f<481 else sc
  for q,mark in [(orig,'direct'),(edit,'vse')]:
   bpy.context.window.scene=q;q.frame_set(f)
   path=qc/('%04d-%s.png'%(f,mark));q.render.filepath=str(path)
   bpy.ops.render.render(write_still=True,scene=q.name)
   echo(path.name,path.stat().st_size)
save=dict(file=where.name,sha256=hashlib.sha256(where.read_bytes()).hexdigest(),sound=mix,images=sum(1 for img in D.images if img.packed_file),links=len(D.libraries),objects=len(D.objects),shots=report,fps=24,seconds=180)
(qc/(where.stem+'.json')).write_text(json.dumps(save,ensure_ascii=False,indent=2),'utf8')
echo('OK',save['sha256'])
