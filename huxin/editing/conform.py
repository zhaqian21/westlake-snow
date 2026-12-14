# SPDX-License-Identifier: GPL-3.0-or-later
"""Conform five-second reels to the camera original and the two subtitled viewing copies.
Uses verified, contiguous 4:4:4 10-bit Cycles dailies. Encoding can run as the camera units report in.
Python 3.9+ with NumPy and FFmpeg 8, libx264, zimg, libass. No external services.
"""
import os,sys,json,hashlib,time,re,subprocess,shutil,wave,struct,statistics,traceback,argparse
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
os.chdir(root)
camera=root/'camera'
products=root/'deliverables';products.mkdir(exist_ok=True)
output=camera/'finish';output.mkdir(exist_ok=True)
stack=root/'production/completion';stack.mkdir(exist_ok=True)
sound=root/'master'
if not sound.is_dir():raise FileNotFoundError('Open the full studio workspace first. See README.md.')
default='501041f97046e6648de6cba83db4bda4f104c0d91b91738013b822d106d3bf85'
m1='1e186ea8b59a7eec03b5bcfa5abacad1a2adc936549bd3063f220934b18bd42d'
N=4320;chunk=120
cards=['M3','M3B','M3C','M3D']
variants=[(3840,14,'4K','5.1'),(1920,15,'1080p','4.1')]
options=['-color_range','tv','-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709']
expected=range(1,N+1,chunk)
def say(*a):print(time.strftime('%Y-%m-%d %H:%M:%S'),*a,flush=True)
def read(f):return json.loads(Path(f).read_text('utf-8-sig'))
def save(p,data):
 tmp=p.with_name('.'+p.name+'.pending')
 tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8');os.replace(tmp,p)
def digest(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  while z:=f.read(4194304):h.update(z)
 return h.hexdigest()
def media(p,count=False):
 cmd=['ffprobe','-hide_banner','-v','error','-threads','3']
 if count:cmd+=['-count_frames']
 cmd+=['-show_entries','stream=codec_type,codec_name,profile,width,height,nb_frames,nb_read_frames,duration,avg_frame_rate,r_frame_rate,pix_fmt,color_range,color_space,color_transfer,color_primaries,sample_rate,channels,start_time:format=duration,size:chapter=start_time,end_time:chapter_tags=title','-of','json',str(p)]
 return json.loads(subprocess.check_output(cmd))
def check(p,n,w=3840,master=False,audio=False,decode=True):
 props=media(p,decode)
 video=next(s for s in props['streams'] if s['codec_type']=='video')
 track=next((s for s in props['streams'] if s['codec_type']=='audio'),None)
 assert video['codec_name']=='h264' and int(video['nb_frames'])==n
 if decode:assert int(video['nb_read_frames'])==n
 assert video['width']==w and video['height']==w*9//16,(p,video)
 assert video['avg_frame_rate']=='24/1' and video['r_frame_rate']=='24/1'
 assert video['pix_fmt']==('yuv444p10le' if master else 'yuv420p')
 assert [video[k] for k in ('color_range','color_space','color_transfer','color_primaries')]==['tv','bt709','bt709','bt709'],(p,video)
 assert abs(float(video['duration'])-n/24)<.0002 and abs(float(video.get('start_time',0)))<.0001
 if audio:
  assert track and track['sample_rate']=='48000' and track['channels']==2 and track['codec_name']=='aac'
  assert abs(float(track['duration'])-n/24)<.024 and abs(float(track.get('start_time',0)))<.0001
 else:assert not track
 return props
def name(a):return 'reel_%04d_%04d'%(a,a+chunk-1)
def selection(a,workprint=False):
 if a<=480:
  if workprint:return [('M1',m1)]
  manifest=camera/'opener.json'
  if not manifest.is_file():return []
  o=read(manifest)
  return [(o['folder'],o['sha256'])]
 plan=camera/'allocation.json'
 if plan.is_file():
  for q in read(plan):
   if q['first']<=a<=q['last']:return [(q['folder'],q.get('sha256',default))]
 return [(x,default) for x in cards]
def source(a,workprint=False):
 for folder,sig in selection(a,workprint):
  meta=camera/folder/(name(a)+'.json')
  p=meta.with_suffix('.mp4')
  if not (p.exists() and meta.exists()):continue
  info=read(meta);conf=info['source']
  assert info['first']==a and info['last']==a+119 and info['clip']==p.name
  assert info['size']==p.stat().st_size and info['sha256']==digest(p),p
  assert conf['sha256']==sig and conf['version'].startswith('4.5.6') and conf['samples']==32 and conf['depth']==16
  assert conf['width']==3840 and conf['height']==2160 and conf['preview']==0
  assert conf['threshold']==.021 and conf['bounce']==5
  assert [r['frame'] for r in info['source_frames']]==list(range(a,a+120))
  assert all(re.fullmatch(r'[a-f0-9]{64}',r['sha']) and r['size']>=48_000_000 for r in info['source_frames'])
  assert len({r['sha'] for r in info['source_frames']})==120
  check(p,120,master=True,decode=False)
  return p,info
 return None
def sample(p,info):
 # A uniform proxy for adjacent-frame, exposure, and cut analysis. No proxy is used in the edit.
 dst=output/(info['name']+'-'+info['sha256'][:10]+'.npz')
 if dst.exists():return dst
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-filter_threads','2','-i',str(p),'-vf','scale=384:216:flags=area,format=gray','-an','-pix_fmt','gray','-f','rawvideo','-']
 gray=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(120,216,384)
 hashes=len({hashlib.sha256(z).digest() for z in gray})
 assert gray.max(axis=(1,2)).min()>10 and gray.std(axis=(1,2)).min()>.55,(p,gray.std(axis=(1,2)).min())
 part=dst.with_suffix('.partial.npz')
 np.savez(part,gray=gray,unique=hashes,sha=info['sha256'])
 os.replace(part,dst);return dst
def subsign():
 parts=[sound/'Huxin.ass']+sorted((sound/'fonts').glob('*.*'))
 return hashlib.sha256(''.join(digest(p) for p in parts).encode()).hexdigest()
subsha=subsign()
def encode(p,info,profile,threads=5):
 w,crf,tag,level=profile
 a=info['first'];at=(a-1)//24
 t=time.monotonic();dst=output/(info['name']+'-'+tag+'.mp4')
 tracker=dst.with_suffix('.json')
 key=[info['sha256'],subsha,tag,crf,'zimg-v2']
 if dst.is_file() and tracker.is_file():
  marker=read(tracker)
  if marker['key']==key and digest(dst)==marker['sha256']:return dst
 part=dst.with_name('.'+dst.stem+'.pending.mp4')
 # Set timestamps on the uncut timeline so fades, title and half-line pauses cross reel boundaries unchanged.
 filters=[]
 if w!=3840:filters+=['zscale=w=%d:h=%d:filter=spline36:matrixin=709:matrix=709:rangein=limited:range=limited'%(w,w*9//16),'format=yuv444p10le']
 filters+=['setpts=PTS+%d/TB'%at,'ass=filename=Huxin.ass:fontsdir=fonts','setpts=PTS-STARTPTS','zscale=filter=spline36:matrixin=709:matrix=709:rangein=limited:range=limited:dither=error_diffusion','format=yuv420p','setsar=1']
 cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','warning','-xerror','-y','-threads','3','-filter_threads','3','-i',str(p),'-vf',','.join(filters),'-map','0:v:0','-an','-fps_mode','passthrough','-c:v','libx264','-preset','slow','-crf',str(crf),'-threads',str(threads),'-profile:v','high','-level:v',level,'-pix_fmt','yuv420p','-x264-params','aq-mode=3:ref=4:keyint=120:min-keyint=12:rc-lookahead=32:force-cfr=1','-video_track_timescale','12288',*options,'-movflags','+faststart',str(part)]
 log=dst.with_suffix('.log')
 say('encode',tag,info['name'])
 with open(log,'w') as f:subprocess.run(cmd,cwd=sound,stderr=f,check=True)
 assert not any(s in log.read_text('utf8','ignore') for s in ('failed to find any fallback','Glyph 0x','[error]'))
 meta=check(part,120,w,decode=True)
 os.replace(part,dst)
 record=dict(key=key,seconds=round(time.monotonic()-t,2),sha256=digest(dst),source=p.relative_to(root).as_posix(),bytes=dst.stat().st_size,media=meta,filters=filters)
 save(tracker,record)
 say('verified',tag,info['name'],record['seconds'],'s')
 return dst
def one(a,workprint=False,threads=5):
 x=source(a,workprint)
 if not x:return None
 p,info=x
 proxy=sample(p,info)
 v=[encode(p,info,prof,threads) for prof in variants]
 return p,info,proxy,v
def scan(workprint=False):
 return [f for f in expected if any((camera/folder/(name(f)+'.mp4')).exists() for folder,_ in selection(f,workprint))]
def work(keep=False,workprint=False,threads=5):
 done={}
 while not (output/'pause').exists():
  active=scan(workprint)
  for a in active:
   if a in done or (output/'pause').exists():continue
   rec=one(a,workprint,threads)
   if rec:
    done[a]=rec
    say('ready',len(done),'of',len(expected),'clip',a)
  if len(done)==len(expected):return done
  if not keep:break
  time.sleep(12)
 return done

def chapterfile():
 path=output/'Huxin.ffmetadata'
 shots=read(sound/'shots.json')
 sections=[(1,'初更'),(4,'独往'),(10,'相逢'),(19,'三白'),(29,'回舟')]
 points=[shots[i-1]['frame']-1 for i,title in sections]+[N]
 lines=[';FFMETADATA1','title=湖心亭看雪','album=陶庵梦忆 · 卷三','comment=西湖 · 崇祯五年十二月']
 for j,(i,title) in enumerate(sections):
  lines+=['[CHAPTER]','TIMEBASE=1/24','START='+str(points[j]),'END='+str(points[j+1]),'title='+title]
 path.write_text('\n'.join(lines)+'\n','utf8')
 return path
def validate_time(video,n):
 # Validate each actual display timestamp in order. DTS can legitimately differ for B-frames.
 data=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts_time,dts_time,duration_time','-of','json',str(video)]))['packets']
 assert len(data)==n
 pts=sorted(float(z['pts_time']) for z in data)
 dt=np.diff([float(z['dts_time']) for z in data])
 assert np.all(dt>0) and np.max(dt)<.045,(dt.min(),dt.max())
 assert max(abs(q-j/24.) for j,q in enumerate(pts))<.00005
 assert all(abs(float(r['duration_time'])-1/24)<.00005 for r in data)
def conform(done,tag,idx=0,preview=False):
 ismaster=tag=='ImageMaster_444_10bit'
 slots=sorted(done)
 assert slots[0]==1 and slots==list(range(1,slots[-1]+1,120))
 n=len(slots)*120
 if not preview:assert n==N
 path=products/('Huxin_'+tag+'.mp4')
 candidate=path.with_name('.'+path.stem+'.joining.mp4')
 parts=output/(tag+'.ffconcat')
 # No intermediate re-encoding at the join.
 def line(f):return "file '"+os.path.relpath(f,output).replace('\\','/')+"'"
 list0=[(done[a][0] if ismaster else done[a][3][idx]) for a in slots]
 parts.write_text('ffconcat version 1.0\n'+'\n'.join(line(p) for p in list0)+'\n','utf8')
 if (not ismaster) and not preview:
  assert all(read(z.with_suffix('.json'))['key'][1]==subsha for z in list0)
 cmd=['ffmpeg','-hide_banner','-nostdin','-y','-v','warning','-xerror','-f','concat','-safe','0','-i',str(parts)]
 if ismaster:cmd+=['-map','0:v:0','-c:v','copy','-an','-metadata','title=湖心亭看雪 · 无字画面母版']
 else:
  cmd+=['-i',str(sound/'Huxin_Mix.wav')]
  if not preview:cmd+=['-f','ffmetadata','-i',str(chapterfile()),'-map_metadata','2','-map_chapters','2']
  cmd+=['-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-metadata:s:a:0','language=zho','-metadata:s:a:0','title=中文 · 立体声','-t','%.6f'%(n/24)]
 cmd+=['-movflags','+faststart','-video_track_timescale','12288',str(candidate)]
 log=output/(tag+'.join.log');say('conforming',tag,n)
 with log.open('w') as f:subprocess.run(cmd,stderr=f,check=True)
 assert not any(s in log.read_text('utf8','ignore').lower() for s in ('non-monoton','invalid','could not find','corrupt'))
 validate_time(candidate,n)
 w=3840 if ismaster else variants[idx][0]
 props=check(candidate,n,w,ismaster,not ismaster,True)
 if not ismaster and not preview:
  assert len(props.get('chapters',[]))==5 and abs(float(props['chapters'][-1]['end_time'])-180)<.001,props
 os.replace(candidate,path)
 manifest=dict(file=path.name,sha256=digest(path),size=path.stat().st_size,media=props,first=1,last=n,active_fps=24,video_only=ismaster,continuous_timestamps=True,segments=[dict(file=p.name,sha256=digest(p)) for p in list0])
 if not ismaster:manifest.update(audio_mix=digest(sound/'Huxin_Mix.wav'),subtitle=digest(sound/'Huxin.ass'),font_and_caption_key=subsha)
 save(path.with_suffix('.video.json'),manifest)
 say('verified movie',path.name,manifest['sha256'])
 return path
def finish(done):
 assert sorted(done)==list(expected)
 allrows=[item for a in expected for item in done[a][1]['source_frames']]
 assert [r['frame'] for r in allrows]==list(range(1,N+1))
 hashes={r['sha'] for r in allrows}
 assert len(hashes)==N,len(hashes)
 records=[dict(name=name(a),first=a,last=a+119,version=done[a][0].parent.name,sha256=done[a][1]['sha256'],source=done[a][1]['source']['sha256'],size=done[a][0].stat().st_size) for a in expected]
 shots=read(sound/'shots.json')
 for seg in shots:
  for row in allrows[seg['frame']-1:round(seg['end']*24)]:
   assert int(row['shot'].split()[0])==seg['id'],(seg['id'],row)
 save(stack/'camera.json',dict(originals=records,source_frames=allrows,individual_hashes=len(hashes),all_shots=len(shots)))
 conform(done,'1080p',1)
 conform(done,'4K',0)
 conform(done,'ImageMaster_444_10bit')
 say('Finished',len(done))
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--watch',action='store_true')
 p.add_argument('--workprint',action='store_true')
 p.add_argument('--threads',type=int,default=7)
 p.add_argument('--first',type=int,default=0)
 p.add_argument('--short',type=int,default=0)
 p.add_argument('--finish',action='store_true')
 a=p.parse_args()
 if a.first:
  assert one(a.first,a.workprint,a.threads);return
 if a.short:
  cuts={i:one(i,a.workprint,a.threads) for i in range(1,a.short+1,120)}
  conform(cuts,'First_%ds'%(a.short/24),1,True);return
 data=work(a.watch,a.workprint,a.threads)
 if len(data)==36 and a.finish and not a.workprint:finish(data)
if __name__=='__main__':main()

