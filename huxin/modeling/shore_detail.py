# SPDX-License-Identifier: GPL-3.0-or-later
"""Locally concentrated snowfall, fresh powder deforming along footprints, wave fronts at impact."""
from core import *
from winter import patch,crown
from mathutils import noise as perlin
def trickle(par):
 obj0=D.objects['微波 • FFT'];m=obj0.active_material;t=m.node_tree
 g=next(n for n in t.nodes if n.type=='BSDF_GLOSSY')
 input=g.inputs['Normal'];prior=input.links[0].from_socket if input.links else None
 oldlevel=input.links[0].from_node if input.links else None
 if oldlevel and oldlevel.label=='贴水 • 涟纹':
  prior=oldlevel.inputs['Normal'].links[0].from_socket if oldlevel.inputs['Normal'].links else None
 group('05  |  雪水 · 微澜')
 material=newmat('初融 • 落水','d5e8f3',.28,glow=.122)
 total=0
 for j,(u,x0,y0,v0) in enumerate([(13.14,-.516,-.65,.66),(13.88,-1.023,-.481,.44),(14.65,-.428,-.629,.7),(15.61,-.682,-.311,.48)]):
  # The last damp clumps only travel tenths of a metre. Both trajectories share the impact position.
  ob=ell('雪 • 触水',(x0,y0,0),(.00317,.00268,.00355),material,par,n=9)
  show(ob,u-1.02,u+.04)
  for i in range(-13,2):
   dt=i/12;z=-dt*(.61+j*.069)+.013*sin(6*dt)
   kf(ob,'location',u+dt,(x0+.065*dt+.026*sin(9*dt),y0+.074*dt,z))
  ob.visible_shadow=False;ob.cycles.use_motion_blur=True;ob.cycles.use_deform_motion=False
  origin=pivot('雪水 • 落点 '+str(j+1),par,(x0,y0,0))
  x,y=-1484,-3281-j*587
  point=node(t,'ShaderNodeTexCoord',x,y,object=origin)
  point.label='檐滴 · '+str(j+1)
  flat=node(t,'ShaderNodeVectorMath',x+210,y,operation='MULTIPLY');send(t,point.outputs['Object'],flat,0);send(t,(1,1,0),flat,1)
  leng=node(t,'ShaderNodeVectorMath',x+415,y,operation='LENGTH');send(t,flat.outputs[0],leng,0)
  radius=mathnode(t,'SUBTRACT',leng.outputs[1],0.,x+630,y)
  radius.node.label='半径 • 波速 0.176 m/s'
  for dt in [-.12,0,1.39]:kf(radius.node.inputs[1],'default_value',u+dt,dt*.176)
  thick=mathnode(t,'MULTIPLY',radius,radius,x+877,y-166)
  fall=mathnode(t,'POWER',2.71828,mathnode(t,'MULTIPLY',thick,-2160,x+1093,y-163),x+1271,y-183)
  mag=mathnode(t,'MULTIPLY',fall,0,x+1453,y-141)
  for off,f in [(-.053,0.),(0,.144),(.091,1),(.47,.596),(.91,.191),(1.27,.0)]:
   kf(mag.node.inputs[1],'default_value',u+off,f*v0)
  phase=mathnode(t,'MULTIPLY',radius,279+j*16,x+1108,y+70)
  wave=mathnode(t,'SINE',phase,None,x+1340,y+70)
  layer=mathnode(t,'MULTIPLY',wave,mag,x+1698,y)
  total=mathnode(t,'ADD',total,layer,x+1954,y)
 b=node(t,'ShaderNodeBump',879,-3300);b.label='雪触水 • 波环'
 send(t,total,b,'Height');send(t,.00106,b,'Distance');send(t,.815,b,'Strength')
 if prior:send(t,prior,b,'Normal')
 send(t,b.outputs[0],g,'Normal')
def drift(par):
 group('04  |  屐痕 • 涌雪')
 rng0=rng(5191673);mat=D.materials['雪 • 新积']
 for obj0 in list(D.objects):
  if obj0.name.startswith(('阶 • 残霰','门沿 • 积霜','岸 • 新雪','石隙 • 新雪')):D.objects.remove(obj0,do_unlink=True)
  elif obj0.name.startswith('印') and obj0.type=='MESH' and obj0.parent==par:D.objects.remove(obj0,do_unlink=True)
 # Set the snow lip down on the sill and on the outer ends of the stone balusters.
 for sig in [-1,1]:
  for j in range(7):
   x=sig*(2.062+j*.56)
   patch(par,'瓦阶 • 雪积',(x,-4.701,1.366),rng0.uniform(.59,.88),rng0.uniform(.257,.332),rng0.uniform(.108,.158),mat,2019+j*7+sig,True)
   patch(par,'墙端 • 积雪',(x,-4.796,1.431),rng0.uniform(.43,.74),.192,rng0.uniform(.073,.138),mat,222+sig+j,True)
  for j in range(7):
   x=(2.857+j*.543)*sig
   w=rng0.uniform(.641,.856);h=rng0.uniform(.53,.69);z=rng0.uniform(.836,1.212)
   cap=ring('石岸 • 压岸',[(.04,.71*w,.689*h),(.323,w,h),(.732,.952*w,h),(.927,.863*w,.897*h),(.99,.614*w,.81*h),(1.,.22*w,.19*h)],D.materials['湖石 • 水脚'],par,(x,-4.086,-.018),n=15,sub=2,jit=lambda p,a,i:V((p.x,p.y+.031*cos(a*3+i),p.z*z+.029*sin(a*2+i*.15))))
   patch(par,'石凹 • 蓄雪',(x,-4.086,z-.086),w*.886,h*.865,rng0.uniform(.18,.291),mat,113*j+sig+17,False)
  # Delicate frost and last year's stems emerge through the snow near the waterline.
  for x,y,z,slope in [(2.238*sig,-3.169,.578,1.04),(4.253*sig,-3.73,.799,1.25),(3.292*sig,-3.013,.562,.85)]:
   twigs=[];frost=[]
   for j in range(17):
    u=rng0.uniform(-1,1);v=rng0.uniform(-.86,.78);h=rng0.uniform(.36,.89)*slope
    path=[]
    for k in range(8):
     a=k/7
     path.append((x+u*h*a**1.27+.012*sin(5*a+j),y+h*v*a+.089*sin(j*3),z+h*(a-.61*a*a*abs(u)),.84-.72*a))
    twigs.append(path)
    if j%3==1:frost.append([(a,b,c+.004,.76*ss) for a,b,c,ss in path[2:]])
    if j%2==0:
     p=path[4];twigs.append([p,(p[0]-.045,p[1]+.042,p[2]+.09,.377),(p[0]-.095,p[1]+.101,p[2]+.137,.131)])
   strands('蓑草 • 雪梗',twigs,.006,D.materials['木 • 湿枝'],par,1,res=0)
   strands('丛霜 • 雪梗',frost,.0069,mat,par,1,res=0)
 for i in range(6):
  z0=.604+.14*i;y0=-2.76-.382*i
  rows=[];sink=[]
  shoe=(.184 if i%2 else -.092)+rng0.uniform(-.057,.075)
  for row in range(17):
   vv=row/16;y0a=.393*(vv-.5)
   line=[]
   for k in range(94):
    q=(k/93-.5)*3.06
    x=q+.084
    y=y0a+.007*sin(6*q+2*i)+.005*sin(18*q+2.8*i)
    wav=perlin.noise(V((3.71*x,(y+y0)*5.73,z0*3)),noise_basis='PERLIN_NEW')
    n=perlin.noise(V((17.7*x,(y+y0)*14.73,z0*7)),noise_basis='PERLIN_NEW')
    edge=.155*wav+.079*n
    cover=ease((min(1.-vv,vv)+.042+edge*.28)/.177)
    h=.052+.015*wav+.007*n+.03*(abs(q)/1.53)**3
    if vv<.05 or vv>.96:h=-.007
    else:h=h*cover-.003
    d=hypot((x-shoe+.092*y)/.064,(y-.013)/.133)
    cut=ease((1.083+.038*wav-d)/.322)
    line.append((x,y,h))
    sink.append((x,y,h*(1-.962*cut)))
   rows.append(line)
  p=surf('踏步 • 新雪 %d'%(i+1),rows,mat,par,(0,y0,z0+.0006),cycle=False,smooth=True,sub=1)
  blank=shape(p,'填平鞋迹',sink,False)
  for u,v in [(0,1),(3.5,.802),(7.24,.469),(11.6,0)]:kf(blank,'value',u,v)
  for u,v in [(0,.21),(3.5,.412),(6.8,.693),(11.92,1)]:kf(p,'scale',u,(1,1,v))
 # Twig texture and depth. A little fresh snow weights the upward side of each main bough.
 for ob in list(D.objects):
  if ob.type=='CURVE' and ob.name.startswith('覆枝 • 雪'):
   ob.data.bevel_depth*=1.46
  if ob.type=='CURVE' and ob.name.startswith('覆梢 • 雪'):
   ob.data.bevel_depth*=1.26
 # Rim frost on stone seams and a downward dark damp band on the wet masonry.
 for name in ('石 • 临水','石 • 阑干','石 • 岛基'):
  mt=D.materials.get(name)
  if not mt:continue
  t,p=tp(mt)
  old=p.inputs['Base Color'].links[0].from_socket
  tc=coords(t,(1.,1.,2.1),xyz=(-2147,-720))
  a=noise(t,tc,4.77,4.3,.62,-1828,-779)
  b=noise(t,tc,51.8,3.1,.572,-1828,-1124)
  f=mathnode(t,'MULTIPLY',a,b,-1505,-697)
  mask=mathnode(t,'ADD',mathnode(t,'MULTIPLY',f,1.47,-1211,-710),.495,-932,-741)
  send(t,mix(t,old,mask,.94,'MULTIPLY',-120,650),p,'Base Color')
  prior=p.inputs['Normal'].links[0].from_socket if p.inputs['Normal'].links else None
  rough=bump(t,p,b,.0042,.41,-83,-913)
  if prior:send(t,prior,rough,'Normal')
def beyond(par):
 group('06  |  雪林 • 远岸')
 # The soft shore behind the dark foreground branches is independent of the detailed nearby grove.
 # A low bank presents an uneven horizon through the layers of permeable bare crowns.
 r=rng(61789)
 far=newmat('残雪 • 远山','728998',.83)
 t,p=tp(far)
 sub=D.node_groups.get('初更 • 湖上水气')
 if sub:
  subnode=node(t,'ShaderNodeGroup',374,128,node_tree=sub);end=t.nodes.get('Material Output');end.location.x+=310
  send(t,p.outputs[0],subnode,0);send(t,subnode.outputs[0],end,0)
 for h in range(2):
  rows=[]
  for q in range(9):
   row=[]
   for j in range(156):
    y=-90+j*.95
    x=-138.8+11.64*q+4.7*cos(.17*y)-6*h
    z=max(0,sin(pi*q/8))**1.23*(5.27+1.94*sin(y*.113+h*2)+1.77*cos(.175*y)+1.01*perlin.noise(V((y*.5,q*.25,h)),noise_basis='PERLIN_NEW'))-.7
    row.append((x,y,z))
   rows.append(row)
  surf('云岫 • 远岸',rows,far,par,cycle=False,smooth=True,flip=True,sub=1)
 for j in range(20):
  x=-33-5.1*sin(j*1.321)-.42*j;y=-35+j*2.9
  par0=crown(par,(x,y,.018),r.uniform(4.13,4.724),1003+j,(r.uniform(-1.09,2.038),r.uniform(.27,1.4)),.813,True)
  par0.scale=(1.38,1.38,r.uniform(1.,1.82))
  for q in par0.children:
   if q.type=='CURVE' and q.name.startswith(('枝 •','干 •')):q.data.materials[0]=far
 status('远岸已装配')

