# SPDX-License-Identifier: GPL-3.0-or-later
"""Verified Cycles frames to a subtitled film. Python 3.9+ and ffmpeg with libass."""
from pathlib import Path
import argparse,os,hashlib,sys,json,subprocess,time,shutil,struct,tempfile
root=Path(__file__).resolve().parent
os.chdir(root)
arg=argparse.ArgumentParser()
arg.add_argument('--input',default='frames')
arg.add_argument('--name',default='hx')
arg.add_argument('--video',default='Huxin_4K.mp4')
arg.add_argument('--start',type=int,default=1)
arg.add_argument('--end',type=int,default=4320)
arg.add_argument('--width',type=int,default=0)
arg.add_argument('--crf',type=int,default=16)
arg.add_argument('--preset',default='medium')
arg.add_argument('--titles',choices=['main','none','clean'],default='main')
arg.add_argument('--check',action='store_true')
arg.add_argument('--cadence',type=int,choices=[1,2,3,4,6,8,12,24],default=1,help='Storyboard only. Hold every n-th source frame for n ticks at 24 fps.')
arg.add_argument('--overwrite',action='store_true')
arg.add_argument('--ffmpeg',default=os.environ.get('FFMPEG','ffmpeg'))
arg.add_argument('--ffprobe',default=os.environ.get('FFPROBE','ffprobe'))
arg.add_argument('--light',action='store_true',help='Trust frame SHA relative to the verified render log and inspect file size and header only.')
args=arg.parse_args()
folder=Path(args.input).resolve();video=Path(args.video).resolve()
assert 1<=args.start<=args.end<=4320
N=args.end-args.start+1
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for block in iter(lambda:f.read(2**20),b''):h.update(block)
 return h.hexdigest()
def verify():
 config=json.loads((folder/(args.name+'.preset.json')).read_text('utf8'))
 if (root/'Film.blend').is_file():
  assert config['sha256']==sha(root/'Film.blend'),'Different source project.'
 journal={}
 for log in folder.glob('take-'+args.name+'-*.jsonl'):
  for line in log.read_text('utf8').splitlines():
   if not line.strip():continue
   try:rec=json.loads(line)
   except json.JSONDecodeError:continue
   if rec.get('event')=='frame':
    old=journal.get(rec['frame'])
    if not old or rec['timestamp']>old['timestamp']:journal[rec['frame']]=rec
 bad=[];size=0
 for k in range(args.start,args.end+1,args.cadence):
  fn=folder/('%s_%04d.png'%(args.name,k));row=journal.get(k)
  if not fn.exists() or not row or fn.stat().st_size!=row['size']:bad.append(k);continue
  with open(fn,'rb') as f:buf=f.read(29)
  if buf[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>IIB',buf[16:25])!=(config['width'],config['height'],config['depth']):bad.append(k);continue
  if not args.light and sha(fn)!=row['sha']:bad.append(k);continue
  size+=fn.stat().st_size
  if k%300==0:print('Verified %d / %d'%(k,args.end),flush=True)
 if bad:
  (folder/'repair.txt').write_text(','.join(map(str,bad)))
  sys.exit('Missing or inconsistent frames: %d (see %s)'%(len(bad),folder/'repair.txt'))
 print('Verified',len(range(args.start,args.end+1,args.cadence)),'images',size,'bytes',flush=True)
 return config
def make():
 conf=verify()
 if args.check:return
 assert not video.exists() or args.overwrite,'File exists. Use a new filename or --overwrite.'
 assert (root/'Huxin_Mix.wav').is_file()
 w=args.width or conf['width'];h=round(w*9/16)
 assert w%2==h%2==0
 video.parent.mkdir(exist_ok=True,parents=True)
 t=(args.start-1)/24
 tmp=video.with_name('.'+video.stem+'-encoding.mp4')
 cmd=[args.ffmpeg,'-y','-hide_banner','-loglevel','warning','-stats','-framerate','24','-start_number',str(args.start),'-i',str(folder/(args.name+'_%04d.png')),'-ss','%.8f'%t,'-t','%.8f'%(N/24),'-i','Huxin_Mix.wav','-map','0:v:0','-map','1:a:0']
 stage=None
 if args.cadence!=1:
  assert N%args.cadence==0
  # Link verified in-between images in a private sequence. FFmpeg repeats frames before burning captions.
  stage=tempfile.TemporaryDirectory(prefix='.cadence-',dir=folder)
  stage_dir=Path(stage.name)
  for j,k in enumerate(range(args.start,args.end+1,args.cadence)):
   src=folder/('%s_%04d.png'%(args.name,k))
   link=stage_dir/('%04d.png'%j)
   try:os.link(src,link)
   except OSError:shutil.copy2(src,link)
  cmd[cmd.index('-framerate')+1]='24/'+str(args.cadence)
  cmd[cmd.index('-start_number')+1]='0'
  cmd[cmd.index('-i')+1]=str(stage_dir/'%04d.png')
 fx=['scale=%d:%d:flags=lanczos+accurate_rnd+full_chroma_int:out_color_matrix=bt709:out_range=tv'%(w,h),'format=yuv444p','setsar=1']
 if stage:fx.insert(0,'fps=fps=24:round=near')
 if args.titles!='none':
  subs='Huxin.ass'
  if args.titles=='clean':
   subs='film-title.ass'
   (root/subs).write_text('\n'.join(x for x in (root/'Huxin.ass').read_text('utf-8-sig').splitlines() if not x.startswith('Dialogue: 1'))+'\n','utf-8-sig')
  fx.extend(['setpts=PTS+%.8f/TB'%t,'ass=filename='+subs+':fontsdir=fonts','setpts=PTS-STARTPTS'])
 fx+=['format=yuv420p']
 cmd+=['-vf',','.join(fx),'-fps_mode','cfr','-r','24','-c:v','libx264','-preset',args.preset,'-crf',str(args.crf),'-profile:v','high','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-t','%.8f'%(N/24),'-metadata','title=湖心亭看雪','-metadata','comment=晚明雪夜 · 初更  |  Blender Cycles','-metadata:s:a:0','language=zho','-movflags','+faststart',str(tmp)]
 try:subprocess.run(cmd,check=True)
 finally:
  if stage:stage.cleanup()
 meta=json.loads(subprocess.check_output([args.ffprobe,'-v','error','-show_entries','stream=codec_type,codec_name,nb_frames,width,height,duration,avg_frame_rate,sample_rate,channels','-print_format','json',str(tmp)]))
 picture=next(s for s in meta['streams'] if s['codec_type']=='video')
 sound=next(s for s in meta['streams'] if s['codec_type']=='audio')
 assert picture['width']==w and picture['height']==h and picture['avg_frame_rate']=='24/1'
 assert int(picture['nb_frames'])==N and abs(float(sound['duration'])-N/24)<.047,(N,meta)
 assert int(sound['sample_rate'])==48000 and sound['channels']==2
 os.replace(tmp,video)
 meta.update(file=video.name,sha256=sha(video),source=conf,first=args.start,last=args.end,title=args.titles,source_fps=24/args.cadence)
 video.with_suffix('.video.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
 print('DONE',video,video.stat().st_size,meta['sha256'],flush=True)
if __name__=='__main__':make()
