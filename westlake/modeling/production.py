# SPDX-License-Identifier: GPL-3.0-or-later
def base(name,c):
 return mt(name,c if not clay else (.53,.55,.57))
stone=base('砌石 • Varied ashlar',(.29,.228,.187))
seam=base('灰浆 • Damp lime',(.119,.108,.095))
trim=base('青石 • Granite',(.24,.235,.22))
snow=base('霁雪 • Fresh snow',(.87,.93,1.))
powder=base('枝头雪 • Crown',(.75,.83,.92))
pathmat=base('残雪 • Melt',(.48,.47,.46))
pine=base('松针 • Needles',(.026,.05,.047))
bark=base('树皮 • Bark',(.077,.043,.023))
tiles=base('瓦 • Slate',(.049,.055,.057))
wood=base('漆 • Lacquer',(.19,.048,.017))
hullmat=base('舟 • Cedar',(.13,.062,.024))
paper=base('窗 • Paper',(.55,.28,.08))
metal=base('铸铁 • Lanterns',(.018,.023,.025))
glass=base('灯 • Amber',(.83,.39,.12))
landmat=base('山 • Winter canopy',(.27,.286,.29))
housemat=base('墙 • Whitewash',(.74,.68,.56))
if clay:
 for m in (rock,dark,leaf):m.diffuse_color=(.51,.52,.54,1)
class Batch:
 def __init__(self):
  self.v=[];self.f=[];self.materials=[];self.ids=[];self.vals=[]
 def add(self,vs,fs,m,tint=1):
  off=len(self.v);self.v.extend(vs);self.f.extend([tuple(off+j for j in f) for f in fs])
  if m not in self.materials:self.materials.append(m)
  self.ids.extend([self.materials.index(m)]*len(fs));self.vals.extend([tint]*len(vs))
 def cube(self,p,dim,m,tint=1):
  x,y,z=p;dx,dy,dz=[v*.5 for v in dim]
  self.add([(x+i*dx,y+j*dy,z+k*dz) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,tint)
 def finish(self,name,b=0,sm=False,par=None):
  o=mesh(name,self.v,self.f,None,None,par,b,False,sm)
  for m in self.materials:o.data.materials.append(m)
  o.data.polygons.foreach_set('material_index',np.asarray(self.ids,'i'))
  a=o.data.attributes.new('Patina','FLOAT','POINT');a.data.foreach_set('value',np.asarray(self.vals,'f'))
  return o
def rail(name,pts,r,m,par=None,res=1):
 d=bpy.data.curves.new(name,'CURVE');d.dimensions='3D';d.resolution_u=3;d.bevel_depth=r;d.bevel_resolution=res;d.use_fill_caps=True
 o=link(bpy.data.objects.new(name,d),None,par);assign(o,m)
 for pts0 in pts:
  sp=d.splines.new('POLY');sp.points.add(len(pts0)-1)
  for p,t in zip(sp.points,pts0):p.co=(*t[:3],1);p.radius=t[3] if len(t)>3 else 1
 return o
def kit(name): 
 global G
 g=G;G=coll(name,linked=False)
 return g,G
def linear_loft(name,xs,fn,m,b=0):return loft(name,[[(x,y,z) for y,z in fn(x)] for x in xs],m,b=b)
def prism_xz(name,pts,y0,y1,m,b=0):
 return loft(name,[[(x,y,z) for x,z in pts] for y in [y0,y1]],m,b=b)
def build_arch():
 global G
 arch(0,0,61,seam,'Bridge')
 arch(-539,2.5,60,trim,'Jindai | 锦带桥')
 for sign in [-1,1]:
  y=sign*4.32;xs=np.linspace(-61,61,145)
  linear_loft('Parapet' if sign<0 else 'Parapet • North',xs,lambda x:[(y+sign*yy,deck(x)+dz) for yy,dz in [(-.44,-.06),( .12,-.06),(.12,.11),(.03,.13),(.01,.61),(-.36,.61),(-.37,.1),(-.44,.1)]],trim,.014)
  linear_loft('Coping | 压顶',xs,lambda x:[(y+sign*t,deck(x)+h) for t,h in [(-.42,.6),(.069,.6),(.069,.715),(-.42,.715)]],trim,.013)
  linear_loft('覆雪 • Cap',np.linspace(-61,61,720),lambda x:[(y+sign*(t+.012*sin(4.4*x)+.007*sin(17*x)),deck(x)+h+.014*sin(1.2*x)+.009*sin(9*x)+.006*sin(16*x)) for t,h in [(-.447,.678),(-.45,.773),(-.38,.829),(-.21,.865),(-.055,.854),(.076,.829),(.101,.77),(.073,.678)]],snow,0)
  for h in [-1,1]:
   lo,hi=sorted([3.055*h,61*h]);mid=(lo+hi)/2;length=hi-lo
   box('护脚 | Toe',(mid,y+.105*sign,.13),(length,.38,.47),trim,b=.024)
   box('融水线',(mid,y+.20*sign,.384),(length,.18,.05),snow,b=.014)
  # Straight outer reveal, individually keyed radial voussoirs
  xx=[(3.055*cos(t),.27+3.055*sin(t)) for t in np.linspace(0,pi,69)]+[(3.485*cos(t),.27+3.485*sin(t)) for t in np.linspace(pi,0,69)]
  ring=prism_xz('Arch • 环洞',xx,y-.025*sign,y+.088*sign,trim,.008)
  count=29;theta=pi/count
  o=prism_xz('Arch • Wedge',[(rad*cos(t),rad*sin(t)) for t,rad in [(0.001,3.04),(.001,3.48),(theta-.001,3.48),(theta-.001,3.04)]],-.046,.046,stone,.009)
  o.location=(0,y+.113*sign,.27)
  axis=empty('Arch • Sector axis',o.location);axis.rotation_euler.y=-theta
  a=o.modifiers.new('29 voussoirs','ARRAY');a.count=count;a.use_relative_offset=False;a.use_object_offset=True;a.offset_object=axis
  for h in (-1,1):
   box('拱脚 | Springer',(h*3.278,y+.095*sign,.17),(.465,.32,.32),trim,b=.015)
   box('Guard | Fender',(h*3.32,y+.385*sign,.115),(.73,.52,.51),seam,b=.025)
   box('Guard • Snow',(h*3.32,y+.385*sign,.38),(.715,.515,.052),snow,b=.018)
 # stones laid in irregular courses. profiles clipped to the voussoir ring and ramp
 batch=Batch()
 for side in [-1,1]:
  for row in range(11):
   z0=.32+row*.372;z1=z0+.362
   def half(z):return sqrt(max(0,3.49**2-(z-.27)**2))
   x=-61.05
   while x<61:
    end=min(x+R(.65,1.59),61)
    for hand in [-1,1]:
     lo=max(.0,min(x*hand,end*hand));hi=max(x*hand,end*hand)-.01
     if hi<=lo+.035 or hi<=half(z1)+.02 or deck(lo)<z0+.018:continue
     if deck(hi)<z0+.015:hi=61*max(0,1-(z0+.019-1.08)/3.27)**(1/1.42)
     if hi<=lo+.025:continue
     # clip the intrados to the true outer radius even in the course across the crown
     if hi<=half(z1-.018)+.018:continue
     lo=max(lo,half(z1-.018))
     lower=lambda t: max(z0,.27+sqrt(max(0.,3.484**2-t*t))) if t<3.484 else z0
     upper=lambda t:min(z1,deck(t)-.006)
     if min(upper(t)-lower(t) for t in (lo,hi))<.006:continue
     low=[(lo,lower(lo))]
     join=min(hi,half(z0))
     if join>lo+.05:
      a0=math.acos(min(1,lo/3.49));a1=math.acos(min(1,join/3.49))
      for a in np.linspace(a0,a1,10)[1:]:
       t=cos(a)*3.49
       if lo+.012<t<hi-.012 and t>low[-1][0]+.012:low.append((t,lower(t)))
     pts=low+[(hi,lower(hi)),(hi,upper(hi)),(lo,upper(lo))]
     nn=len(pts);ys=[4.30*side,(4.35+R(-.007,.014))*side]
     fs=[tuple(range(nn)),tuple(reversed(range(nn,2*nn)))]+[(i,i+nn,(i+1)%nn+nn,(i+1)%nn) for i in range(nn)]
     if hand*side<0:fs=[f[::-1] for f in fs]
     batch.add([(px*hand,y,pz) for y in ys for px,pz in pts],fs,stone,R(.63,1.43))
    x=end
 batch.finish('砌石 | Ashlar courses',.006)
 linear_loft('Bridge • Melt',np.linspace(-61,61,191),lambda x:[(y,deck(x)+z) for y,z in [(-4,-.025),(4,-.025),(4,.05),(-4,.05)]],pathmat)
def cause():
 for n,x0,x1,d0,d1 in [('Causeway',-479,-61,2.7,0),('孤山路',-867,-599,19,2.5)]:
  def emb(x):
   f=(x-x0)/(x1-x0)
   h=d0+(d1-d0)*f
   w=min(15.6,5.1+min(x-x0,x1-x)*1.18)
   if x0==-867:w=min(15.6,5.1+(x1-x)*1.18)
   return h,w
  xs=np.linspace(x0,x1,int((x1-x0)/2)+1)
  linear_loft(n,xs,lambda x:[(emb(x)[0]+k*emb(x)[1],z) for k,z in [(-1,-1),(1,-1),(1,1.1),(-1,1.1)]],trim,.06)
  linear_loft('白堤 • 雪岸',xs,lambda x:[(emb(x)[0]+k*emb(x)[1],z) for k,z in [(-1,1.088),(1,1.088),(1,1.22),(.85,1.31),(0,1.28),(-.85,1.31),(-1,1.22)]],snow,.03)
  linear_loft('堤面 | Path',xs,lambda x:[(emb(x)[0]+k,z) for k,z in [(-4.4,1.23),(4.4,1.23),(4.4,1.33),(-4.4,1.33)]],pathmat)
 for sig in [-1,1]:
  linear_loft('锦带桥 • Snow',np.linspace(-599,-479,81),lambda x:[(sig*4.12+2.5+j,deck(x+539,60)+k) for j,k in [(-.24,-.02),(.24,-.02),(.24,.85),(-.24,.85)]],snow)
 linear_loft('锦带桥 • Walk',np.linspace(-599,-479,81),lambda x:[(y+2.5,deck(x+539,60)+t) for y,t in [(-4,-.05),(4,-.05),(4,.06),(-4,.06)]],pathmat)
 box('北山街 • abutment',(68,0,.1),(14,12,2.02),trim,b=.08)
 box('水榭 • Platform',(74,14,.06),(20,17,2.19),trim,b=.08)
 box('水榭 • Snow',(74,14,1.21),(20,17,.13),snow,b=.05)
group('02  |  断桥   •   Broken Bridge')
build_arch()
group('03  |  白堤   •   Causeway')
cause()
group('04  |  宝石山   •   Copernicus DSM')
terrain=bank();terrain.data.materials[0]=landmat
for file in ['architecture','grove','decor','lake','look']:
 if (root/('src/'+file+'.py')).exists():include(file)
if not 'lake' in globals():box('Lake',(-1500,-800,-2.5),(9100,5200,5),water)
if mode=='wire':
 s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='FLAT';s.display.shading.color_type='SINGLE';s.display.shading.show_cavity=True
 for obj in s.objects:obj.show_wire=True;obj.show_all_edges=True

