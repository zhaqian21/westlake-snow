# SPDX-License-Identifier: GPL-3.0-or-later
"""Cycles frame ranges and checkpoints for Film.blend. Run inside Blender."""
import argparse,os,sys,time,bpy,struct,zlib,hashlib,json,shutil,math
from pathlib import Path
root=Path(__file__).resolve().parent
parse=argparse.ArgumentParser()
def arg(k,v,t=str):parse.add_argument('--'+k,default=v,type=t)
arg('staged',1,int);arg('priority','');arg('backend','OPTIX');arg('out','frames');arg('range','1:4320:1');arg('frames','');arg('samples',0,int);arg('width',0,int);arg('depth',0,int)
arg('preview',0,int);arg('lane',0,int);arg('lanes',1,int);arg('bounce',0,int);arg('blur',-1,int);arg('sub',-1,int);arg('name','hx');arg('threshold',0,float);arg('force',0,int)
args=parse.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
folder=(root/args.out).resolve();folder.mkdir(parents=True,exist_ok=True)
def frameset():
 if args.frames:return [int(x) for x in args.frames.split(',') if x]
 a,b,*c=[int(x) for x in args.range.split(':')]
 return list(range(a,b+1,c[0] if c else 1))
assert 1<=args.staged<=24 and 0<=args.lane<args.lanes<=24
ordered=frameset()
if args.staged>1:
 # Retain short contiguous acting tests and evenly spread early preview frames over the entire timeline.
 ordered=[f for i in range(args.staged) for f in ordered[i::args.staged]]
if args.priority:
 keys=[int(i) for i in args.priority.split(',') if i]
 allowed=set(ordered)
 ordered=list(dict.fromkeys([f for f in keys if f in allowed]+ordered))
frames=ordered[args.lane::args.lanes]
assert frames and min(frames)>0 and max(frames)<=4320
scenes={q.get('huxin_role','source'):q for q in bpy.data.scenes}
assert 'main' in scenes and 'opening' in scenes,'Open the unified Film.blend'
def camera_at(f):return scenes['opening' if f<=480 else 'main']
s=scenes['main']
report=folder/('take-%s-%d.jsonl'%(args.name,args.lane))
def log(**rec):
 rec.update(lane=args.lane,timestamp=time.time());txt=json.dumps(rec,ensure_ascii=False)
 with report.open('a',encoding='utf-8') as f:f.write(txt+'\n')
 print('HX',txt,flush=True)
backend=args.backend.upper()
if backend!='CPU':
 prefs=bpy.context.preferences.addons['cycles'].preferences;prefs.compute_device_type=backend;prefs.refresh_devices()
 for d in prefs.devices:d.use=(d.type==backend)
 devices=[d.name for d in prefs.devices if d.use];assert devices,'No active '+backend+' device, verify the driver and libnvoptix; CPU fallback disabled.'
else:devices=['CPU']
def prepare(s):
 s.cycles.device='GPU' if backend!='CPU' else 'CPU'
 s.render.engine='CYCLES';s.render.fps=24;s.render.resolution_percentage=100
 if args.width:s.render.resolution_x=args.width;s.render.resolution_y=round(args.width*9/16)
 W,H=s.render.resolution_x,s.render.resolution_y
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=24 if args.preview else 52
 if args.depth:s.render.image_settings.color_depth=str(args.depth)
 s.render.use_persistent_data=True;s.render.use_sequencer=False;s.render.use_border=False
 s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.use_animated_seed=False
 if args.samples:s.cycles.samples=args.samples;s.cycles.adaptive_min_samples=min(s.cycles.adaptive_min_samples,args.samples//2)
 if args.threshold:s.cycles.adaptive_threshold=args.threshold
 if args.blur>=0:s.render.use_motion_blur=bool(args.blur)
 if args.preview:
  s.render.use_simplify=True;s.render.simplify_subdivision_render=0;s.render.use_motion_blur=False
  s.cycles.max_bounces=2;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2;s.cycles.sample_clamp_indirect=2.2
  s.render.image_settings.color_depth='8'
 if args.bounce:s.cycles.max_bounces=args.bounce
 if args.sub>=0:s.render.use_simplify=True;s.render.simplify_subdivision_render=args.sub
 s.cycles.denoising_use_gpu=backend!='CPU';s.cycles.use_auto_tile=False
for q in [scenes['main'],scenes['opening']]:prepare(q)
W,H=s.render.resolution_x,s.render.resolution_y
depth=int(s.render.image_settings.color_depth)
def good(fn):
 try:
  with open(fn,'rb') as f:
   if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
   visited=set()
   while True:
    n,kind=struct.unpack('>I4s',f.read(8))
    if n>256*1024*1024:return False
    data=f.read(n);crc=struct.unpack('>I',f.read(4))[0]
    if zlib.crc32(kind+data)&0xffffffff!=crc:return False
    if kind==b'IHDR' and struct.unpack('>IIB',data[:9])!=(W,H,depth):return False
    visited.add(kind)
    if kind==b'IEND':return b'IDAT' in visited and not f.read(1)
 except (OSError,struct.error,ValueError):return False
file=bpy.data.filepath
sig=hashlib.sha256(Path(file).read_bytes()).hexdigest()
# Refuse mixing different image settings or a different Blender file in one directory.
conf=dict(source=Path(file).name,sha256=sig,version=bpy.app.version_string,preview=args.preview,size=os.path.getsize(file),samples=s.cycles.samples,width=W,height=H,depth=depth,threshold=round(s.cycles.adaptive_threshold,6),bounce=s.cycles.max_bounces,blur={k:scenes[k].render.use_motion_blur for k in ('main','opening')},sub=s.render.simplify_subdivision_render if s.render.use_simplify else None)
cfg=folder/(args.name+'.preset.json')
if cfg.exists():assert json.loads(cfg.read_text('utf-8'))==conf,'Output settings changed. Choose a fresh output folder.'
tmp=folder/('.settings-%s-%d'%(args.name,args.lane));tmp.write_text(json.dumps(conf,indent=2),'utf-8');os.replace(tmp,cfg)
log(event='start',version=bpy.app.version_string,backend=backend,devices=devices,preset=conf,planned=len(frames))
# A crash after renaming the PNG but before writing the journal must never make the frame unrepairable.
checked={}
for take in folder.glob('take-'+args.name+'-*.jsonl'):
 for line in take.read_text('utf-8').splitlines():
  try:record=json.loads(line)
  except ValueError:continue
  if record.get('event')!='frame':continue
  if record['timestamp']>=checked.get(record['frame'],{}).get('timestamp',0):checked[record['frame']]=record
start=time.monotonic();skipped=0
for index,f in enumerate(frames):
 path=folder/('%s_%04d.png'%(args.name,f))
 row=checked.get(f)
 if not args.force and row and path.is_file() and path.stat().st_size==row['size'] and good(path) and hashlib.sha256(path.read_bytes()).hexdigest()==row['sha']:
  skipped+=1;continue
 work=path.with_name('.part_%d_%04d_%s.png'%(args.lane,f,args.name))
 ts=time.monotonic();s=camera_at(f)
 if bpy.context.window.scene!=s:bpy.context.window.scene=s
 s.frame_set(f)
 # In background mode bind explicitly, even when jumping over camera markers.
 cue=max([m for m in s.timeline_markers if m.camera and m.frame<=f],key=lambda m:m.frame)
 s.camera=cue.camera
 s.render.filepath=str(work)
 result=bpy.ops.render.render(write_still=True,scene=s.name)
 if 'FINISHED' not in result or not good(work):raise RuntimeError('Invalid output at '+str(f))
 os.replace(work,path)
 log(event='frame',frame=f,shot=cue.name,scene=s.name,seconds=round(time.monotonic()-ts,4),size=path.stat().st_size,sha=hashlib.sha256(path.read_bytes()).hexdigest())
log(event='done',seconds=round(time.monotonic()-start,4),rendered=len(frames)-skipped,reused=skipped)

