# SPDX-License-Identifier: GPL-3.0-or-later
"""The first twenty seconds are a separate camera unit derived from the locked film.
Load the main project before running this script. No background actor data are needed by the unit.
Blender 4.5.6. All dimensions and wind speeds use metres and seconds.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import *
import bmesh
from winter import patch,crown
import objects
from mathutils import noise as perlin
dock=D.objects['临湖 • 住处']
out=R/'test/opening'
out.mkdir(exist_ok=True,parents=True)
def isolate():
 sc.frame_set(1)
 # Hold the wake coordinate transform, without pulling an off-camera armature into this unit.
 wake=D.objects.get('舟首 • 水迹坐标')
 if wake:
  mat=wake.matrix_world.copy()
  wake.parent=None;wake.matrix_world=mat
 keep={dock}
 for c in list(D.collections):
  if c.name[:2] in ['02','10'] or c.name.startswith('03  |  雪光'):keep.update(c.objects)
 for ob in list(D.objects):
  if ob.type=='CAMERA' and ob.name[:2] in ['01','02']:keep.add(ob)
  if ob.parent==dock and ob.type=='LIGHT':keep.add(ob)
  if ob.type=='LIGHT' and ob.data.type=='SUN':keep.add(ob)
 for m in list(sc.timeline_markers):
  if m.frame>480:sc.timeline_markers.remove(m)
 for ob in list(D.objects):
  if ob not in keep or ob.name.startswith(('湖石 • 湿岸','飞雪 •','树根 • 雪')):D.objects.remove(ob,do_unlink=True)
 for c in list(D.collections):
  if not c.all_objects:D.collections.remove(c)
 sc.frame_end=480
 sc.name='湖心亭看雪  |  水埠 · 初更'
 sc['序列说明']='帧 1 至 480 · 24 fps · 第 481 帧切至人物正片。'
 del sc['拍摄手记']
 sc['版次']='开场 · 银霰'
 # No changes to the film camera path. New focus pull isolates the larger, closer flakes.
 a,b=[m.camera for m in sorted(sc.timeline_markers,key=lambda x:x.frame)]
 a.data.dof.use_dof=True;a.data.dof.focus_distance=7.95;a.data.dof.aperture_fstop=3.15;a.data.dof.aperture_blades=9
 a.data.clip_start=.32;a.data.clip_end=280
 b.data.dof.aperture_fstop=5.6;b.data.clip_start=.235;b.data.clip_end=280
 sc.camera=a
 for ob in D.objects:
  # Only the moving foreground particles require intra-frame sampling.
  if ob.type=='MESH':ob.cycles.use_motion_blur=False
 lake=D.objects['微波 • FFT']
 # A dense local water patch covers all camera and reflected rays, including the pilings.
 old=lake.data
 water=old.materials[0]
 X,Y=np.meshgrid(np.r_[np.linspace(-30,-1,23),np.linspace(-.7,33.,251),np.linspace(33.16,78,32)],np.r_[np.linspace(-1366,-1332,27),np.linspace(-1331.9,-1308.,231),np.linspace(-1307.8,-1265.,38)])
 data=D.meshes.new('水埠 • 局部水面')
 data.from_pydata(np.stack([X.ravel(),Y.ravel(),np.zeros(X.size)],axis=-1).tolist(),[],grid(X.shape[1],X.shape[0],False))
 data.materials.append(water);data.update();lake.data=data;smooth(lake)
 lake.modifiers[0].resolution=11
 sc.render.use_motion_blur=True;sc.render.motion_blur_shutter=.385
 sc.render.use_persistent_data=True
 sc.cycles.use_auto_tile=False
 sc.render.filepath='//frames/hx_'
 sc.cycles.samples=32
 group('01  |  近岸 · 雪痕')
 status('开场背景',len(D.objects))
def jitter_rock(bank,base,r,wx,wy,h,yaw,order):
 # Weathered limestone under an unbroken cap. Both surfaces share the same crest.
 N=22
 phase=r.uniform(0,tau);lift=r.uniform(-.11,.11);ax=r.uniform(-.16,.16)
 sph=lambda t:sin(t)*abs(sin(t))**(-.255) if sin(t) else 0
 st=[];sn=[]
 def point(a,z,rad,fluff=0):
  radial=1+.062*cos(a*3+phase)+.052*sin(a*5-2*phase)+.022*cos(8*a+z*6)
  q=rad*radial
  x=wx*(sph(a)*q+ax*z);y=wy*(sph(a-pi/2)*q+lift*z)
  xx=x*cos(yaw)-y*sin(yaw);yy=x*sin(yaw)+y*cos(yaw)
  p=V(base)+V((xx,yy,h*z+.058*sin(a*2.0+phase)*rad+.046*cos(a*4+phase)*rad))
  wav=perlin.noise(p*5.43,noise_basis='PERLIN_NEW')+.34*perlin.noise(p*15.29,noise_basis='PERLIN_NEW')
  p.x+=.038*wav;p.y+=.046*wav;p.z+=.032*wav+fluff
  return p
 for z,w in [(-.51,.73),(-.27,.9),(.06,.982),(.21,1),(.35,.982),(.67,.942),(.781,.918),(.91,.825),(.982,.67),(1.,.51),(1.,.19),(1.,.053)]:
  st.append([point(k*tau/N,z,w) for k in range(N)])
 for z,w,amt in [(.87,.32,0),(.837,.724,0),(.854,.842,.16),(.879,.907,.45),(.957,.864,.57),(1,.742,.88),(1.024,.562,.98),(1.035,.309,1),(1.032,.052,1)]:
  rr=[]
  for k in range(N):
   a=k*tau/N
   rr.append(point(a,z,w,.086*amt+.021*sin(7*a-1.75*phase)*w*amt-.035*(1-amt)*sin(4*a+order)))
  sn.append(rr)
 bank.add(sum(st,[]),grid(N,len(st),True,False,True),0)
 bank.add(sum(sn,[]),grid(N,len(sn),True,False,True),1)
def shore():
 r=rng(9593)
 rock=D.materials['石 • 太湖'].copy();rock.name='湖石 • 水脚'
 snow=D.materials['雪 • 新积']
 bank=Batch([rock,snow])
 for cx,cy in [(4.73,-4.08),(-4.61,-4.08)]:
  for j in range(23):
   x=cx+r.gauss(0,1.69)
   if abs(x)<2.1:x=2.1*(1 if cx>0 else -1)
   y=cy+r.gauss(0,.79)
   radius=r.uniform(.32,.89)
   jitter_rock(bank,(x,y,-.05),r,radius,r.uniform(.35,.93),r.uniform(.49,1.43)*min(1.06,1.19+(-y-4)*.157),r.uniform(0,pi),j)
 rocks=bank.finish('太湖石 • 湿痕与积雪',dock,0,True)
 subdiv(rocks,1)
 # Water darkens the stone from below.
 t,p=tp(rock)
 xyz=node(t,'ShaderNodeNewGeometry',-1870,-760).outputs[0]
 z=node(t,'ShaderNodeSeparateXYZ',-1650,-760);send(t,xyz,z,0)
 no=noise(t,xyz,8.6,3.8,.61,-1625,-1058)
 h=mathnode(t,'ADD',z.outputs[2],mathnode(t,'MULTIPLY',no,.154,-1394,-1010),-1164,-830)
 rngn=node(t,'ShaderNodeMapRange',-892,-910);send(t,h,rngn,0)
 for i,u in enumerate([.09,.57,.243,1.],1):send(t,u,rngn,i)
 shade=mathnode(t,'MULTIPLY',rngn.outputs[0],mathnode(t,'ADD',no,.54,-752,-1215),-506,-847)
 bc=p.inputs['Base Color'].links[0].from_socket
 send(t,mix(t,bc,shade,1,'MULTIPLY',-152,410),p,'Base Color')
 # Real capping courses and clumps on the cheeks of the stone stair.
 for j in range(6):
  for sign in (-1,1):
   patch(dock,'阶角 • 雪枕',(.084+1.59*sign,-2.76-.382*j,.604+.14*j+.116),.125,.215,r.uniform(.037,.079),snow,643+j*3+sign,True)
 for x in (-1,1):
  for j in range(11):
   patch(dock,'石隙 • 新雪',(x*(2.1+r.random()*3.28),-4.29+r.random()*.294,1.313),r.uniform(.41,1.07),r.uniform(.45,.67),r.uniform(.089,.187),snow,r.randint(0,4096),True)

def snow():
 group('02  |  落雪 · 疏密与远近')
 bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1)
 bm.verts.index_update();vs=[v.co.copy() for v in bm.verts]
 faces=[tuple(v.index for v in face.verts) for face in bm.faces];bm.free()
 mats=[newmat('落雪 • 凝絮','dce7f2',.84,glow=.137),newmat('落雪 • 透光','eff4fe',.83,glow=.265)]
 for m in mats:m.cycles.emission_sampling='NONE'
 # Disordered flakes. Each narrow stream has independent turbulent wind and terminal speed.
 for j in range(21):
  r=rng(81000+17*j);b=Batch(mats)
  speed=.735+.364*r.random();omega=r.uniform(.65,1.21)
  amp=r.uniform(.23,.83);phase=r.uniform(0,tau);bias=r.uniform(-.13,.222)
  # Protect the closest few centimetres of the lens. Out-of-focus flakes remain camera-rendered.
  for i in range(1320):
   x=r.uniform(-8.97,6.87);y=r.uniform(-5.77,2.01);z=r.uniform(0,14.25)
   radius=min(.0086,max(.0013,r.lognormvariate(-5.67,.433)))
   if r.random()<.125:radius*=1.31
   quat=Euler((r.uniform(0,tau),r.uniform(0,pi),r.uniform(0,tau))).to_quaternion()
   base=V((x,y,z));thin=r.uniform(.33,.7);wide=r.uniform(.78,1.285)
   coords=[base+quat@V((p.x*wide,p.y,p.z*thin))*(radius*r.uniform(.78,1.27)) for p in vs]
   b.add(coords,faces,1 if i%3 else 0)
  q=b.finish('松雪 • 第 %02d 阵'%(j+1),dock,0,True)
  q.visible_shadow=False;q.visible_diffuse=False;q.visible_glossy=False
  finish=13.79+1.25*(j%4)/3 if j>3 else 16.4-.22*j
  # Thin each sheet as its high edge falls below the parapet. No cyclic respawning.
  start=min(2.45,speed*finish-14.63)
  for sec in np.arange(-.5,20.51,.25):
   kf(q,'location',sec,(amp*sin(omega*sec+phase)+bias*sec-.29+.094*cos(sec*2.19+phase),.178*cos(.94*sec+phase)+.11*sin(1.7*sec+phase),start-speed*sec+.054*sin(3*.67*sec+phase)))
  show(q,0,finish)
  q.cycles.use_motion_blur=True;q.cycles.use_deform_motion=False
 # sparse falling snow in the water close-up, with the remaining ripples circling out
 for j in range(3):
  b=Batch(mats);r=rng(3685+j)
  for i in range(51):
   x=r.uniform(-2.55,.69);y=r.uniform(-1.27,.48);z=r.uniform(-.65,3.15)
   radius=r.uniform(.0016,.0048)
   off=V((x,y,z));quat=Euler((r.random()*5.,r.random()*2.,r.random()*tau)).to_quaternion()
   b.add([off+quat@V((p.x,p.y,p.z*.6))*(radius*r.uniform(.7,1.21)) for p in vs],faces,i%2)
  q=b.finish('水面 • 零雪 %02d'%j,dock,0,True)
  q.visible_shadow=False;q.visible_diffuse=False;q.visible_glossy=False
  for sec in np.arange(11,19.1,.2):
   kf(q,'location',sec,(.18*sin(sec*1.15+2*j)+(sec-13)*.138,.07*sin(sec*1.87+j),-(sec-12.65)*(.85+.076*j)))
  show(q,12.65,16.7)
  q.cycles.use_motion_blur=True;q.cycles.use_deform_motion=False
 status('落雪完成')
def accents():
 group('03  |  枝雪与纸窗')
 r=rng(19605)
 # Restore a thin stand of bare willows beyond the lodge and across the far margin.
 for j in range(7):
  x=-8.24-2.05*j+r.random()*1.2;y=-8.65-r.random()*4.3
  crown(dock,(x,y,-.29),r.uniform(4.3,7.89),819+j,(r.uniform(-1.23,1.06),1.32),.63,True)
 snow=D.materials['雪 • 新积'];wood=D.materials['木 • 湿枝']
 # Snow has weight and a fine spindrift lip where it leaves the old sill.
 for sign in (-1,1):
  for i in range(8):
   x=sign*(2.01+.5*i)
   patch(dock,'门沿 • 积霜',(x,-4.562,1.441),r.uniform(.47,.78),r.uniform(.114,.286),.111,snow,2367+i+sign,True)
 for panel in D.objects:
  if not panel.name.startswith('纸窗 • 微明'):continue
  m=panel.data.materials[0]
  if not m.name.startswith('窗 • 夜读') or m.get('paper'):continue
  m['paper']=1
  t,p=tp(m)
  texco=coords(t,(1.,1.,.43),xyz=(-1486,567))
  n0=noise(t,texco,2.4,5.1,.64,-1164,573)
  n1=noise(t,texco,351,2,.57,-1144,291)
  n=mathnode(t,'MULTIPLY',n0,mathnode(t,'ADD',.81,mathnode(t,'MULTIPLY',n1,.38,-936,266),-736,310),-569,506)
  clr=mix(t,rgba('964d21'),rgba('ffcd7b'),n,'MIX',-238,512)
  send(t,clr,p,'Emission Color')
  send(t,clr,p,'Base Color')
  bump(t,p,n1,.00087,.3)
  for sec,v in [(0,.06),(2.67,.085),(4.31,.782),(6.27,.073),(8.01,.81),(9.76,.09),(12.73,.814),(20,.844)]:kf(p.inputs['Emission Strength'],'default_value',sec,v)
 for i,x in enumerate((-3.6,1.2)):
  o=light('内室 • 晚灯',(x,-6.573,2.45),3.5,'ffba70',1.52,dock,(x,-4.001,1.004),.78)
  for sec,v in [(0,1),(2.67,1.27),(4.31,14),(6.27,1),(8.01,15.15),(9.76,1.31),(12.73,15.2),(20,15.15)]:kf(o.data,'energy',sec,v)
 status('纸窗完成')
def main():
 from shore_detail import drift,trickle,beyond
 isolate();shore();accents();snow();drift(dock);trickle(dock);beyond(dock)
 D.orphans_purge(do_recursive=True)
 sc.frame_set(1);bpy.context.view_layer.update()
 if '--save' in arg:
  bpy.context.preferences.filepaths.save_version=0
  for im in D.images:
   if im.source=='FILE' and not im.packed_file:im.pack()
  bpy.ops.file.pack_all()
  for im in D.images:
   if im.source=='FILE' and im.packed_file:im.filepath_raw='//textures/'+Path(im.filepath).name
  bpy.ops.wm.save_as_mainfile(filepath=str(out/'Huxin.blend'),compress=True,relative_remap=True)
  status('可移植开场',len(D.objects),len(D.images))
 if '--probe' in arg:
  sc.render.resolution_x=1280;sc.render.resolution_y=720;sc.render.image_settings.color_depth='8';sc.cycles.samples=8;sc.cycles.adaptive_min_samples=4
  for f in map(int,opt('--probe').split(',')):expose('test/opening/p%04d.png'%f,f)
if __name__=='__main__':main()

