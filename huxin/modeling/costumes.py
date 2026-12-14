# SPDX-License-Identifier: GPL-3.0-or-later
"""Portrait lenses and a standing scale study. The same controls and costumes as the film."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rig import *
from textile import stitch_coords
clear();setup(2320,1044,14)
world('bac5d2',.275);g=group('镜前 · 试装')
sc.view_settings.exposure=.18
light('天光',(-1.74,-3.22,4.67),396,'dae6fa',2.8,None,(0,-.2,.81))
light('炭光',(-3,-1.1,1.86),47,'ffd6a3',1.22,None,(-.9,0,1.31))
light('侧光',(2.57,1.44,2.97),651,'ffe4c6',2.06,None,(0,0,1.1))
light('发丝',(-2.16,.94,2.72),215,'bed9ff',1.8,None,(-.63,0,1.1))
light('眼神',(.05,-2.41,1.32),31,'ffdab5',.92,None,(0,0,1.41))
box('地',(0,0,-.041),(22,25,.08),patina('薄尘','42413d',.67,scale=5,d=.002))
box('幕',(0,3.62,0),(28,.18,14),patina('素幕','2f3943',.78,scale=2,d=.002))
cam=camera('众人',(.06,-7.024,1.25),(.025,0,.938),53)
cast=[]
for j,k in enumerate(('zhou','yu','ke','jin','tong')):
 if '--only' in arg and k!=opt('--only'):continue
 x=(j-2)*.912
 s=actor(k);locate(s,0,(x,0,0),[36,18,-15,-28,-43][j])
 pose(s,0,0,([4,-1,1,-1,5][j],0,0))
 look(s,0,[4,1,-4,3,-9][j],[-10,9,-8,18,7][j],[1,-4,3,5,2][j],[(1,0),(2,-6),(-4,6),(3,-5),(-7,9)][j])
 rest(s,0,('stand','cold','salute','cold','stand')[j])
 if j in (2,3):morph(s.head,'smile',0,.67 if j==2 else .295)
 cast.append(s)
stitch_coords();sc.frame_set(1);bpy.context.view_layer.update()
sc.camera=cam
sc.render.use_persistent_data=True
(R/'test/polish/cast').mkdir(exist_ok=True,parents=True)
if '--save' in arg:
 bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0
 for im in D.images:
  if im.source=='FILE' and im.packed_file:im.filepath_raw='//textures/'+Path(im.filepath).name
 bpy.ops.wm.save_as_mainfile(filepath=str(R/'test/polish/Costumes.blend'),compress=True,relative_remap=True)
if '--faces-only' not in arg:expose('test/polish/cast/ensemble.png')
setup(720,900,22);sc.view_settings.exposure=-.37
for j,s in enumerate(cast):
 k=s.key;h=s.m.h;j=['zhou','yu','ke','jin','tong'].index(k)
 if '--only' in arg and k!=opt('--only'):continue
 use(g);p=s.head.root.matrix_world.translation.copy()
 delta=.031 if j in (1,2,3) else .027
 aim=p+V((delta*(1 if j in (0,1) else -1),0,-.039*h))
 view=aim+V((.089 if j in (0,1) else -.025,-1.29,.012))*h
 c=camera(k,view,aim,80,None,10)
 c.data.dof.focus_distance=(view-(p+V((0,-.086*h,.035*h)))).length
 sc.camera=c
 status('镜前',k,p,view)
 expose('test/polish/cast/'+k+'.png')
