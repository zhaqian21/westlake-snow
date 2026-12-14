# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the shot-linked sequence. blender -b --factory-startup -P src/film.py -- --draft"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from story import *
from contact import contact
from sculling import ripple
from textile import stitch_coords
from island import pavilion
from lake import lake,hoarfrost
from light import bounced
def exclusions(col,when):
 for ob in list(col.all_objects):
  if ob.type in ('EMPTY','ARMATURE','CAMERA'):continue
  if any(fc.data_path=='hide_render' for fc in active_channels(ob)):continue
  anim(ob,'hide_render',when)
def master():
 (R/'test/polish').mkdir(exist_ok=True,parents=True)
 clear();setup(3840,2160,64);sc.render.fps=24
 sc.name='湖心亭看雪  |  初更';sc.frame_start=1;sc.frame_end=4320
 sc.view_settings.exposure=.86;sc.render.use_persistent_data=True
 sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_min_samples=12;sc.cycles.adaptive_threshold=.021
 sc.cycles.use_preview_denoising=True;sc.cycles.preview_samples=16
 sc.render.filepath='//frames/HX_';sc.render.image_settings.color_depth='16'
 group('04  |  场记')
 boat=riverboat();isle=pavilion();dock=wharf();status('三景 • 完成')
 if '--units' in arg:
  from lake import sky
  sky();box('试演 • 湖',(0,0,-1.),(6000,6000,2),newmat('水','26383f',.144,.48))
 else:water=lake(boat.root)
 cast=drama(boat,isle)
 pair_hands(boat,cast);contact(boat,cast,dock);breath(cast)
 stitch_coords();bounced(boat,isle,dock)
 if '--units' not in arg:
  use(boat.co);ripple(boat,water)
 # appearance at first watch, before which the pier is empty
 sel=[(0,True),(20,False)]
 for c in [boat.co,cast['yu'].co,cast['zhou'].co]:exclusions(c,sel)
 shots=storyboard(boat,dock,isle);status('分镜 • 完成',len(shots))
 D.orphans_purge(do_recursive=True);hoarfrost();status('场景对象',len(D.objects))
 if '--draft' in arg:
  setup(640,360,2);sc.view_settings.exposure=.86;sc.cycles.adaptive_min_samples=0
  sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
  sc.render.use_persistent_data=True;sc.render.use_simplify=True;sc.render.simplify_subdivision_render=0
  sc.render.simplify_subdivision=0
 sc.frame_set(ftime(101.8));bpy.context.view_layer.update()
 sc['序列说明']='180 s / 24 fps · 选择时间标记切换镜头。时码起点对应第 1 帧。'
 sc['版次']='本地动态分镜' if '--draft' in arg else '精修版'
 sc['地理基准']='OSM 9035381271 · 30.2485652, 120.1397171 · 岛心近似定位'
 sc['文献限制']='清喜阁体量、开间、层数、屋顶、彩绘、埠头和服色均为创作推定。'
 sc.frame_set(1)
 path=R/opt('--save','test/polish/rough.blend' if '--draft' in arg else 'test/polish/Huxin.blend')
 if '--pack' in arg:
  # Blender resolves these labels from packed payloads even when the project moves.
  sc.render.filepath='//frames/hx_'
  for im in D.images:
   if im.source=='FILE' and not im.packed_file and im.filepath:im.pack()
  bpy.ops.file.pack_all()
  for im in D.images:
   if im.source=='FILE' and im.packed_file:im.filepath_raw='//textures/'+Path(im.filepath).name
  sc['拍摄手记']='起点 1，终点 4320。相机随时间标记切换。生成连续帧后用配套脚本合入对白、环境声及片名。'
 for area in bpy.context.screen.areas:
  if area.type=='VIEW_3D':
   sp=area.spaces.active;sp.clip_start=.015;sp.clip_end=14000
   sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA'
   sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(path),relative_remap=True,compress='--pack' in arg)
 status('保存',path)
 if '--scout' in arg:
  for num in [1,2,4,7,8,9,12,14,18,24,31]:
   r=shots[num-1];t=r['t']*.44+r['end']*.56
   expose('proof/pilot%02d.png'%num,ftime(t))
if __name__=='__main__':master()

