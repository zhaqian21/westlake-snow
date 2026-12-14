# SPDX-License-Identifier: GPL-3.0-or-later
group('08  |  雪林   •   Winter botany')
canopy=base('积雪 | Branch tips',(.48,.51,.54))
def branch(B,ps,rs,mt=bark,n=5,winter=True,tint=1):
 p0=Vector(ps[0]);p1=Vector(ps[-1]);d=(p1-p0).normalized()
 u=d.cross(Vector((0,0,1))).normalized() if abs(d.z)<.999 else Vector((0,1,0));v=u.cross(d)
 vs=[];fs=[]
 for j,(pt,rad) in enumerate(zip(ps,rs)):
  for i in range(n):
   a=2*pi*i/n
   vs.append(tuple(Vector(pt)+rad*(cos(a)*u+sin(a)*v)))
   if j>0:
    k=(j-1)*n;i2=(i+1)%n;fs.append((k+i,k+n+i,k+n+i2,k+i2))
 B.add(vs,fs,mt,tint)
 if winter and abs(d.z)<.96:
  v0=[];f0=[]
  for j,(p0,r) in enumerate(zip(ps,rs)):
   rr=r+.024
   v0.extend([tuple(Vector(p0)+r*.55*v+u*rr),tuple(Vector(p0)+(rr+.03)*v),tuple(Vector(p0)+r*.47*v-u*rr)])
   if j:
    k=(j-1)*3;f0.extend([(k,k+3,k+4,k+1),(k+1,k+4,k+5,k+2)])
  B.add(v0,f0,powder,tint)
def tuft(B,center,size,n,mat=pine,snowiness=.8,scatter=.24):
 px,py,pz=center;rx,ry,rz=size
 angles=[i*2*pi/n+R(-.26,.26) for i in range(n)];vals=[R(1-scatter,1+scatter) for i in range(n)]
 bottom=[(px+rx*cos(a)*k,py+ry*sin(a)*k,pz+R(-.68,.1)*rz) for a,k in zip(angles,vals)]
 top=[(px+.65*rx*cos(a)*k,py+.65*ry*sin(a)*k,pz+R(.20,.89)*rz) for a,k in zip(angles,vals)]
 v=bottom+top+[(px,py,pz-rz*.68),(px,py,pz+rz)]
 lo=[((i+1)%n,i,2*n) for i in range(n)]
 f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
 B.add(v,lo+f,mat,R(.51,1.15))
 ff=[(i,(i+1)%n,len(top)) for i in range(n)]
 B.add(top+[v[-1]],ff,canopy if rng.random()<snowiness else mat,R(.42,1.31))
def tree(kind,no):
 B=Batch()
 if kind=='near':
  axis=Vector((R(-.92,.92),R(-.62,.62),R(3,5)))
  branch(B,[(0,0,-2),(0,.12,.9),axis],[.39,.31,.21],bark,5,False)
  for j in range(16):
   a=2.4*j;d=R(1.15,3.77)
   v=Vector((d*cos(a),d*sin(a),R(3.9,7.5)-d*.63))
   elbow=axis+v*.51+Vector((R(-.52,.52),R(-.52,.52),.15))
   branch(B,[axis,elbow,axis+v],[.145,.089,.029],bark,4,False)
   for b in range(20):
    angle=R(-pi,pi);dist=R(.6,2.34)
    q=axis+v*R(.62,1.12)+Vector((dist*cos(angle),dist*sin(angle),R(-.92,1.2)))
    r=R(.28,.82)
    branch(B,[elbow if b%3==1 else axis+v*.74,q],[.045,.013],bark,3,b%3==1,.74)
    tuft(B,q,(r*1.16,r,r*R(.56,1.32)),7,pine,.92,.56)
 if kind=='far':
  for j in range(21):
   a=j*2.4;d=3.4*j/20
   end=(cos(a)*d,sin(a)*d,8.2-.68*d+R(-1,1))
   tuft(B,end,(R(.68,1.79),R(.9,1.86),R(.86,2.5)),5,pine,R(.7,1),.52)
   branch(B,[(.2,.15,4.7),end],[.086,.022],bark,3,False)
  branch(B,[(0,0,-3),(.2,.15,6)],[.47,.18],bark,5,False)
 if kind=='fir':
  h=R(10,15)
  branch(B,[(0,0,-2),(.11,-.1,h*.45),(.4,0,h)],[.32,.17,.036],bark,7,False)
  for i in range(51):
   k=i/51.;z=h*(.18+.8*k);l=R(2.8,4.8)*(1-k)**.63
   a=i*2.4+R(-.25,.25);dx,dy=cos(a),sin(a)
   c0=(.32*k,0,z);end=(dx*l+.32*k,dy*l,z+R(-1.22,.18)*(1-k))
   branch(B,[c0,end],[.091,.024],bark,4,False)
   for j in range(5):
    u=R(.32,.98);r=l*R(.21,.40)+.2
    q=(.32*k+dx*l*u+R(-.27,.27),dy*l*u+R(-.37,.37),z+(end[2]-z)*u+R(-.2,.2))
    tuft(B,q,(r,r*.82,.62*r),7,pine,.91,.46)
    branch(B,[c0,q],[.034,.011],bark,3,False)
 if kind in ['willow','ash']:
  willow=kind=='willow'
  axis=Vector((R(-.85,.85),R(-.65,.65),R(2.45,3.55)))
  branch(B,[(0,0,-1.19),(-.06,.15,.32),axis*.5+Vector((R(-.22,.22),R(-.2,.2),0)),axis],[.46,.37,.28,.246],bark,9)
  def split(st,d,r,level):
   end=st+d
   mid=st+d*R(.41,.61)+Vector((R(-.16,.16),R(-.16,.16),R(-.13,.24)))
   branch(B,[st,mid,end],[r,r*.78,r*.53],bark,5 if level>1 else 3,True,R(.61,1.11))
   if level:
    for j in range(3 if level!=2 else 4):
     ang=R(-pi,pi);diff=Vector((cos(ang),sin(ang),R(-.54 if willow else -.15,.67)))
     d2=d*R(.49,.7)+diff*R(.43,.76)*d.length
     d2.normalize();d2*=d.length*R(.58,.87)
     split(end if j!=1 else mid,d2,r*.574,level-1)
   elif willow:
    for j in range(4):
     q=mid.lerp(end,R(.18,1));l=R(.9,4.6);dx=R(-.35,.34);dy=R(-.3,.28)
     pp=[q+Vector((dx*t+.13*sin(t*pi),dy*t,-l*t)) for t in (0,.26,.65,1)]
     branch(B,pp,[.016,.019,.014,.004],rng.choice([bark,bark,powder]),3,False,R(.69,1.24))
   else:
    for j in range(4):
     q=mid.lerp(end,R(0,1));a=R(0,6.28);tip=q+Vector((cos(a)*.59,sin(a)*.64,R(.12,1.1)))
     branch(B,[q,tip],[.019,.005],powder if rng.random()<.553 else bark,3,False,R(.57,1.12))
     for k in range(2):
      node=q.lerp(tip,R(.27,.71));a2=R(-pi,pi)
      branch(B,[node,node+Vector((.41*cos(a2),.44*sin(a2),R(.11,.53)))],[.012,.003],powder if rng.random()<.71 else bark,3,False,R(.62,1.05))
  for i in range(8):
   a=2.4*i;d=R(1.3,2.92)
   split(axis*.91,Vector((cos(a)*d,sin(a)*d,R(1.13,3.94))),.161,3)
 return B.finish(kind+' • %02d'%no,sm=True)
def forest(name,src,pts,mi=.67,ma=1.42):
 host=mesh(name,np.asarray(pts).tolist(),[])
 mod=host.modifiers.new('Scatter • '+name,'NODES')
 nt=bpy.data.node_groups.new('林相 • '+name,'GeometryNodeTree')
 for label,ty,io in [('Geometry','Geometry','INPUT'),('Seed','Int','INPUT'),('Minimum','Float','INPUT'),('Maximum','Float','INPUT'),('Geometry','Geometry','OUTPUT')]:
  q=nt.interface.new_socket(name=label,in_out=io,socket_type='NodeSocket'+ty)
  if ty!='Geometry':
   q.default_value={'Seed':318,'Minimum':mi,'Maximum':ma}[label];q.min_value=0;q.max_value=10000 if ty=='Int' else 4
 def nd(ty,x,y,label):
  o=nt.nodes.new(ty);o.location=(x,y);o.label=label;return o
 link=nt.links.new
 gi=nd('NodeGroupInput',-780,150,'林带位置');go=nd('NodeGroupOutput',340,150,'保留实例')
 ci=nd('GeometryNodeCollectionInfo',-490,-28,'物种');ci.inputs['Collection'].default_value=src;ci.inputs['Separate Children'].default_value=True;ci.inputs['Reset Children'].default_value=True
 sc=nd('FunctionNodeRandomValue',-443,-319,'树高');sc.data_type='FLOAT'
 link(gi.outputs['Minimum'],sc.inputs[2]);link(gi.outputs['Maximum'],sc.inputs[3]);link(gi.outputs['Seed'],sc.inputs['Seed'])
 ro=nd('FunctionNodeRandomValue',-197,-256,'生长方向');ro.data_type='FLOAT_VECTOR'
 ro.inputs[0].default_value=(-.046,-.051,-pi);ro.inputs[1].default_value=(.05,.05,pi)
 ip=nd('GeometryNodeInstanceOnPoints',75,150,'按点铺植');ip.inputs['Pick Instance'].default_value=True
 link(gi.outputs[0],ip.inputs['Points']);link(ci.outputs[0],ip.inputs['Instance']);link(sc.outputs[1],ip.inputs['Scale']);link(ro.outputs[0],ip.inputs['Rotation']);link(ip.outputs[0],go.inputs[0])
 mod.node_group=nt
 print('GROVE',name,len(pts),flush=True)
def botany():
 global G
 sources={}
 for k,n in [('far',11),('near',8),('fir',5),('willow',4),('ash',4)]:
  gg,src=kit('树种 | '+k);sources[k]=src
  for i in range(n):tree(k,i)
  G=gg
 p=np.load('work/forest.npy');p[:,2]=sample_ground(p[:,0],p[:,1]);p=p[p[:,2]>.76]
 x,y,z=p.T;ds=np.hypot(x,y)
 u=npgen.random(len(x));flat=z<5
 good=(x<48)| (x>105)|(y>70)
 deep=(ds>960)
 mask=good&deep&(u<.225)
 forest('Grove',sources['far'],p[mask],.6,1.51)
 forest('宝石山 • 混交林',sources['near'],p[(u<.165)&(~deep)&good],.61,1.34)
 forest('山林 • 苍松',sources['fir'],p[(u>.975)&(ds<1170)&good],.51,1.24)
 forest('北岸 • 霜树',sources['ash'],p[(u>.897)&(u<.971)&(~deep)&good],.63,1.22)
 forest('北岸 • 垂柳',sources['willow'],p[(u>.835)&(u<.894)&flat&(ds<680)&good],.6,1.25)
 pos={k:[] for k in ['willow','ash','fir']}
 for x0,x1,left,right in [(-464,-75,2.7,0),(-843,-615,16,2.5)]:
  for side in (-1,1):
   for i,xx in enumerate(np.arange(x0,x1,8.2)):
    h=left+(right-left)*(xx-x0)/(x1-x0)
    k='willow' if i%2==0 else 'ash'
    pos[k].append([xx+R(-1.12,1.12),h+side*R(10.1,13.23),1.26])
    if rng.random()<.37:pos['fir' if rng.random()<.16 else 'ash'].append([xx+R(2.68,5.31),h+side*R(6.9,8.1),1.24])
 # Detailed deciduous fringe and lower plants clustered in front of the forest
 hills=[];scrub=[]
 shore=places['shore'][20:]
 for a,b in zip(shore,shore[1:]):
  d=math.dist(a,b)
  if d<3:continue
  l=(b[0]-a[0])/d;m=(b[1]-a[1])/d
  for j in np.arange(0,d,3):
   q=R(1.5,4.8)
   px=a[0]+l*j+m*q;py=a[1]+m*j-l*q
   if j%6==0 and rng.random()<.63:hills.append([px,py,1.2])
   if rng.random()<.87:
    for h in range(3):scrub.append([px+R(-.83,.83),py+R(-.88,.88),.82])
 forest('湖岸 | 细枝',sources['willow'],hills,.52,.98)
 for x0,x1,left,right in [(-465,-78,2.7,0),(-843,-615,16,2.5)]:
  for side in (-1,1):
   for x in np.arange(x0,x1,2.36):
    if rng.random()>.66+.24*cos(x*.17):continue
    h=left+(right-left)*(x-x0)/(x1-x0)
    scrub.append([x+R(-.69,.69),h+side*R(10,13.98),1.18])
 forest('树丛 | Low camellia',sources['near'],scrub,.081,.237)
 for k in pos:forest('白堤 | '+k,sources[k],pos[k],.62,1.13 if k!='fir' else .72)
botany()

