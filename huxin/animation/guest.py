# SPDX-License-Identifier: GPL-3.0-or-later
"""Facial replacement performance for shot 16. Run in the main scene with Blender 4.5.6.
The eight original syllables were timed from a take recorded in conversational context.
Only the leading guest's lips, teeth, tongue and beard anchor are changed.
"""
import bpy,json,sys,hashlib,math
from pathlib import Path
D=bpy.data;s=bpy.context.scene
base=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tag=args[args.index('--voice')+1] if '--voice' in args else 'echo3'
root=base/('lines' if '--unit' in args else 'master')
orig=Path(D.filepath)
assert hashlib.sha256(orig.read_bytes()).hexdigest()=='501041f97046e6648de6cba83db4bda4f104c0d91b91738013b822d106d3bf85'
timing=json.loads((base/('voice/raw/'+tag+'.sync.json')).read_text('utf8'))['cues'][0]
labels='湖中焉得更有此人'
spoken=timing['chars']
assert ''.join(k['char'] for k in spoken).replace('德','得')==labels
# Small anticipatory motion before a vowel, continuous jaw transitions rather than an open-close pulse.
start=101.475 if tag=='echo3' else 101.28+.15
h=[.42,.46,.65,.49,.64,.52,.34,.51]
rounding=[.78,.62,.095,.035,.063,.63,.12,.19]
onsets=[v['a']-spoken[0]['a']+start for v in spoken]
ends=[v['b']-spoken[0]['a']+start for v in spoken]
def frame(t):return 1+round(t*24)
keys={1:(0.,0.),frame(start-.155):(0.,0.),frame(start-.075):(.14,.42)}
marks=[]
for n,(a,b) in enumerate(zip(onsets,ends)):
 f0=frame(a-.023)
 mid=frame(a+(b-a)*(.42 if n!=7 else .31))
 f_end=frame(b-.018)
 av=h[n-1] if n else .24
 r=rounding[n-1] if n else .54
 keys[f0]=(min(av,h[n])*(.55 if n not in (3,4,6,7) else .33),.33*r+.67*rounding[n])
 keys[mid]=(h[n],rounding[n])
 if n+1==len(onsets) or f_end+1<frame(onsets[n+1]-.023):
  keys[f_end]=(.11,.085)
 marks.append(dict(char=labels[n],onset=a,end=b,anticipate=f0,vowel=mid))
keys[frame(ends[-1]+.105)]=(0.,0.)
assert frame(ends[-1])<=2501 and frame(ends[-1]+.105)<=2520
def curves(data):
 ad=data.animation_data
 return [fc for layer in ad.action.layers for st in layer.strips for bag in st.channelbags if bag.slot_handle==ad.action_slot_handle for fc in bag.fcurves]
changed=[]
def setfc(obj,fc,kind,idx):
 old=list(fc.keyframe_points)
 assert len(old)==23
 zero=old[0].co.y
 if kind=='tongue':mul=[0,.002,-.0156][idx];col=0
 elif kind=='beard':mul=[0,.0071,-.0125][idx];col=0
 else:mul=1.;col=1 if kind=='round' else 0
 fc.keyframe_points.clear()
 for at,val in sorted(keys.items()):
  pt=fc.keyframe_points.insert(at,zero+mul*val[col],options={'FAST'})
  pt.interpolation='BEZIER';pt.handle_left_type='AUTO_CLAMPED';pt.handle_right_type='AUTO_CLAMPED'
 fc.update()
 changed.append(dict(obj=obj.name,path=fc.data_path,component=idx,points=len(fc.keyframe_points)))
for name,kind in [('口腔 • 舌.002','tongue'),('须根 • 颌.002','beard')]:
 ob=D.objects[name]
 for fc in curves(ob):
  if fc.data_path=='location':setfc(ob,fc,kind,fc.array_index)
for name in ['面部 • 客一 · 赭','齿.002']:
 ob=D.objects[name]
 for fc in curves(ob.data.shape_keys):
  for kind in ('open','round'):
   if fc.data_path=='key_blocks["'+kind+'"].value':setfc(ob,fc,kind,0)
assert len(changed)==9 and len(marks)==8
s.frame_set(2458);bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
qr=base/'test'/'response';qr.mkdir(exist_ok=True,parents=True)
out=root/('Huxin.blend' if '--unit' in args else 'Performance.blend')
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=True)
sha=hashlib.sha256(out.read_bytes()).hexdigest()
data=dict(source=orig.name,voice=tag,original_sentence=labels,changes=changed,keys=keys,marks=marks,source_range=[2401,2520],sha256=sha)
(root/'performance.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
print('PERFORMANCE',sha,marks,flush=True)
if '--check' in args:
 s.render.resolution_x=1024;s.render.resolution_y=576;s.render.resolution_percentage=100
 s.cycles.samples=5;s.cycles.adaptive_min_samples=3;s.cycles.max_bounces=2
 s.cycles.device='CPU';s.render.use_persistent_data=True
 s.render.image_settings.color_depth='8';s.render.image_settings.file_format='PNG'
 for f in [frame(start+.024),marks[2]['vowel'],marks[5]['vowel'],frame(ends[-1]+.44)]:
  s.frame_set(f);s.camera=next(m.camera for m in s.timeline_markers if m.frame==2419)
  s.render.filepath=str(qr/('mouth_%04d.png'%f))
  bpy.ops.render.render(write_still=True)

