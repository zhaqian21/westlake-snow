# SPDX-License-Identifier: GPL-3.0-or-later
"""Replace the stereo mix without recompressing video, and verify every video packet."""
from pathlib import Path
import subprocess,hashlib,json,wave,tempfile,argparse,os
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams','-show_chapters',str(p)]))
def stream(q,kind):return next(k for k in q['streams']if k['codec_type']==kind)
def digest(p):
 return subprocess.check_output(['ffmpeg','-v','error','-nostdin','-xerror','-i',str(p),'-map','0:v:0','-c:v','copy','-f','hash','-hash','sha256','-']).decode().strip()
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('video',type=Path);ap.add_argument('mix',type=Path);ap.add_argument('output',type=Path)
 ap.add_argument('--offset',type=float,default=0,help='Seconds into the uncut 48 kHz stereo mix.')
 a=ap.parse_args()
 src=a.video.resolve();out=a.output.resolve()
 if out.exists() or out.suffix.lower()!='.mp4':raise ValueError('Choose a new MP4 output path.')
 info=probe(src);v=stream(info,'video');n=int(v['nb_frames'])
 assert v['avg_frame_rate']=='24/1'
 with wave.open(str(a.mix),'rb') as w:
  assert w.getframerate()==48000 and w.getnchannels()==2 and w.getsampwidth() in (2,3,4)
  assert 0<=a.offset and w.getnframes()>=round(a.offset*48000)+n*2000
 out.parent.mkdir(exist_ok=True,parents=True)
 with tempfile.TemporaryDirectory(dir=out.parent) as work:
  dst=Path(work)/'mix.mp4'
  subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-i',str(src),'-ss',str(a.offset),'-t',str(n/24),'-i',str(a.mix),'-map','0:v:0','-map','1:a:0','-map_metadata','0','-map_chapters','0','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-metadata:s:a:0','language=zho','-movflags','+faststart',str(dst)],check=True)
  after=probe(dst);x=stream(after,'video');sound=stream(after,'audio')
  assert int(x['nb_frames'])==n and x['avg_frame_rate']==v['avg_frame_rate'] and abs(float(sound['duration'])-n/24)<.025
  assert [i['tags']['title'] for i in info['chapters']]==[i['tags']['title'] for i in after['chapters']]
  d=digest(src)
  assert digest(dst)==d
  os.replace(dst,out)
  print(out.name,n,'unchanged video frames',d)
if __name__=='__main__':main()

