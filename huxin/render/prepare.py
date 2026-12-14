# SPDX-License-Identifier: GPL-3.0-or-later
"""Local integrity and renderer checks. Optional Linux release install, verified against the distributed official digest."""
import sys,os,json,hashlib,platform,shutil,subprocess,argparse
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
arg=argparse.ArgumentParser()
arg.add_argument('--download',action='store_true',help='Install official Linux x64 build in tools/')
arg.add_argument('--offline',action='store_true',help='Only verify the deliverable')
arg.add_argument('--gpu',action='store_true',help='Report GPU memory and utilisation')
arg.add_argument('--blender',default=os.getenv('BLENDER',''))
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def verify():
 manifest=root/'SHA256SUMS'
 if not manifest.is_file():return
 n=0
 for line in manifest.read_text('utf8').splitlines():
  if not line:continue
  h,name=line.split('  ',1)
  p=(root/name).resolve()
  if root not in p.parents or not p.is_file() or digest(p)!=h:raise RuntimeError('Verification failed: '+name)
  n+=1
 print('Verified files',n,'including',digest(root/'Film.blend'),flush=True)
def local_blender():
 d=root/'tools';name='blender-4.5.6-linux-x64';file=name+'.tar.xz';target=d/name/'blender'
 if target.is_file():return target
 if sys.platform!='linux' or platform.machine().lower() not in ('amd64','x86_64'):raise RuntimeError('Download only available for Linux x64.')
 d.mkdir(exist_ok=True)
 dest=d/file
 expected=next(row.split()[0] for row in (root/'blender-4.5.6.sha256').read_text().splitlines() if row.endswith(file))
 if not dest.is_file() or digest(dest)!=expected:
  temp=d/(file+'.partial')
  print('Downloading',file,flush=True)
  url='https://download.blender.org/release/Blender4.5/'+file
  subprocess.run(['curl','-fLsS','--retry','4','-C','-','-o',str(temp),url],check=True)
  if digest(temp)!=expected:raise RuntimeError('Blender archive checksum mismatch. No extraction performed.')
  temp.replace(dest)
 subprocess.run(['tar','-xJf',str(dest),'-C',str(d)],check=True)
 return target
def main():
 a=arg.parse_args()
 verify()
 print('Free disk GiB',round(shutil.disk_usage(root).free/2**30,1),'logical CPU',os.cpu_count(),flush=True)
 if a.offline:return
 if a.gpu:
  subprocess.run(['nvidia-smi','--query-gpu=name,driver_version,utilization.gpu,memory.used,memory.total','--format=csv'],check=True)
  subprocess.run(['nvidia-smi','--query-compute-apps=pid,process_name,used_gpu_memory','--format=csv'],check=True)
 bl=a.blender
 if a.download:bl=local_blender()
 if not bl:
  p=root/'tools/blender-4.5.6-linux-x64/blender'
  bl=p if p.exists() else shutil.which('blender')
 if not bl:sys.exit('Specify a Blender executable using --blender or install the Linux x64 build using --download.')
 version=subprocess.check_output([str(bl),'--version'],text=True,errors='replace').splitlines()[0]
 print('Blender',bl,version,flush=True)
 if '4.5.6' not in version:print('Use 4.5.6 LTS for a frame match and resuming existing takes.',flush=True)
 if shutil.which('ffmpeg') and shutil.which('ffprobe'):
  filters=subprocess.check_output(['ffmpeg','-hide_banner','-filters'],text=True,errors='replace')
  encoders=subprocess.check_output(['ffmpeg','-hide_banner','-encoders'],text=True,errors='replace')
  print('libass',any(len(l.split())>=2 and l.split()[1]=='ass' for l in filters.splitlines()),'libx264','libx264 ' in encoders)
 else:print('FFmpeg and ffprobe are needed for encoding.')
if __name__=='__main__':main()

