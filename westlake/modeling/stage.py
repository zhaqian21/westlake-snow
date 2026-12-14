# SPDX-License-Identifier: GPL-3.0-or-later
# Shot-level controls (also stored directly in the .blend)
s.render.use_motion_blur='still' not in args
s.render.motion_blur_shutter=.355
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=float(opt('threshold',.0185))
s.cycles.adaptive_min_samples=int(opt('minimum',12))
s.cycles.use_auto_tile=False
s.cycles.use_denoising=True
s.cycles.denoising_prefilter='ACCURATE'
s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.denoiser='OPENIMAGEDENOISE'
s.cycles.denoising_use_gpu=True
s.cycles.use_animated_seed=False
s.cycles.preview_samples=24
s.cycles.preview_denoiser='AUTO'
s.cycles.seed=347
s.cycles.max_bounces=3
s.cycles.sample_clamp_indirect=7.2
s.render.image_settings.compression=12
s.render.film_transparent=False
s.render.dither_intensity=1.12
s.render.image_settings.color_depth='8'
s.render.resolution_percentage=100
s.render.fps=24
s.render.fps_base=1
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.frame_start=1;s.frame_end=720
s['Authoring']='Original aerial study | Xihu, Hangzhou'
s['Frame reference']='1 m per Blender unit • origin at Duanqiao • +X toward northeast, +Y northwestern shore'
s['Terrain']='produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.'
s['Basemap']='© OpenStreetMap contributors, ODbL. https://www.openstreetmap.org/copyright'
s['Materials']='Poly Haven • CC0 • Qwantani Dawn (Pure Sky), Concrete Block Wall 02, Weathered Brown Planks, Snow 02'
if 'pack' in args:
 for im in bpy.data.images:
  if im.source=='FILE' and im.filepath:
   im.pack()
   im.filepath='//textures/'+Path(im.filepath).name
   im.filepath_raw=im.filepath
 txt=bpy.data.texts.new('导读 • WEST LAKE')
 txt.write("""湖山霁雪   |   AFTER SNOW AT WEST LAKE

镜头运动在 01 集合，时间线有四段标记。起止帧 1–720，24 fps，3840 × 2160。
02 是断桥和拱圈，03 是白堤，04 为宝石山和孤山。05–07 依次是建筑、摇橹船与灯具。
08 的树木分布用几何节点控制，可调整种子、大小。09 使用海洋修改器叠加细波，船尾波纹绑定船身。
10 是体积雾。11 为岸线构造、积雪和护桩。动画在镜头可见范围内设计。
文件内含渲染所需贴图。独立音轨 Morning.wav 从第 1 帧开始。调色、微光和音频混合见随附导出脚本。
Cycles 采用 OpenImageDenoise 降噪。默认输出图像序列 //frames/。推荐使用 OptiX。
"""+'\n'.join(str(s[key]) for key in ('Terrain','Basemap','Materials')))

