# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional offline regeneration of the West Lake scene or the music."""
import argparse, os, subprocess, sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--blender',default=os.environ.get('BLENDER','blender'),help='Path to Blender 4.5.6 LTS')
p.add_argument('--optix',action='store_true',help='Select NVIDIA OptiX for the rebuilt scene')
p.add_argument('--audio',action='store_true',help='Build the soundtrack only using FFmpeg, NumPy and SciPy')
a=p.parse_args()
out=root/'delivery'
out.mkdir(exist_ok=True)
if a.audio:
 for name in ['Mick_','xkeril','Magnesus']:
  subprocess.run(['ffmpeg','-loglevel','error','-y','-i','ref/'+name+'.mp3','-t','70','-ar','48000','-ac','2','work/'+name+'.wav'],check=True)
 for task in ('music','stems'):
  subprocess.run([sys.executable,'src/'+task+'.py'],check=True)
 print('Audio in',out)
else:
 env=dict(os.environ,WLROOT=str(root))
 subprocess.run([a.blender,'-b','--factory-startup','--python-exit-code','3','-P','src/main.py','--',
    'mode','preview',*(['optix'] if a.optix else []),'ocean','mist','stage','pack','res','3840','spp','72','save','delivery/WestLake.blend','frames',''],env=env,check=True)
 if not (out/'WestLake.blend').is_file():raise RuntimeError('Missing .blend')
 print('Rebuilt scene',out/'WestLake.blend')

