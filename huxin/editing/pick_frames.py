# SPDX-License-Identifier: GPL-3.0-or-later
"""Extract one editorial still per shot from the exact negative selected by conform.
Retain the original RGB48 values of the independent lossless camera stills."""
from pathlib import Path
import sys,subprocess,hashlib,os,json,re,concurrent.futures,shutil
import numpy as np
from PIL import Image
import conform as C
root=C.root
slots=[209,343,509,675,715,761,843,951,1610,1991,2081,2163,2255,2304,2388,2458,2560,2641,2712,2811,2903,2953,3049,3119,3210,3293,3379,3451,3601,3663,3697,3722,3796,3916,4047,4135,4247]
labels={209:'大雪三日',951:'拥毳衣炉火',1789:'上下一白',2255:'到亭上',2458:'湖中焉得',3916:'舟子喃喃'}
posters={**labels,1610:'独往',2439:'初见'}
gallery=Path('art/film-stills');gallery.mkdir(exist_ok=True)
stills=Path('deliverables/stills');stills.mkdir(exist_ok=True)
manifest=Path('production/completion/stills');manifest.mkdir(parents=True,exist_ok=True)
def read(f):return C.read(f)
def save(f,d):C.save(f,d)
def sha(f):return C.digest(f)
def log(*xs):print(*xs,flush=True)
def ff(args,**kw):
 return subprocess.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y','-xerror','-threads','2','-filter_threads','2',*args],check=True,**kw)
def pixel_hash(p):
 return ff(['-i',str(p),'-frames:v','1','-c:v','rawvideo','-pix_fmt','rgb48be','-f','hash','-hash','sha256','-'],stdout=subprocess.PIPE).stdout.decode().strip().split('=')[-1]
def make(f):
 start=1+120*((f-1)//120)
 folder,sig=C.selection(start)[0]
 movie=Path('camera')/folder/(C.name(start)+'.mp4')
 if not movie.exists():return (f,None)
 info=read(movie.with_suffix('.json'));assert info['source']['sha256']==sig and info['size']==movie.stat().st_size
 first=info['first'];r=info['source_frames'][f-first];assert r['frame']==f
 j=manifest/('%04d.json'%f)
 rec=read(j) if j.is_file() else {}
 dst=gallery/('%04d.jpg'%f)
 if rec.get('source_sha')!=r['sha'] or not dst.is_file() or sha(dst)!=rec.get('jpg'):
  assert sha(movie)==info['sha256']
  ff(['-ss','%.10f'%((f-first)/24),'-i',str(movie),'-vf','scale=1536:864:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=pc,format=yuvj444p','-frames:v','1','-q:v','1','-threads','2',str(dst)])
  assert Image.open(dst).size==(1536,864)
  rec=dict(frame=f,folder=folder,source_sha=r['sha'],jpg=sha(dst),reel=movie.name,shot=r['shot'],seconds=r['seconds'])
  save(j,rec)
 if f in posters:
  orig=Path('test/originals')/folder/('hx_%04d.png'%f)
  hero=stills/('Huxin_%04d_RGB16.png'%f)
  web=gallery/('x%04d.jpg'%f)
  if orig.is_file() and (not hero.is_file() or rec.get('rgb48_sha')!=sha(hero) or not web.exists()):
   assert sha(orig)==r['sha'],(orig,r)
   temp=hero.with_name('tmp_'+hero.name)
   ff(['-i',str(orig),'-frames:v','1','-pix_fmt','rgb48be','-c:v','png','-compression_level','5','-pred','mixed',str(temp)])
   hs=pixel_hash(temp);assert hs==pixel_hash(orig),(orig,hs)
   os.replace(temp,hero)
   with Image.open(orig) as im:im.resize((2304,1296),Image.LANCZOS).convert('RGB').save(web,quality=96,progressive=True,subsampling=0)
   rec.update(rgb48_sha=sha(hero),pixels=hs,lossless=hero.as_posix(),web=web.as_posix())
   save(j,rec);log('verified RGB48',f)
 return f,rec
def gather(strict=False):
 with concurrent.futures.ThreadPoolExecutor(2) as pool:data=dict(pool.map(make,sorted(set(slots)|set(posters))))
 pending=[k for k,v in data.items() if not v];heros=[k for k,v in data.items() if k in posters and (not v or not v.get('lossless'))]
 log('ready',len(data)-len(pending),'of',len(data),'remaining',pending,'awaiting full-resolution stills',heros)
 if strict:assert not pending and not heros
 return data
if __name__=='__main__':gather('--final' in sys.argv)
