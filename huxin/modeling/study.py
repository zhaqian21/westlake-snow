# SPDX-License-Identifier: GPL-3.0-or-later
"""Orthographic inspection views from the same pavilion and boat modules used in the edit."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from island import *
from skiff import *
clear();setup(1280,720,5);sc.render.use_persistent_data=True;sc.cycles.max_bounces=2;sc.cycles.diffuse_bounces=1
sc.view_settings.exposure=0;sc.view_settings.look='AgX - Medium High Contrast'
sc.world=world('e3efff',.6) or sc.world
g=group('检视')
out=R/'test/polish/study';out.mkdir(exist_ok=True,parents=True)
sun=D.lights.new('散射日光','SUN');sun.energy=2.56;sun.color=srgb('fff5e3');sun.angle=.20
src=obj('太阳',sun,None,(0,0,0),rad(31,-33,-12))
obj1=pavilion()
clay=newmat('中性胚','c7c0b2',.72);bpy.context.view_layer.material_override=clay
# Exclude practical emitters to remove the effect of the stage lighting.
for o in D.objects:
 if o.type=='LIGHT' and o!=src:o.hide_render=True
def snap(key,aim,v,span,wide=1184,tall=666):
 sc.render.resolution_x=wide;sc.render.resolution_y=tall
 cam=camera(key,V(aim)+norm(V(v))*64,aim,50)
 cam.data.type='ORTHO';cam.data.ortho_scale=span;sc.camera=cam
 expose('art/study/'+key+'.png')
 status('SHOT',key)
snap('front',(0,0,5.9),(0,-1,.028),31.6)
snap('side',(0,-.5,5.9),(1,0,.026),31.6)
snap('top',(0,-.1,1),(0,-.00001,1),31.7,1064,970)
snap('hero',(0,0,4.04),(.5,-1,.35),39.4,1344,784)
# The line view is made with a real Cycles wireframe node, on eave, struts and rail.
t,p=tp(clay);n=node(t,'ShaderNodeWireframe',-815,250);n.use_pixel_size=True;send(t,.52,n,'Size')
send(t,mix(t,rgba('dad8cd'),rgba('364854'),n.outputs[0],x=-405,y=300),p,'Base Color')
snap('wire',(-2.04,-3.56,5.43),(-.35,-1,.023),4.3)
for ob in list(D.objects):
 if ob!=src:D.objects.remove(ob,do_unlink=True)
other=riverboat();sc.frame_set(1);bpy.context.view_layer.update()
for o in D.objects:
 if o.type=='LIGHT' and o!=src:o.hide_render=True
bpy.context.view_layer.material_override=newmat('中性胚舟','b5b8b7',.68)
snap('skiff',(-.13,.26,.62),(.47,-1,.42),8.96,1248,702)

