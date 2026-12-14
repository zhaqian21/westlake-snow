# SPDX-License-Identifier: GPL-3.0-or-later
"""Hand contacts, working lines and cutaway action. The tow line is a morphing braided mesh."""
from performance import *
def working_line(boat,s,dock,first):
 use(boat.co)
 m=palette();root=boat.root
 sign=-1 if first else 1
 if first:
  post=V((-1.87,-.989,.661));t0=28.875
  key='木埠';cleat=V((-2.331,-.469,.556))
  frames=[(0,0,0,0,.00),(.24,0,0,0,.0),(.44,0,0,.007,.0),(.66,0,0,.136,0),(.88,.01,.018,.266,.0),(1.08,-.046,.208,.337,.31),(1.32,-.104,.397,.342,.72),(1.62,-.227,.543,.205,1.),(1.86,-.3,.584,-.13,1.),(2.19,-.245,.71,-.394,1.)]
  f1=20;f2=31.55
 else:
  post=V((-.81,1.116,.464));t0=153.4583
  key='石埠';cleat=V((-1.439,.625,.526))
  frames=[(0,0,0,0,0),(.33,0,0,0,0),(.48,0,0,.006,.0),(.64,-.002,0,.102,0),(.83,.006,-.021,.248,.0),(1.,-.043,-.21,.315,.28),(1.19,-.281,-.195,.418,.52),(1.38,-.593,-.224,.467,.88),(1.62,-.878,-.389,.292,1.),(1.86,-.898,-.526,.112,1.),(2.12,-.825,-.631,-.181,1.)]
  f1=89.15;f2=156.034
  w,z=shapeX(cleat.x)
  rod('缆桩 • 回舟',(-1.439,.625,.262),(-1.439,.625,.582),.031,m.wood,root,14,.003)
  tor('柱•箍',(-1.439,.625,.557),.032,.0044,m.bronze,root)
 r=.122 if first else .094
 holder=pivot('套缆 • '+key,root)
 path=[]
 for j in range(87):
  t=j/86;ang=t*tau
  path.append((sin(ang)*r,-sign*cos(ang)*r,.021*(t-.5)))
 cable('搓麻 • 绳套',path,.014,m.rope,holder,22)
 for i in range(4):
  tor('束索',(0,-sign*(r+i*.0074),.0),.021,.0049,m.rope,holder,rad(90,0,0),n=18,m=6)
 for i in range(2):tor('绕桩',cleat+V((0,0,.018*i)),.04,.0115,m.rope,root,n=22,m=8)
 def tube(p):
  # Bézier catenary with slack redistributed into a bight.
  d=(cleat-p);l=d.length
  u=norm(d);b=u.cross(V((0,0,1)))
  if b.length<.05:b=V((1,0,0))
  b.normalize();c=b.cross(u)
  result=[];slack=.044+max(0,.71-l)*.271
  for i in range(104):
   t=i/103
   center=p+t*d+V((-.068*sin(pi*t),.086*sign*sin(pi*t),-slack*sin(pi*t)))
   for strand in range(3):
    a=t*tau*13+strand*tau/3
    mid=center+(b*cos(a)+c*sin(a))*.0064
    for j in range(6):
     ang=j*tau/6
     result.append(mid+(b*cos(ang)+c*sin(ang))*.0072)
  return np.asarray(result)
 fcs=[]
 for i in range(103):
  for strand in range(3):
   a=18*i+strand*6
   for j in range(6):
    u=a+j;v=a+(j+1)%6;fcs.append((u,v,v+18,u+18))
 stk=[];body=s.chest
 for dt,dx,dy,dz,rise in frames:
  t=t0+dt
  sc.frame_set(ftime(t));bpy.context.view_layer.update()
  mat=body.matrix_world.inverted()@root.matrix_world
  fixed=(root.matrix_world.inverted()@(dock.root.matrix_world@post if first else A0+post))
  mid=post.lerp(fixed,1.-rise)+V((dx,dy,dz))
  rotation=Euler(rad(rise*sign*38,16*rise,sign*rise*27)).to_quaternion()
  kf(holder,'location',t,mid);kf(holder,'rotation_euler',t,rotation.to_euler())
  lead=mid+rotation@V((0,-sign*(r+.017),0))
  stk.append((t,tube(lead)))
  if (dt<.185 or dt>1.66):continue
  # The metacarpal heads contact the bound eye. Keep fingers curled as the loop lifts.
  sg=-1
  entry=1.-ease((dt-.222)/.21) if first else 1.-ease((dt-.30)/.16)
  leave=ease((dt-1.37)/.29)
  turn=180 if sign==1 else 0
  q=mat.to_quaternion()@rotation@Euler(rad(11+14*entry,82,turn)).to_quaternion()
  grip=lead+V((.006,-sign*(.035*entry+.091*leave),.068*entry+.087*leave))
  wrist=mat@grip-q@V((.028,-.093,0))
  move_arm(s,sg,t,wrist,q,.12+entry*.08,(1.-entry)*(1.-leave)*.89,.25)
 off=stk[0][1]
 line=mesh('回缆 • '+key,off,fcs,m.rope,root,smooth=True)
 for j,(t,tube_r) in enumerate(stk[1:],1):
  sk=shape(line,'牵引 • %02d'%j,tube_r,False)
  kf(sk,'value',stk[j-1][0],0.);kf(sk,'value',t,1.)
  if j<len(stk)-1:kf(sk,'value',stk[j+1][0],0.)
 linear(line.data.shape_keys)
 for o in [line,*holder.children_recursive]:show(o,f1,f2)
def release(boat,s,dock):
 # Replant the feet alongside the narrow cover. Do not cross the rig between cuts.
 for t,pt,yaw,sit,sp in [
 (25.,(-1.881,-.122,.242),134,0,(7.,0,0)),
 (27.19,(-1.863,-.147,.242),31,.04,(9.,2,-2)),
 (28.43,(-1.807,-.19,.242),-12,.11,(22,0,4)),
 (29.04,(-1.792,-.19,.242),-3,.3,(39,2,6)),
 (29.4,(-1.792,-.19,.242),-1,.382,(44,0,9)),
 (29.98,(-1.813,-.177,.242),-4,.19,(31,-3,2)),
 (30.38,(-1.861,-.149,.242),-29,.064,(23,1,4)),
 (30.84,(-1.881,-.122,.242),31,.03,(18,2,4)),
 (31.48,(-1.881,-.122,.242),121,.016,(13,1,8)),
 (31.74,(-1.881,-.122,.242),134,.0,(8,1,4)),
 (153.52,(-.194,.461,.163),185,.16,(17,2,-9)),
 (153.75,(-.356,.608,.352),204,.46,(32,1,-4)),
 (153.963,(-.46,.676,.44),229,.781,(52,1,6)),
 (154.25,(-.497,.667,.451),229,.634,(46,3,8)),
 (154.58,(-.663,.613,.452),211,.528,(29,4,6)),
 (154.86,(-1.127,.592,.389),190,.245,(24,-4,8)),
 (155.13,(-1.718,.223,.242),148,.087,(18,-3,3)),
 (155.47,(-1.881,-.122,.242),134,0,(7.9,.4,4.5))]:
  locate(s,t,pt,yaw);pose(s,t,sit,sp,-.01,stride=.11)
 rest(s,27.,'stand')
 for t in [28.51,29.28,29.93,30.39,30.6]:move_arm(s,1,t,(.317,-.232,.211),(29,24,-30),.52)
 # Use the post at the water's edge for support, then reach out to the shaft.
 for t in [153.66,153.95,154.31,154.71,155.07]:move_arm(s,1,t,(.228,-.347,.22),(18,5,11),.27)
 working_line(boat,s,dock,True);working_line(boat,s,dock,False)
def coal_tray(boat,s):
 use(boat.co);m=palette()
 h=boat.heater
 for sign in (-1,1):
  h0=V((-.096,sign*.185,.163));h1=V((.042,sign*.185,.163))
  for p in (h0,h1):
   cord('提耳 • 隔热',[(p.x,sign*.14,.03),(p.x,sign*.168,.046),(p.x,sign*.185,.134),p],.007,m.bronze,h,4)
   ell('铆钉',p,.012,m.brass,h,n=12)
  rod('提耳 • 木柄',h0+V((.009,0,0)),h1-V((.009,0,0)),.012,m.wood,h,n=20)
 for t,amount in [(33.57,0.),(33.9,.11),(34.33,.42),(34.583,.91),(34.67,1.),(35.06,1.),(35.96,.99),(36.16,.71),(36.47,.14),(36.72,.0)]:
  sc.frame_set(ftime(t));bpy.context.view_layer.update()
  mat=s.chest.matrix_world.inverted()@h.matrix_world
  end=mat@V((-.041-.259*(1-amount),.185+.107*(1-amount),.164+.19*(1-amount)))
  rot=mat.to_quaternion()@Euler(rad(11,-78-6*amount,94)).to_quaternion()
  wrist=end-rot@V((-.027,-.092,.0))
  move_arm(s,1,t,wrist,rot,.19,.752*amount,.087)
def welcome(cast):
 # The host takes the outside of the guest's right sleeve, just behind the hand.
 a,b=cast['ke'],cast['yu']
 for t,reach in [(105.91,.3),(106.13,.86),(106.29,1.),(106.51,1.),(106.77,1.),(106.94,1.),(107.16,1.),(107.38,.66),(107.59,.0)]:
  sc.frame_set(ftime(t));bpy.context.view_layer.update()
  ma=a.chest.matrix_world.inverted()
  arm=b.arm.matrix_world@b.arm.pose.bones['Cuff.R'].matrix
  tgt=ma@arm@V((0.,.009,-.036))
  src=V((.216,0,.488))
  d=norm(tgt-src)
  contact=src+d*min(.661,(tgt-src).length)
  turn=V((0,-1,0)).rotation_difference(d)
  w0=V((.216,-.291,.256))
  w1=contact-turn@V((-.033,-.082,-.01))
  move_arm(a,1,t,w0.lerp(w1,reach),turn,.19+.41*reach,.125*reach,.1)
def contact(boat,cast,dock):
 welcome(cast)
 release(boat,cast['zhou'],dock)
 coal_tray(boat,cast['yu'])

