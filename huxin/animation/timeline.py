# SPDX-License-Identifier: GPL-3.0-or-later
"""Pack the two Blender sets and a 48 kHz mix into a single artist file.
Renderers may directly access either scene without passing through the sequencer."""
import bpy,os,sys,hashlib,json
from pathlib import Path
D=bpy.data
fp=Path(D.filepath);r=fp.parent;z=r.parent
trial='--trial' in sys.argv
def echo(*a):print('FILM',*a,flush=True)
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
def data(name):return json.loads((r/name).read_text('utf8'))
source=data('portrait.json');vo=data('voice_edit.json')
assert trial or sha(fp)==source['sha256']
assert sha(r/'Opening.blend')=='11a9ede5ffd2a51b102288ccaca299505bc52b615b16bb3852e8b6b8ba01acae'
assert sha(r/'Huxin_Mix.wav')==vo['sha256']
sc=bpy.context.scene
sc.name='02  湖上与亭中'
with D.libraries.load(str(r/'Opening.blend'),link=False) as (a,b):
 b.scenes=a.scenes[:]
assert len(b.scenes)==1
op=b.scenes[0];op.name='01  水埠初更'
edit=D.scenes.new('00  全片剪辑')
edit.render.engine='CYCLES'
edit.view_settings.view_transform=sc.view_settings.view_transform
edit.view_settings.look=sc.view_settings.look
edit.view_settings.exposure=sc.view_settings.exposure
edit.view_settings.gamma=sc.view_settings.gamma
edit.sequencer_colorspace_settings.name='Linear Rec.709'
# Use the original time base so that a focus pull, contact event, or shape key can be edited by frame number.
for s,start,end,role in [(sc,481,4320,'main'),(op,1,480,'opening'),(edit,1,4320,'sequence')]:
 s.frame_start=start;s.frame_end=end;s.frame_step=1;s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
 s['huxin_role']=role;s['huxin_source']=sha(fp if role=='main' else r/'Opening.blend') if role!='sequence' else vo['sha256']
 s.render.fps=24;s.render.fps_base=1;s.cycles.samples=32;s.cycles.use_adaptive_sampling=True
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_depth='16';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=15
 s.render.use_sequencer=s==edit
 s.render.filepath='//frames/'+role+'/hx_'
 s.render.ffmpeg.audio_mixrate=48000
 if s!=edit:
  s.cycles.use_animated_seed=False
  s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_denoising=True
  for m in list(s.timeline_markers):
   if m.frame<start or m.frame>end:s.timeline_markers.remove(m)
  for m in sorted(s.timeline_markers,key=lambda x:x.frame):edit.timeline_markers.new(name=m.name[:24],frame=m.frame)
  assert len(s.timeline_markers)==(2 if s==op else 35)
def cue(s,n):
 s.frame_set(n)
 s.camera=max((m for m in s.timeline_markers if m.camera and m.frame<=n),key=lambda m:m.frame).camera
cue(op,209);cue(sc,2458)
seq=edit.sequence_editor_create()
for s,desc in [(op,'水埠  ·  大雪三日'),(sc,'湖上  ·  独往、相逢、回舟')]:
 st=seq.strips.new_scene(desc,s,1,s.frame_start);st.scene_input='CAMERA';st.scene_camera=None
 assert st.frame_final_start==s.frame_start and st.frame_final_end==s.frame_end+1,(st.frame_final_start,st.frame_final_end)
 st.color_tag='COLOR_05' if s==op else 'COLOR_03'
 st.select=False
snd=seq.strips.new_sound('全片混音  ·  48 kHz',str(r/'Huxin_Mix.wav'),2,1)
snd.color_tag='COLOR_04';snd.show_waveform=True;snd.select=False
assert snd.frame_final_duration==4320,snd.frame_final_duration
# Camera scenes can play the exact same clip for body animation. Camera-input strips use no sound.
for s in (op,sc):
 se=s.sequence_editor_create()
 ax=se.strips.new_sound('排练  ·  同步混音',str(r/'Huxin_Mix.wav'),2,1)
 ax.show_waveform=True;ax.select=False
 if s==sc:ax.frame_offset_start=480
 if s==op:ax.frame_offset_end=3840
 ax.sound=snd.sound
 s.render.use_sequencer=False
 assert ax.frame_final_start==s.frame_start and ax.frame_final_end==s.frame_end+1
for so in list(D.sounds):
 if so.users==0:D.sounds.remove(so)
edit.frame_set(2458)
bpy.ops.file.pack_all()
assert len(D.sounds)==1 and snd.sound.packed_file
snd.sound.filepath='//Huxin_Mix.wav'
bpy.ops.file.make_paths_relative()
# Both modifiers evaluate waves procedurally. Keep optional bake targets local and separate.
for area in (op,sc):
 for obj in area.objects:
  for mod in obj.modifiers:
   if mod.type!='OCEAN':continue
   assert not mod.is_cached
   target='geography/waves/'+area['huxin_role']+'/'
   (r/target).mkdir(exist_ok=True,parents=True)
   (r/target/'README.txt').write_text('Optional Ocean modifier bake directory. The current film evaluates the spectrum directly.\n','utf8')
   mod.filepath='//'+target
assert not any(i.library for i in D.objects) and not any(i.library for i in D.scenes)
for lib in list(D.libraries):
 echo('library check',lib.name,lib.users,len(lib.users_id))
 if not lib.users_id:D.libraries.remove(lib)
assert not D.libraries
for i in D.images:
 if i.source=='FILE' and i.users and i.type!='RENDER_RESULT':
  assert i.packed_file and i.packed_file.size,i.name
# Preserve each camera's geometry, shader, packed textures and original names.
for p in bpy.context.preferences.filepaths,:
 p.save_version=0
bpy.context.window.scene=sc
cue(sc,2458)
for screen in D.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active
   sp.region_3d.view_perspective='CAMERA'
   sp.region_3d.view_camera_zoom=11.0
   sp.clip_start=.025;sp.clip_end=20000
   sp.overlay.show_overlays=False;sp.show_gizmo=False
   sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
   sp.shading.show_cavity=False
  if screen==bpy.context.window.screen and area.type=='DOPESHEET_EDITOR':
   area.spaces.active.show_region_channels=False
guide=D.texts.new('00  阅读我.txt')
guide.write("""湖心亭看雪    张岱《陶庵梦忆》卷三
3840 × 2160     24 帧／秒     180 秒     37 镜

从当前的亭中近景开始修改。用场景选择器切换。
01  水埠初更       第 1 至 480 帧
02  湖上与亭中     第 481 至 4320 帧
00  全片剪辑       把编辑器切换为「视频序列编辑器」，查看两个场景的拼接与混音。
每个三维场景保留相机标记与同步声。相机灰模只供排练，按 F12 可看材质灯光。
成片使用另附的 ASS 字幕，干净画面和合成音轨可独立编辑。

第 16 镜「湖中焉得」使用温和版。嘴形、牙齿、舌和须根按选定声音调整。
更换台词时，同步核对 voice_edit.json 中的起止时刻与各字时间。
""")
stamps=D.texts.new('01  分镜与对白.txt')
for q in data('shots.json'):
 stamps.write('%04d   %s\n%s\n\n'%(q['frame'],q['shot'],q['action']))
for q in vo['cues']:
 stamps.write('%07.3f   %s   %s\n'%(q['spoken_start'],q['actor'],q['text']))
echo('packed',[(i.name,len(i.objects),len(i.timeline_markers)) for i in D.scenes],len(D.images),snd.sound.packed_file.size)
echo('external',list(bpy.utils.blend_paths(absolute=False,packed=False,local=True))[:4])
if trial:dest=z/'test/FilmTrial.blend'
else:dest=r/'Film.blend'
temp=dest.with_name('hx-'+dest.name)
bpy.ops.wm.save_as_mainfile(filepath=str(temp),compress=True,relative_remap=False)
os.replace(temp,dest)
echo('saved',dest,sha(dest))

