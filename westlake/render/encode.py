# SPDX-License-Identifier: GPL-3.0-or-later
"""Encode Blender's native PNG frames as BT.709 with subtle optical diffusion."""
from pathlib import Path
import argparse, subprocess, time, os, shutil
ROOT=Path(__file__).resolve().parent
# Gentle split tone and broad bloom above diffuse white. Process before 4:2:0 subsampling.
def graph(w,style='jade'):
 h=w*9//16
 toe="curves=r='0/0.012 0.18/0.154 0.42/0.402 0.67/0.694 0.85/0.905 1/1':g='0/0.023 0.18/0.175 0.42/0.425 0.67/0.703 0.85/0.891 1/0.994':b='0/0.041 0.18/0.207 0.42/0.457 0.67/0.707 0.85/0.866 1/0.979'"
 if style=='pearl':
  toe="curves=r='0/0.022 0.16/0.133 0.42/0.37 0.62/0.622 0.8/0.859 0.94/0.984 1/1':g='0/0.031 0.16/0.151 0.42/0.424 0.62/0.65 0.8/0.855 0.94/0.956 1/0.993':b='0/0.053 0.16/0.175 0.42/0.46 0.62/0.664 0.8/0.823 0.94/0.914 1/0.973'"
 if style=='neutral':
  return f'[0:v]scale={w}:{h}:flags=lanczos+accurate_rnd:out_color_matrix=bt709:out_range=tv,format=yuv420p[film]'
 conv=f'scale={w}:{h}:flags=lanczos+accurate_rnd:out_color_matrix=bt709:out_range=tv,format=yuv420p'
 return (f"[0:v]format=gbrp12le,{toe},split=2[pic][s];"
   "[s]scale=480:270:flags=area,curves=all='0/0 0.48/0 0.7/0.044 0.84/0.40 1/1',"
   "gblur=sigma=6.8:steps=3,scale=3840:2160:flags=bicubic,format=gbrp12le[light];"
   f"[pic][light]blend=all_mode=screen:all_opacity=0.127,{conv},"
   "unsharp=5:5:0.17:5:5:0.0,vignette=angle=PI/14:dither=0,setsar=1[film]")
def check_frame(path):
 if not path.is_file():return False
 with open(path,'rb') as f:
  if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
  f.seek(16);dim=f.read(8);f.seek(-8,2)
  return dim==bytes.fromhex('00000f0000000870') and f.read(4)==b'IEND'
def process(out,width,style,count,start,threads,follow=False):
 duration=count/24
 wav=ROOT/'Morning.wav'
 frames=ROOT/'frames'
 if not follow:
  for i in range(start,start+count):
   if not check_frame(frames/f'{i:04}.png'):raise RuntimeError(f'Missing or partial input frame {i}')
  src=['-start_number',str(start),'-i',str(frames/'%04d.png')]
 else:src=['-f','image2pipe','-vcodec','png','-i','pipe:0']
 out.parent.mkdir(exist_ok=True,parents=True)
 part=out.with_suffix('.pending.mp4')
 args=['ffmpeg','-nostdin','-hide_banner','-loglevel','warning','-stats_period','8','-stats','-y','-xerror','-threads','5','-thread_queue_size','24','-framerate','24',*src,'-ss',str((start-1)/24),'-i',str(wav),'-filter_complex_threads',str(max(2,threads//2)),'-filter_complex',graph(width,style),'-map','[film]','-map','1:a:0','-t',str(duration),'-c:v','libx264','-preset','slow' if width==3840 else 'medium','-threads',str(threads),'-crf','15.5' if width==3840 else '17','-pix_fmt','yuv420p','-profile:v','high','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-x264-params','aq-mode=3:aq-strength=0.86:deblock=-1,-1:keyint=96:min-keyint=24','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart+use_metadata_tags','-metadata','title=湖山霁雪 | West Lake After Snow','-metadata','comment=Blender Cycles. © OpenStreetMap contributors (ODbL). Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.',str(part)]
 if follow:
  with subprocess.Popen(args,stdin=subprocess.PIPE) as enc:
   try:
    for i in range(start,start+count):
     f=frames/f'{i:04}.png'
     # The Blender workers atomically publish complete frames. Never feed a temporary file.
     stop=time.monotonic()+900
     while not check_frame(f):
      if enc.poll()!=None:raise RuntimeError(f'FFmpeg stopped before frame {i}')
      if time.monotonic()>stop:raise TimeoutError('Waiting for '+f.name)
      time.sleep(.4)
     with f.open('rb') as stream:shutil.copyfileobj(stream,enc.stdin,1024*1024)
     if i%48==0:print('Input',i,flush=True)
   finally:enc.stdin.close()
   if enc.wait():raise RuntimeError('Encoding failed')
 else:subprocess.run(args,check=True)
 os.replace(part,out)
 print('Finished',out,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--width',choices=[1920,3840],type=int,default=3840)
 p.add_argument('--style',choices=['jade','neutral','pearl'],default='jade')
 p.add_argument('--count',type=int,default=720)
 p.add_argument('--start',type=int,default=1)
 p.add_argument('--out')
 p.add_argument('--threads',type=int,default=min(24,os.cpu_count() or 8))
 p.add_argument('--follow',action='store_true',help='Wait for new frames while Blender renders, and encode in order')
 a=p.parse_args()
 if a.count<1 or a.count+a.start-1>720 or a.start<1:p.error('Range must be within frames 1–720')
 process(ROOT/(a.out or ('WestLake_4K.mp4' if a.width==3840 else 'WestLake_1080p.mp4')),a.width,a.style,a.count,a.start,a.threads,a.follow)
