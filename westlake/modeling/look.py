# SPDX-License-Identifier: GPL-3.0-or-later
class Shade:
 def __init__(self,m):
  self.m=m;self.T=m.node_tree;self.T.nodes.clear();self.count={}
  self.out=self.n('OutputMaterial',11,'输出 | Surface')
  self.geo=self.n('NewGeometry',-2,'几何 | World coordinates');self.P=self.geo.outputs['Position'];self.N=self.geo.outputs['Normal']
  self.co=self.n('TexCoord',-3,'映射 | Mapping')
  m.cycles.emission_sampling='NONE'
 def n(self,ty,col=0,label=''):
  q=self.T.nodes.new('ShaderNode'+ty);q.location=(col*275,self.count.get(col,350))
  self.count[col]=q.location.y-345
  if label:q.label=label
  return q
 def set(self,node,ins,val):
  if val is None:return
  f=node.inputs[ins]
  if isinstance(val,bpy.types.NodeSocket):self.T.links.new(val,f)
  elif f.type=='RGBA':
   f.default_value=(*((val,)*3 if np.isscalar(val) else val[:3]),1)
  elif f.type=='VECTOR':f.default_value=(val,)*3 if np.isscalar(val) else val[:3]
  else:f.default_value=val
 def v(self,op,a,b=None,col=2):
  q=self.n('VectorMath',col);q.operation=op;self.set(q,0,a);self.set(q,'Scale' if op=='SCALE' else 1,b)
  return q.outputs[1 if op in ['DOT_PRODUCT','LENGTH'] else 0]
 def math(self,op,a,b=0,col=3,clamp=False):
  q=self.n('Math',col);q.operation=op;q.use_clamp=clamp
  self.set(q,0,a);self.set(q,1,b);return q.outputs[0]
 def mix(self,t,a,b,col=5,method='MIX'):
  q=self.n('MixRGB',col);q.blend_type=method
  for i,u in enumerate([t,a,b]):self.set(q,i,u)
  return q.outputs[0]
 def ramp(self,x,a,b,col=4):
  q=self.n('MapRange',col);self.set(q,0,x);self.set(q,1,a);self.set(q,2,b);return q.outputs[0]
 def noise(self,p,scale,detail=3,col=1):
  q=self.n('TexNoise',col);self.set(q,0,p);self.set(q,'Scale',scale);self.set(q,'Detail',detail);return q.outputs[0]
 def image(self,f,p,color=False,col=1):
  q=self.n('TexImage',col);q.image=bpy.data.images.load(str(root/'ref'/f),check_existing=True)
  if not color:q.image.colorspace_settings.name='Non-Color'
  self.set(q,0,p);return q.outputs[0]
 def ch(self,p,i=2,col=0):
  q=self.n('SeparateXYZ',col);self.set(q,0,p);return q.outputs[i]
 def attr(self):
  q=self.n('Attribute',1);q.attribute_name='Patina';return q.outputs['Fac']
 def bump(self,h,strength,dist,N=None):
  q=self.n('Bump',5,'微表面 | mm')
  for n,v in [('Height',h),('Strength',strength),('Distance',dist),('Normal',N)]:self.set(q,n,v)
  return q.outputs[0]
 def finish(self,bs):self.set(self.out,'Surface',bs)
 def surface(self,base,rough=.69,normal=None,ambient=1.0,spec=.24,sky=True):
  # Directional sky fill integrated over a hemispherical cosine lobe.
  nz=self.ch(self.N,2,2)
  amb=self.math('ADD',self.math('MULTIPLY',nz,.23,3),.52,4)
  amb=self.math('MULTIPLY',amb,.29*ambient,6)
  alb=base
  if sky:
   # closed-form transmittance of the hazy mountain air at the reflection hit as well as primary rays
   geo=self.n('CameraData',-1,'深度 | Ray endpoint')
   d=geo.outputs['View Distance']
   alt=self.ch(self.P,2,-1)
   vert=self.ramp(alt,4,126,0)
   beta=self.math('SUBTRACT',.00124,self.math('MULTIPLY',vert,.00051,1),2)
   depth=self.math('MULTIPLY',self.math('MAXIMUM',self.math('SUBTRACT',d,12,1),0,2),beta,3)
   trans=self.math('POWER',2.718282,self.math('MULTIPLY',depth,-1,4),5)
   alb=self.v('SCALE',base,trans,7)
   air=self.mix(self.ramp(d,450,3940,4),(.233,.309,.401),(.953,.851,.777),5)
   fog=self.v('SCALE',air,self.math('SUBTRACT',1,trans,6),7)
  illum=self.v('MULTIPLY',alb,(.58,.79,1.06),8)
  glow=self.v('SCALE',illum,amb,8)
  if sky:glow=self.v('ADD',glow,fog,9)
  bs=self.n('BsdfPrincipled',10,'基材 • direct sunlight + hemispherical sky')
  if self.m in [trim,stone,metal,pathmat,hullmat]:
   for k,v in [('Base Color',alb),('Roughness',rough),('Specular IOR Level',spec*.6),('Normal',normal),('Emission Color',glow),('Emission Strength',1.)]:self.set(bs,k,v)
   self.finish(bs.outputs[0])
  else:
   self.T.nodes.remove(bs)
   di=self.n('BsdfDiffuse',9,'Lambert • diffuse');self.set(di,'Color',alb);self.set(di,'Normal',normal)
   gi=self.n('Emission',9,'散射 | Soil and sky');self.set(gi,0,glow)
   both=self.n('AddShader',10);self.set(both,0,di.outputs[0]);self.set(both,1,gi.outputs[0]);self.finish(both.outputs[0])
def materials():
 c=Shade(stone);P=c.P
 q=c.n('CombineXYZ',0)
 c.set(q,0,c.ch(P,0,-1));c.set(q,1,c.ch(P,2,-1));vec=c.v('SCALE',q.outputs[0],.58,0)
 im=c.image('concrete_block_wall_02_diff.jpg',vec,True)
 gr=c.noise(P,5,4);broad=c.noise(P,.36,3)
 pat=c.attr()
 pat=c.math('MAXIMUM',pat,.66)
 tint=c.mix(c.ramp(broad,.25,.7),(.132,.125,.116),(.49,.37,.287))
 tex=c.v('SCALE',im,3,2)
 tint=c.mix(.47,tint,tex,6,'MULTIPLY')
 wet=c.ramp(c.math('ADD',c.ch(P,2,-1),c.math('MULTIPLY',gr,.54,2)),.56,1.62)
 col=c.mix(wet,(.048,.054,.044),tint,6)
 col=c.v('SCALE',col,pat,6)
 col=c.mix(.45,col,c.ramp(gr,.19,.77),7,'MULTIPLY')
 stain=c.noise(c.v('MULTIPLY',P,(3,1,.48),0),1.32,5)
 line=c.ramp(c.math('ADD',stain,c.math('MULTIPLY',broad,.36)),.712,1.04)
 col=c.mix(line,col,(.067,.056,.042),7)
 detail=c.noise(P,28,3)
 col=c.mix(.39,col,c.ramp(detail,.26,.68),8,'MULTIPLY')
 bump=c.bump(c.image('concrete_block_wall_02_disp.jpg',vec),.58,.056)
 rough=c.mix(wet,.28,c.image('concrete_block_wall_02_rough.jpg',vec),5)
 c.surface(col,rough,c.bump(detail,.48,.012,bump),.79)
 c=Shade(trim);n=c.noise(c.P,3.55,5)
 col=c.mix(c.ramp(n,.14,.76),(.096,.086,.076),(.415,.363,.282))
 z=c.ch(c.P,2)
 col=c.mix(c.ramp(z,.29,.67),(.029,.032,.028),col)
 fine=c.noise(c.P,32,4);col=c.mix(.45,col,c.ramp(fine,.185,.76),7,'MULTIPLY')
 c.surface(col,.62,c.bump(fine,.75,.014,c.bump(n,.68,.043)),.82)
 c=Shade(seam);nz=c.ch(c.P,2);gr=c.noise(c.P,3,3)
 col=c.mix(gr,(.064,.052,.042),(.22,.16,.134))
 c.surface(col,.81,c.bump(gr,.82,.037),.16)
 c=Shade(snow)
 p=c.v('SCALE',c.P,.43,0);tex=c.image('snow_02_diff.jpg',p,True);dd=c.image('snow_02_disp.jpg',p)
 col=c.mix(.37,(.89,.928,1),tex,4)
 c.surface(col,.81,c.bump(dd,.76,.076),1)
 c=Shade(pathmat);q=c.v('MULTIPLY',c.P,(.26,1,1),0);gr=c.noise(q,.67,5);f=c.ch(c.P,1)
 k=c.ramp(c.math('ADD',gr,c.math('MULTIPLY',c.math('ABSOLUTE',f),.046)),.54,.68)
 col=c.mix(k,(.1,.077,.064),(.805,.867,.924));c.surface(col,c.mix(k,.28,.74),c.bump(gr,.67,.039),.88)
 c=Shade(landmat);p=c.P
 n=c.noise(p,.038,5)
 k=c.ramp(c.math('ADD',n,c.math('MULTIPLY',c.ch(c.N,2),.38)),.64,1.14)
 col=c.mix(k,(.022,.034,.038),(.54,.58,.59))
 c.surface(col,.92,c.bump(n,.62,2.6),.78,.025)
 c=Shade(hullmat);v=c.v('MULTIPLY',c.co.outputs['Object'],(.34,1.7,1.2),0)
 im=c.image('weathered_brown_planks_diff.jpg',v,True)
 c.surface(im,c.image('weathered_brown_planks_rough.jpg',v),c.bump(c.image('weathered_brown_planks_disp.jpg',v),.51,.018),.66)
 for m in [canopy,pine]:
  c=Shade(m);f=c.noise(c.P,2.16,3);dust=c.ch(c.N,2)
  patch=c.ramp(c.math('ADD',f,c.math('MULTIPLY',dust,.27)),.435 if m==canopy else .59,.718 if m==canopy else .825)
  col=c.mix(patch,(.016,.0235,.021),(.73,.79,.84))
  col=c.v('SCALE',col,c.math('MAXIMUM',c.attr(),.23),6)
  c.surface(col,.88,None,.89,.02)
 for m in [bark,tiles,metal,housemat,paper,wood,powder]:
  cs=m.diffuse_color[:3]
  c=Shade(m);col=cs
  if m in [bark,pine,powder]:
   col=c.v('SCALE',cs,c.math('MAXIMUM',c.attr(),.38),4)
  c.surface(col,.88 if m!=metal else .32,None,.68 if m!=powder else .95,.03 if m in [powder,pine,bark] else .19)
 c=Shade(glass);q=c.n('Emission',8);c.set(q,0,(1,.42,.096));c.set(q,1,6.37);c.finish(q.outputs[0])
def lakelook():
 c=Shade(water);spec=[]
 for i,(size,vel,strength) in enumerate([(26,(.068,.34,0),.096),(10,(-.073,.19,0),.076),(4.4,(.086,.103,0),.043)]):
  d=c.n('VectorMath',-1,'Wind %d'%(i+1));d.operation='ADD';c.set(d,0,c.P)
  for f in [1,720]:
   d.inputs[1].default_value=tuple(-(f-1)/24*k for k in vel);d.inputs[1].keyframe_insert(data_path='default_value',frame=f)
  p=c.v('SCALE',d.outputs[0],1/size,0)
  v=c.image('Light_air.png',p);spec.append(c.v('SCALE',c.v('SUBTRACT',v,.5,2),strength,3))
 lin(c.T)
 uv=c.n('TexCoord',-1,'船头 | Wake frame');uv.object=boat
 p=c.v('MULTIPLY',c.v('ADD',uv.outputs['Object'],(54,16,0),0),(1/64,1/32,1),1)
 wave=c.image('Boat_wake.png',p,col=2);wave.node.extension='EXTEND'
 dv=c.v('SCALE',c.v('SUBTRACT',wave,.5,3),.64,4)
 norm=c.v('NORMALIZE',c.v('ADD',c.v('ADD',c.v('ADD',c.N,spec[0],4),c.v('ADD',spec[1],spec[2],4),5),dv,6),None,7)
 fr=c.n('Fresnel',8);c.set(fr,'IOR',1.333);c.set(fr,'Normal',norm)
 glossy=c.n('BsdfAnisotropic',9,'湖面 | Specular reflection');c.set(glossy,'Roughness',.0012);c.set(glossy,'Normal',norm)
 # integrated sediment return for optically deep water
 g=c.noise(c.P,.022,4);body=c.mix(g,(.024,.052,.058),(.054,.099,.113))
 wake=c.ramp(c.v('LENGTH',dv,None,5),.012,.143,6)
 body=c.mix(wake,body,(.645,.64,.63),7)
 attenuation=c.math('SUBTRACT',1,fr.outputs[0],8)
 em=c.n('Emission',9);c.set(em,0,body);c.set(em,1,attenuation)
 c.set(glossy,0,c.v('SCALE',(.84,.89,.93),fr.outputs[0],8))
 mix=c.n('AddShader',10);c.set(mix,0,em.outputs[0]);c.set(mix,1,glossy.outputs[0])
 c.finish(mix.outputs[0])
def atmosphere():
 sun.energy=7.2;sun.angle=.039;sun.color=(1,.644,.374)
 light.rotation_euler=Vector((.958,.31,-.185)).to_track_quat('-Z','Y').to_euler()
 tree=w.node_tree
 sky=tree.nodes.new('ShaderNodeTexEnvironment');sky.image=bpy.data.images.load(str(root/'ref/qwantani_dawn_puresky.hdr'),check_existing=True)
 sky.location=(-710,0);sky.texture_mapping.rotation[2]=2.91
 bg=tree.nodes.get('Background');tree.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.62
 s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2;s.cycles.volume_bounces=0
 s.cycles.use_light_tree=True;w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=512
 # Warm directional dawn; keep an independent cool diffuse skylight
 sky.texture_mapping.rotation[2]=2.91
 n=tree.nodes.new('ShaderNodeLightPath');n.location=(-1100,-350)
 c=tree.nodes.new('ShaderNodeMixRGB');c.location=(-370,-150)
 c.inputs[2].default_value=(.455,.552,.819,1)
 tree.links.new(n.outputs['Is Diffuse Ray'],c.inputs[0]);tree.links.new(sky.outputs[0],c.inputs[1]);tree.links.new(c.outputs[0],bg.inputs[0])
 s.view_settings.look='AgX - Medium High Contrast'
 s.view_settings.exposure=.35
 s.cycles.blur_glossy=0.
 s.cycles.use_auto_tile=False
if not clay:
 atmosphere();materials();lakelook()
 if 'mist' in args:include('mist')

