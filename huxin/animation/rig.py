# SPDX-License-Identifier: GPL-3.0-or-later
"""A cloth-and-skeleton performance rig. The hem is shaped to sit, arm sections
are driven by a spatial two-link solution and weighted on an actual armature."""
from cast import *
from textile import brocade
ARMN=[-.228,-.176,-.102,-.04,0,.048,.13,.205,.27,.334,.406,.457,.49,.54,.593,.69,.79,.88,.95,.985,1.]
HIP=.922;SIT=.159;NECK=.669
def side(s):return '.L' if s>0 else '.R'
def bind(par,arm,bone,pt=(0,0,0)):
 par.parent=arm;par.parent_type='BONE';par.parent_bone=bone
 par.location=V(pt)-V((0,arm.data.bones[bone].length,0))
 return par
def armature(Ac):
 m=Ac.m;ar=D.armatures.new(m.name+' • 骨架');o=obj(m.name+' • 表演控制',ar,Ac.base)
 o.show_in_front=False;ar.display_type='STICK';bpy.context.view_layer.objects.active=o
 bpy.ops.object.mode_set(mode='EDIT')
 Ac.rest={}
 def joint(n,p,parent=None,length=.053):
  b=ar.edit_bones.new(n);b.head=p;b.tail=V(p)+V((0,length,0));b.roll=0
  if parent:b.parent=ar.edit_bones[parent]
  Ac.rest[n]=V(p)
 joint('Root',(0,0,HIP),length=.13);joint('Spine',(0,0,HIP),'Root',.12)
 joint('Neck',(0,0,HIP+NECK),'Spine')
 for s in (1,-1):
  for i,u in enumerate(ARMN):joint('Sleeve%02d'%i+side(s),(s*.197*m.w,-.60*u,HIP+.488),'Spine',.022)
  joint('Cuff'+side(s),(s*.197*m.w,-.56,HIP+.488),'Spine',.032)
  joint('Hand'+side(s),(s*.197*m.w,-.6,HIP+.488),'Spine',.084)
  joint('Foot'+side(s),(.121*s,-.015,.062),length=.14)
 bpy.ops.object.mode_set(mode='OBJECT')
 Ac.arm=o;Ac.last={}
def bone(Ac,name,t,point=None,q=None):
 b=Ac.arm.pose.bones[name]
 if point is not None:kf(b,'location',t,V(point)-Ac.rest[name]+(Ac.rest[b.parent.name] if b.parent else V((0,0,0))))
 if q is not None:
  r=Q(q) if len(q)==4 else Euler(rad(*q)).to_quaternion()
  if Ac.last.get(name) is not None and r.dot(Ac.last[name])<0:r.negate()
  b.rotation_mode='QUATERNION';kf(b,'rotation_quaternion',t,r);Ac.last[name]=r
def sleeve(Ac,sig):
 m=Ac.m;k=m.id
 y0=HIP+.488;X=.197*m.w*sig
 # Woven sleeves with an open dark lining at the wrist and several raised borders
 N=40;rl=[];idx=[];mi=[]
 U=[-.228,-.176,-.102,-.04,0,.048,.13,.205,.27,.334,.406,.457,.49,.54,.593,.69,.79,.88,.93,.95,.97,.978,.982,.991,1.,1.,.998,.968,.942,.918,.90]
 for i,t in enumerate(U):
  w=np.interp(t,[-.228,-.14,0,.06,.24,.45,.68,.96,1],[.069,.079,.086,.087,.095,.087,.092,.089,.086])
  f=.035*ease(t/.39)
  if k in ('zhou','tong'):w*=.87;f*=.38
  if k=='ke':w*=1.07
  if t<.048:w+=.003
  if i>=25:w-=.018;f*=.78
  row=[]
  for j in range(N):
   a=tau*j/N
   dr=.005*sin(6*a+t*4.7)+.0042*cos(9*a-t*6.6)+.0126*sin(t*31+cos(a)*3.36)*sin(pi*t)**2+.0027*sin(12*a+t*6.1)+.009*cos(63*t+sin(3*a))*exp(-25*(t-.39)**2)+.0026*sin(77*t-3*a)*sin(pi*t)**2
   z=(w+dr+f)*(-cos(a))-f-.002+.0039*sin(t*13+a*2)
   x=(w+dr+.004*ease((.14-t)/.17))*sin(a)
   row.append((X+x,-.60*t-.007*sin(a+.7)*t,.488+HIP+z))
  rl.extend(row)
  q=min(len(ARMN)-2,max(0,int(np.searchsorted(ARMN,t))-1));alpha=sat((t-ARMN[q])/(ARMN[q+1]-ARMN[q]))
  idx.extend([[(q,1-alpha),(q+1,alpha)]]*N)
  if i<len(U)-1:mi.extend(([0 if i<17 else 4 if i==17 else 2 if i in (20,21) else 1 if i<28 else 3])*N)
 uv=[(j*12/N,float(i-17)) for row in range(len(U)-1) for l in range(N) for j,i in [(l,row),(l+1,row),(l+1,row+1),(l,row+1)]]
 o=mesh('袍袖 • '+side(sig),rl,grid(N,len(U),flip=False),[m.base,m.dark,m.trim,m.lining,brocade(Ac)],Ac.arm,smooth=True,indices=mi,uv=uv)
 # Armature object and garment share the same local coordinate system.
 groups=[o.vertex_groups.new(name='Sleeve%02d'%i+side(sig)) for i,u in enumerate(ARMN)]
 for a,wt in enumerate(idx):
  for ix,v in wt:
   if v>1.e-5:groups[ix].add([a],v,'REPLACE')
 mod=o.modifiers.new('随骨褶皱','ARMATURE');mod.object=Ac.arm;mod.use_deform_preserve_volume=True
 subdiv(o,1)
def move_arm(Ac,sig,t,wrist,rotation=(0,0,0),curl=.22,grip=0.,spread=0.,tuck=0.):
 # All coordinates are measured from the waist in torso space.
 hand=Ac.hands[sig]
 S=V((sig*Ac.m.w*.174,0,.466));W=V(wrist)
 v=W-S;d=v.length;u=v.normalized()
 # elbow pole below/outside the torso
 pole=V((sig*(.48+spread+.37*ease((W.z-.36)/.22)),.075,-1))
 pole=(pole-u*pole.dot(u)).normalized()
 upper=.294;lower=.267
 along=(d*d+upper*upper-lower*lower)/(2*max(d,.03))
 E=S+u*along+pole*sqrt(max(.0005,upper*upper-along*along))
 def bezier(x):
  if x<=.153:
   a0=V((.060*sig*Ac.m.w,-.002,.466))
   a1=S+V((sig*.015,-.002,.004))
   a2=S.lerp(E,.153/.52)
   h=(x+.228)/.381
   return a0*(1-h)**2+a1*(2*h*(1-h))+a2*h*h
  if x<.31:return S.lerp(E,x/.52)
  if x>.71:return E.lerp(W,(x-.52)/.48)
  f=(x-.31)/.40
  return S.lerp(E,.31/.52)*(1-f)**2+2*(1-f)*f*E+W.lerp(E,.29/.48)*f*f
 for i,x in enumerate(ARMN):
  x=x-ease((x-.52)/.48)*(.033+.125*ease((W.z-.33)/.213))
  a=bezier(x)+V((-sig*.073,-.004,.021))*tuck*ease((x-.785)/.18)
  tangent=(bezier(x+.005)-bezier(x-.005)).normalized()
  u=tuck*ease((x-.665)/.284)
  if u>0:
   tangent=tangent.lerp(V((-sig,0,0)),u).normalized()
   a=a.lerp(V((sig*(.008*(1 if sig>0 else 0)+.64*(.966-x)),W.y-.019*sig,.277+(W.z-.262)*.64)),u)
  q=V((0,-1,0)).rotation_difference(tangent)
  bone(Ac,'Sleeve%02d'%i+side(sig),t,a,q)
  if i>13:
   shrink=1.+.147*tuck*ease((x-.63)/.24)-(.12+.16*ease((W.z-.315)/.23))*ease((x-.51)/.34)
   kf(Ac.arm.pose.bones['Sleeve%02d'%i+side(sig)],'scale',t,(shrink,1,shrink))
 bone(Ac,'Cuff'+side(sig),t,W,(W-E).to_track_quat('Z','Y'))
 bone(Ac,'Hand'+side(sig),t,W,rotation)
 sk=hand.data.shape_keys.key_blocks
 kf(sk['curl'],'value',t,curl);kf(sk['grip'],'value',t,grip)
def pose(s,t,sit=0,spine=(0,0,0),dz=0,stride=0,lift=0):
 bone(s,'Root',t,(0,0,lerp(HIP,SIT,sit)+dz))
 bone(s,'Spine',t,q=spine)
 for block in s.folds:kf(block,'value',t,sit)
 for code,var in [('stride',stride/.185),('rise',lift/.14),('stair',0.)]:
  if hasattr(s,code):kf(getattr(s,code),'value',t,(1-sit)*max(-1,min(1,var)))
 for sig in (-1,1):
  p=(sig*(.117-.031*sit),-.014+stride*sig+.077*sit,.049+max(lift*sig,0)-.001*sit)
  bone(s,'Foot'+side(sig),t,p,(-lift*sig*80,0,(-6+155*sit)*sig))
def look(s,t,pitch=0,yaw=0,tilt=0,eyes=(0,0)):
 bone(s,'Neck',t,q=(pitch,tilt,yaw))
 for eye in s.head.eyes:kf(eye,'rotation_euler',t,rad(eyes[0],0,eyes[1]))
def locate(s,t,pt,yaw=0):
 kf(s.base,'location',t,pt);kf(s.base,'rotation_euler',t,rad(0,0,yaw))
def rest(s,t,style='sit',offset=0,sideonly=0):
 for sig in (-1,1):
  if sideonly and sig!=sideonly:continue
  if style=='sit':move_arm(s,sig,t,(sig*(.164+offset),-.252,.204+.013*sig),(14,-sig*71,-sig*23),.555)
  if style in ('cold','rubbing'):move_arm(s,sig,t,(sig*.089,-.277+sig*.031,.261+sig*.005+offset),(3,sig*11,-sig*88),.12,.34 if sig<0 else .777,.08,1. if style=='cold' else .625)
  if style=='kneel':move_arm(s,sig,t,(sig*.217,-.306,.184+offset),(24,sig*54,-sig*18),.26)
  if style=='stand':move_arm(s,sig,t,(sig*(.263+offset),-.101,.015),(71,sig*6,-sig*15),.23)
  if style=='salute':move_arm(s,sig,t,(sig*.094,-.304,.428+sig*.008+offset),(-16,sig*5,-sig*79),.12 if sig==1 else 0,.0 if sig==1 else .96,.32)
def shoes(s):
 for sig in (-1,1):
  p=bind(pivot('履'+side(sig)),s.arm,'Foot'+side(sig))
  ring('履底',[(-.049,.056,.133,0,-.051),(-.046,.058,.14,0,-.052),(-.031,.057,.14,0,-.052),(-.029,.056,.135,0,-.051)],s.m.trim,p,n=36,sub=1)
  ring('皂履',[(-.037,.057,.139,0,-.052),(-.014,.061,.143,0,-.054),(.008,.058,.142,0,-.053),(.032,.056,.123,0,-.045),(.059,.054,.092,0,-.009),(.15,.052,.061)],s.m.black,p,n=32,sub=2)
  gaiter=ring('腿布',[(.059,.057,.058),(.066,.058,.056),(.133,.054,.065,0,.009),(.307,.067,.081,0,-.014),(.462,.078,.091,0,-.034)],s.m.dark,p,n=24,sub=1)
  v=np.array([a.co for a in gaiter.data.vertices])
  seated=v.copy();seated[:,2]=.055+.084*(v[:,2]-.055);seated[:,1]=v[:,1]*.713
  s.folds.append(shape(gaiter,'跪坐 • 卷起',seated,False))
def skirt(s):
 m=s.m;N=80
 standing=[(-.85,.307,.30),(-.846,.309,.30),(-.825,.31,.299),(-.820,.31,.299),(-.786,.303,.292),(-.769,.302,.29),(-.72,.299,.287),(-.63,.288,.267),(-.52,.267,.241),(-.36,.227,.205),(-.16,.201,.177),(.02,.18,.159),(.145,.161,.145),(.207,.153,.146)]
 sitting=[(-.153,.369,.288),(-.151,.37,.292),(-.148,.375,.295),(-.144,.38,.3),(-.141,.389,.308),(-.137,.391,.309),(-.124,.378,.302),(-.084,.346,.30),(.001,.339,.281),(.066,.308,.25),(.094,.278,.206),(.079,.21,.175),(.108,.174,.156),(.16,.15,.143)]
 def arr(p,sit):
  vv=[]
  for i,(z,w,r) in enumerate(p):
   for j in range(N):
    a=tau*j/N;v=i/len(p)
    dr=(.012*sin(a*12+v*1.4)+.007*cos(a*19-v*2.2)+.013*sin(a*7-v*1.7))*(1.06-v)+.0025*sin(a*26-v*5)+.003*sin(v*14)
    dz=(.009*sin(a*4)+.005*sin(a*7))*(1-v)*(.25 if sit else 1)
    if sit:
     knees=(.7-cos(2.4*(a if a<pi else a-tau))) if cos(a)>.01 else .45
     dz+=(.057*knees+.007*sin(7*a)+.008*sin(a*9+v*28))*sin(pi*v)**2
     dr+=(.014*sin(a*11+v*9)+.013*cos(a*7-v*8)+.018*sin(v*32+4*sin(a*3)))*sin(pi*v)**1.4
    vv.append((sin(a)*(w*m.w+dr),-cos(a)*(r+dr)-(.097*(1-ease((v-.54)*2.3)) if sit else .02*(1-v)),z+dz))
  return np.array(vv)
 v=arr(standing,False);seated=arr(sitting,True)
 v[:,2]+=.030*np.clip((-v[:,2]-.344)/.5,0,1)**1.27
 ind=[(2 if i==2 else 1 if i<5 else 0) for i in range(len(standing)-1) for j in range(N)]
 o=mesh(m.name+' • 下裳',v,grid(N,len(standing)),[m.base,m.dark,m.trim],s.hip,smooth=True,indices=ind)
 s.folds.append(shape(o,'跽坐',seated,False))
 x,y,z=v.T;bottom=np.clip((-z-.127)/.69,0,1)**1.87;lr=np.tanh(x/.117)
 s.stride=shape(o,'行步 • 振裾',np.stack([.029*bottom*np.sin(12*y),bottom*lr*.119,lr*np.sin(y*9.)*bottom*.023],axis=1))
 s.rise=shape(o,'登阶 • 提裾',np.stack([-.017*bottom,np.zeros_like(y),bottom*lr*.051],axis=1))
 fold=.104+.098*np.clip(.5-y/.51,0,1)**2
 # Raised front and side gussets clear the next tread and expose the planted shoe.
 s.stair=shape(o,'上阶 • 拂雪',np.stack([-.039*bottom*lr,.046*bottom*(y<0),bottom*fold],axis=1))
 s.stride.slider_min=-1;s.rise.slider_min=-1
 subdiv(o,1);solid(o,.005)

def torso(s):
 m=s.m;k=m.id;par=s.chest
 prof=[(-.033,.171,.145),(.095,.181,.154),(.132,.168,.141),(.169,.154,.132),(.21,.171,.15),(.27,.186,.15),(.36,.205,.154),(.445,.206,.15),(.494,.214,.135),(.529,.188,.121),(.557,.148,.107),(.578,.104,.09),(.606,.078,.081)]
 def fold(v,a,i):
  e=.0033*cos(16*a+i*.47)+.005*sin(7*a-i*.26)+.0047*sin(11*a+i*.49)+.003*cos(i*2.7+4*a)
  return (m.w*v.x+e*sin(a),v.y-e*cos(a),v.z+.0055*sin(4*a+i*.33)+.003*sin(6*a))
 ring('衣 • 右衽',prof,m.base,par,n=72,sub=2,jit=fold)
 # standing collar inside cross-collar, front of robe faces local -Y
 ring('领 • 衬心',[(.438,.105,.093),(.548,.086,.079),(.575,.074,.072,0,.003),(.59,.071,.067,0,.006),(.599,.067,.065,0,.007)],m.dark,par,n=44,sub=1)
 ring('领圈 • 棉织',[(.547,.108,.094,0,.009),(.557,.109,.101,0,.010),(.58,.097,.093,0,.011),(.594,.091,.085,0,.012),(.599,.085,.082,0,.012)],m.dark,par,n=48,sub=1,jit=lambda v,a,i:(v.x,v.y,v.z-.121*max(cos(a),0)+.002*sin(5*a)))
 def front(z,x):
  zz,xx,yy=np.array(prof).T
  w=np.interp(z,zz,xx)*m.w
  return -np.interp(z,zz,yy)*sqrt(max(.02,1.-(x/w)**2))
 for sign in (-1,1):
  short=sign==-1;rows=[];bands=[0,.09,.17,.21,.25,.30,.67,.78,.82,.90,1.]
  for v in np.linspace(0,1,27):
   f=v*(.49 if short else 1)
   x=sign*(.082-.244*f**1.18)
   z=.594-.445*f
   row=[]
   for d in bands:
    xx=(x+sign*.068*(d-.5))*m.w;zz=z-.042*(d-.5)
    y=front(zz,xx)-(.013 if short else .021)-.0043*sin(d*pi)-.0024*sin(7*d)-.0021*sin(f*14+.74*d)
    if zz>.51:y=min(y,-(.135-max(0,zz-.512)*.52)*sqrt(max(.18,1-(xx/.128)**2))-.011)
    y+=ease((v-.91)/.1)*(.028 if short else .014)+.026*ease((zz-.574)/.033)
    row.append((xx,y,zz))
   rows.append(row)
  faces=grid(len(bands),len(rows),False,flip=sign>0)
  ob=mesh('交领 • 外' if not short else '交领 • 内',sum(rows,[]),faces,[m.lining,m.trim,m.dark,m.base],par,smooth=True,indices=[0 if u<2 else 1 if u in (2,7) else 2 if u<8 else 3 for _ in range(len(rows)-1) for u in range(len(bands)-1)])
  subdiv(ob,1);solid(ob,.006)
 ring('绦带 • 束腰',[(.116,.18*m.w,.159),(.124,.186*m.w,.166),(.156,.183*m.w,.162),(.19,.179*m.w,.159),(.196,.175*m.w,.155)],m.dark,par,n=56,sub=1)
 for i in range(3):
  cord('束绦',[(.182*m.w*sin(a),-.164*cos(a),.139+.012*i+.014*sin(a*2+i*.52)) for a in np.linspace(0,tau,62,endpoint=False)],.0031,m.tape if i!=1 else m.fur,par,2,True)
 center=V((-.070*m.w,-.167,.153))
 for j in [-1,1]:
  ell('结',center+V((j*.011,-.006,.005)),(.027,.011,.013),m.dark,par,rot=rad(0,j*33,-20))
  tag=center+V((.023*j,-.046,-.164+.026*j))
  cord('绦', [center,center+V((j*.022,-.017,-.038)),(tag.x,-.193,.064),tag],.0045,m.dark,par)
  ell('穗',tag,(.009,.009,.027),m.dark,par)
  if k in ('ke','yu','jin'):
   tor('佩玉',tag+V((0,-.004,.019)),.016,.0042,(m.jade if k!='ke' else m.gilt),par,rot=rad(90,0,0),n=22)
 if k in ('yu','zhou','ke'):cape(s)
def cape(s):
 m=s.m;par=s.chest;k=m.id;rich=k=='yu'
 # Short shoulder cape hangs open. Front fur is actual strands with a compressed core.
 rows=[];N=72
 for j,(z,w,depth,openangle) in enumerate([(.002,.286,.201,1.56),(.018,.281,.201,1.56),(.143,.253,.187,1.46),(.299,.261,.181,1.3),(.403,.281,.175,1.1),(.467,.267,.155,1.49),(.521,.252,.144,1.24),(.56,.201,.129,.94),(.582,.164,.124,.57),(.595,.093,.101,.62)]):
  row=[]
  for i in range(N):
   a=lerp(openangle,tau-openangle,i/(N-1))
   dr=(.008*sin(a*9-j*.26)+.006*cos(a*7+j*.41))*(1-j*.069)
   dz=.01*sin(a*4+.4*j)
   row.append((sin(a)*((w+dr)*m.w),-cos(a)*(depth+dr),z+dz))
  rows.append(row)
 if k!='ke':
  for j in [6,7,8,9]:
   for i in range(N):
    x,y,z=rows[j][i];rows[j][i]=(x,y+(max(0,.03*(j-5)) if y<0 else 0)*.50,z-.025)
  ob=surf('肩衣 • 覆背',rows,m.base if rich else m.fur,par,cycle=False,sub=2);solid(ob,.014)
  for j in [0,-1]:cord('滚缘',[q[j] for q in rows],.0052,m.dark,par,3)
 # Curved sheepskin collar, thicker at neck
 def profile(u):
  a=-2.43+4.86*u
  f=abs(a)/2.43
  return V((.169*m.w*sin(a),.159*cos(a)-.024*f,.6-.195*f**3+.004*sin(6*a)))
 if k=='ke':return
 if not rich:
  from detail import winter_wrap
  winter_wrap(s)
  return
 def furpt(u,a,d):
  tangent=norm(profile(u+.004)-profile(u-.004));b=tangent.cross(V((0,0,1))).normalized();up=b.cross(tangent)
  return profile(u)+(cos(a)*b+sin(a)*up)*d
 def radius(u):return .051+.019*sin(u*pi)**.65-.03*max(0,1-min(u,1-u)*25)
 surf('毳衣 • 毛领芯',[[furpt(u,a,radius(u)+.0023*sin(15*a+u*19)+.002*sin(u*41+2*a)) for a in np.linspace(0,tau,32,endpoint=False)] for u in np.linspace(0,1,84)],m.fur,par,caps=True,sub=1)
 r=rng('fur')
 for c,num in zip(('3c312b','534539','736353','a8977f'),(8360,9850,5670,1560)):
  paths=[]
  for i in range(num):
   u=r.random();a=r.random()*tau;v=r.uniform(.009,.024)
   rad0=radius(u);l=r.uniform(.007,.019);dt=r.uniform(-.2,.18)
   paths.append([(*furpt(u+t*v*(1 if u>.5 else -1),a+dt*t,rad0-.003+l*t+.0011*sin(t*pi)),(1.3-t*1.24)*.83) for t in (0,.42,.82,1)])
  ob=strands('毳 • 霜毫',paths,.00042,newmat('毛 • '+c,c,.7,sheen=.22),par,0,res=0)
  ob.display_type='BOUNDS'
 tag=(0,-.187,.41)
 for sig in (-1,1):cord('披肩系绳',[(.123*sig,-.144,.431),(.064*sig,-.183,.393),tag],.005,m.fur,par)
 tor('搭扣',tag,.015,.003,m.gilt,par,rot=rad(90,0,0))
def actor(k,collection=None):
 m=outfit(k);co=group('演员  |  '+m.name,collection)
 s=NS(key=k,m=m,base=pivot(m.name+' • 走位'),hands={},folds=[],co=co)
 s.base.scale=(m.h,)*3;armature(s)
 s.hip=bind(pivot('座 • '+m.name),s.arm,'Root')
 s.chest=bind(pivot('躯干 • '+m.name),s.arm,'Spine')
 s.head=newhead(k,None,cost=m);bind(s.head.root,s.arm,'Neck')
 if k=='tong':s.head.root.scale=(1.055,)*3
 torso(s);skirt(s);shoes(s)
 for sig,sd in [(-1,'R'),(1,'L')]:
  mesh0=s.head.d['hand'+sd];v=mesh0['v']
  tail=np.clip((v[:,1]-.002)/.057,0,1)
  v[:,1]-=np.maximum(0,v[:,1]-.003)*.891
  v[:,0]*=1.-.307*tail;v[:,2]*=1.-.307*tail
  hand=part(mesh0,s.head.skin,'手 • '+sd,None)
  bind(hand,s.arm,'Hand.'+sd);s.hands[sig]=hand
  sleeve(s,sig)
  # inner sleeve around wrist
  from detail import wrist
  inner=wrist(s,sig)
  bind(inner,s.arm,'Cuff.'+sd)
 pose(s,0);look(s,0);rest(s,0,'stand')
 return s


def fitgrip(s,sig):
 """Shape the fingers around the exterior profile while preserving skin thickness."""
 data=s.head.d['hand'+side(sig)[1:]]
 v=data['v'];span=s.m.h;rad0=.055
 x=v[:,0]*sig*span;y=-v[:,1]*span;z=v[:,2]*span
 b=np.clip((y-.024)/.043,0,1);k=b*b*(3-2*b)
 thumb=(z>.027-.145*(.094-y))&(x<-.009)&(y<.107)
 # The tip naturally curves inward. Offset that flex before wrapping around the bowl.
 h=z-.006-.006*(y-.08)+.003*np.clip((-z-.028)/.015,0,1)
 radius=np.interp(h,[-.065,-.045,-.032,-.021,.002,.032,.05],[.042,.042,.044,.048,.053,.057,.058])
 lower=np.clip((-z-.008)/.032,0.,1.)
 R0=radius+.0095+x+np.clip((y-.098+.016*lower)*(.348+.080*lower),0,.032)
 ang=(.086-y)*13.94
 xx=R0*np.cos(ang);yy=R0*np.sin(ang)
 rr=np.sqrt(xx**2+yy**2);xx=np.maximum(.0045,rr*np.cos(ang));yy=rr*np.sin(ang)
 q=np.stack([xx,yy,h],1)
 q[thumb,0]=np.maximum(.004,(.068+x[thumb])*.86)
 q[thumb,1]=.083-.243*y[thumb]+.184*(z[thumb]-.045)
 q[thumb,2]=z[thumb]*.68-.0095-.13*y[thumb]
 # contact with near rim
 off=np.array((.072,.09,-.006))
 q=(q-off)*k[:,None]+(v*span*[sig,1,1])*(1-k[:,None])
 q[:,0]*=sig
 # relax the transition of the thumb web
 f=data['f'];edges=np.array([(i,j) for row in f for i,j in zip(row,row[1:]+row[:1])]);i,j=edges.T
 for _ in range(4):
  weight=np.bincount(i,minlength=len(v))[:,None];u=np.zeros_like(v);np.add.at(u,i,q[j]);q=(q*9+u)/(9+weight)
 grip=q+np.array([.072*sig,.09,-.006])
 radius=np.interp(grip[:,2],[-.065,-.045,-.032,-.021,.002,.032,.05],[.041,.041,.042,.0475,.053,.0575,.0592])
 rr=np.maximum(.0001,np.linalg.norm(grip[:,:2],axis=1))
 excess=np.maximum(0.,radius-rr)
 q[:,:2]+=excess[:,None]*grip[:,:2]/rr[:,None]
 hand=s.hands[sig];shape(hand,'bowl',q/span,False)
def hold(s,t,center,tilt=0,amount=1.,release=.0,turn=0,only=None):
 # Cup frame follows the same target as the hands. Its top tilts towards +Y when drinking.
 q=Euler(rad(-tilt,0,turn)).to_quaternion()
 for sig in (-1,1):
  if only is not None and sig!=only:continue
  hand=s.hands[sig]
  if not hand.data.shape_keys.key_blocks.get('bowl'):fitgrip(s,sig)
  kf(hand.data.shape_keys.key_blocks['bowl'],'value',t,amount)
  wr=V(center)+q@V((sig*(.072+release),.09,-.006))/s.m.h
  move_arm(s,sig,t,wr,q,.15*(1.-amount),0,.13)
def blinking(s,begin,end,seed):
 r=rng(seed);t=begin+1.1
 while t<end:
  for u,v in [(-.103,0.),(-.024,.96),(.027,.98),(.15,0)]:morph(s.head,'blink',t+u,v)
  t+=r.uniform(2.91,5.74)

