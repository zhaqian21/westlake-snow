# SPDX-License-Identifier: GPL-3.0-or-later
"""Render the West Lake camera in independent lanes, with atomic frame commits."""
import argparse, bpy, os, time, sys, struct
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--device',default='OPTIX',choices=['OPTIX','HIP','CUDA','CPU'])
p.add_argument('--index',type=int,default=0)
p.add_argument('--lanes',type=int,default=1)
p.add_argument('--start',type=int,default=1)
p.add_argument('--end',type=int,default=720)
p.add_argument('--out',default='frames')
p.add_argument('--test',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
assert 0<=args.index<args.lanes and 1<=args.start<=args.end<=720
s=bpy.context.scene
for im in bpy.data.images:
 if im.source=='FILE' and (not im.packed_files or im.size[0]==0):raise RuntimeError('Missing packed '+im.name)
s.render.engine='CYCLES'
if args.device!='CPU':
 pref=bpy.context.preferences.addons['cycles'].preferences
 pref.compute_device_type=args.device
 pref.refresh_devices()
 for d in pref.devices:
  d.use=(d.type==args.device)
  if d.use:print('DEVICE',d.type,d.name,flush=True)
 if not any(d.use for d in pref.devices):raise RuntimeError('No '+args.device+' device')
 s.cycles.device='GPU'
else:s.cycles.device='CPU'
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu=args.device in ('OPTIX','CUDA')
s.render.use_persistent_data=True
out=Path(bpy.data.filepath).parent/('test' if args.test else args.out)
out.mkdir(exist_ok=True,parents=True)
frames=list(range(args.start+args.index,args.end+1,args.lanes)) if not args.test else [1,2,395,700][args.index::args.lanes]
def valid(path):
 if not path.exists() or path.stat().st_size<128000:return False
 with path.open('rb') as f:
  header=f.read(24)
  f.seek(-12,2);tail=f.read()
  return header[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>2I',header[16:24])==(3840,2160) and tail[4:8]==b'IEND'
print('PLAN',args.index,len(frames),s.render.resolution_x,s.render.resolution_y,s.cycles.samples,flush=True)
for frame in frames:
 t=time.monotonic()
 target=out/f'{frame:04}.png'
 if valid(target):continue
 tmp=out/f'.{frame:04}.pending.png'
 s.frame_set(frame)
 s.render.filepath=str(tmp)
 bpy.ops.render.render(write_still=True)
 if not valid(tmp):raise RuntimeError('Incomplete output '+str(tmp))
 os.replace(tmp,target)
 print('DONE',frame,round(time.monotonic()-t,3),time.time(),flush=True)
print('COMPLETE',args.index,flush=True)
