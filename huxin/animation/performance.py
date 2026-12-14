# SPDX-License-Identifier: GPL-3.0-or-later
"""Physical blocking and keyed performances at 24 fps. Time zero == Blender frame 1."""
from rig import *
from sculling import loom
from skiff import *
from island import GY,GZ,GROUND,FLOOR
SPEECH=json.loads((R/'edit/speech.json').read_text('utf8'))
A0=V(ARRIVE);STAGE=V((0,GY,GZ))
def sample(t,seq):
 # cubic Hermite interpolation, unequal time knots, clamped ending
 if t<=seq[0][0]:return np.array(seq[0][1:],float)
 if t>=seq[-1][0]:return np.array(seq[-1][1:],float)
 i=0
 while seq[i+1][0]<t:i+=1
 a,b,c,d=[np.array(seq[j],float) for j in (max(0,i-1),i,i+1,min(len(seq)-1,i+2))]
 dt=c[0]-b[0];s=(t-b[0])/dt
 v0=(c-a)*dt/(c[0]-a[0]);v1=(d-b)*dt/(d[0]-b[0])
 return ((2*s**3-3*s*s+1)*b+(s**3-2*s*s+s)*v0+(3*s*s-2*s**3)*c+(s**3-s*s)*v1)[1:]
def route(t):
 if t<45:
  x,y,a=sample(max(30.6,t),[(30.6,0,0,90),(31.6,-.009,.041,91),(33.4,-.213,.694,101),(37.16,-1.685,4.1,108.5),(42.3,-4.21,11.3,105),(45.4,-5.71,16.69,105)])
  return V(DOCK)+V((x,y,0.)),a
 if t<80:
  u=t-45
  return V((-4.97+.128*u,-194.20+1.53*u,0)),85.22
 if t<86.4:
  x,y,a=sample(t,[(80,-5.277,-15.07,48),(81.27,-3.953,-13.906,34),(82.65,-2.646,-13.11,23),(84.,-1.455,-12.47,11.6),(85.61,-.619,-12.205,2),(86.4,*ARRIVE[:2],0)])
  return V((x,y,0)),a
 if t<154.62:return A0,0.
 x,y,a=sample(t,[(154.62,*ARRIVE[:2],0),(155.62,-.323,-12.25,-1.8),(156.7,.069,-12.49,-12),(158.7,1.61,-13.36,-34),(162.9,5.176,-17.773,-63),(168.31,7.887,-25.712,-78),(175.,9.05,-36.66,-88),(181.,8.811,-46.67,-94)])
 return V((x,y,0)),a
def bell(t,c,s):return exp(-((t-c)/s)**2)
def sway(t):
 occupied=ease((t-25.8)/1.29)*(1.-ease((t-86.31)/.61))+ease((t-152.08)/1.62)
 shift=bell(t,26.65,.48)-bell(t,86.395,.44)+bell(t,153.01,.52)
 dz=.009*sin(t*2.85)+.007*sin(t*1.53)-.024*occupied-.035*(bell(t,26.82,.33)+bell(t,153.21,.36))
 return dz,rad(.45*sin(2.48*t)+.27*sin(4.21*t)+2.02*shift,.254*cos(1.99*t)-.34*shift,.123*cos(1.18*t))
def cruise(boat):
 # shore and island coordinates are connected by deliberate edits at 45 and 80 s
 ride=pivot('走位 • 舟岸接驳')
 for f in sorted(set([*range(0,4321,6),1079,1919,4320])):
  t=f/24;pos,yaw=route(t);z,rot=sway(t)
  kf(boat.base,'location',t,pos);kf(boat.base,'rotation_euler',t,rad(0,0,yaw))
  kf(boat.root,'location',t,(0,0,z));kf(boat.root,'rotation_euler',t,rot)
  carry=ease((t-25.6)/1.55)*(1-ease((t-86.24)/.64))+ease((t-152.2)/1.36)
  kf(ride,'location',t,pos+V((0,0,carry*z)))
  kf(ride,'rotation_euler',t,(rot[0]*carry,rot[1]*carry,radians(yaw)+rot[2]*carry))
 for o in (ride,boat.base,boat.root):linear(o)
 boat.ride=ride
def lips(s):
 line=next(x for x in SPEECH if x['speaker']==('客' if s.key=='ke' else '舟子'))
 seq={};start=line['start']
 morph(s.head,'open',0,0.);morph(s.head,'round',0,0.)
 morph(s.head,'open',start-.19,0.);morph(s.head,'round',start-.16,0.)
 for j,(word,b,e) in enumerate(line['words']):
  if word[0] not in 'abcdefghijklmnopqrstuvwxyz':continue
  wide=.73 if any(i in word for i in ('an','ai','a','e','o')) else .48
  roundness=.64 if any(i in word for i in ('u','o')) else .02
  if s.key=='zhou':wide*=.72
  seq[round((b+.0)*24)]=(.09 if word[:1] in 'bpmf' else .19,roundness*.47)
  seq[round((b+.043+(e-b)*.38)*24)]=(wide,roundness)
  seq[round(e*24)]=(.05,roundness*.31)
 for i,(a,b) in sorted(seq.items()):
  morph(s.head,'open',start+i/24,a);morph(s.head,'round',start+i/24,b)
 morph(s.head,'open',line['end']+.13,0);morph(s.head,'round',line['end']+.09,0)
def eyes(s,arr):
 for data in arr:
  t,x,z,*p=data;look(s,t,x,z,p[0] if p else 0,tuple(p[1:3]) if len(p)>=3 else (0,0))
def feelings(s,**kw):
 for k,frames in kw.items():
  for t,v in frames:morph(s.head,'raise' if k=='raised' else k,t,v)
def sailor(boat,actors):
 m=actor('zhou',actors);m.base.parent=boat.root
 for sig in (-1,1):
  loom(m,sig)
  anim(m.hands[sig].data.shape_keys.key_blocks['握橹'],'value',[(0,1.),(25.,1.),(26.21,0.),(31.26,0.),(31.78,1.),(140.4,1.),(142.,0.),(155.2,0.),(155.81,1.)])
 locate(m,0,(-1.881,-.122,.242),134)
 # Stabilised then changing pace on approach. Two grip marks follow the actual shaft.
 for f in sorted(set([0,24*25,24*27,*range(672,2089,8),24*139,24*148,*range(3552,4321,8)])):
  t=f/24
  drive=ease((t-29.1)/3.37)*(1-ease((t-81.2)/4.28))+ease((t-154.36)/3)
  u=(t-29.5)*tau/3.17;arc=sin(u)*drive;press=sin(u+.75)*drive
  az=-7.1+12.6*arc;el=27.+3.62*cos(u)*drive;roll=19.1*cos(u)*drive
  rot=Euler(rad(roll,-el,az)).to_quaternion()
  kf(boat.oar,'rotation_euler',t,rad(roll,-el,az))
  if 139.3<t<155.46 or 25.0<t<31.74:continue
  turn=rad(0,0,134)
  p0=V((-1.881,-.122,.242))
  sp=(7.1+4.23*press,.91*arc,5.3*arc)
  pose(m,t,0.,sp,-.022-.019*press,stride=.074)
  body=Euler(rad(*sp)).to_quaternion();oz=V((0,0,HIP-.022-.019*press))
  for sig in (-1,1):
   distance=.708 if sig==1 else .998
   grip=PIN+rot@V((distance,0,.0))
   center=body.inverted()@((Euler(turn).to_quaternion().inverted()@(grip-p0))/m.m.h-oz)
   q=body.inverted()@Euler(turn).to_quaternion().inverted()@rot@Euler(rad(9 if sig==1 else -5,-sig*90,180)).to_quaternion()
   wrist=center-q@V((sig*(-.033),-.072,0.))
   move_arm(m,sig,t,wrist,q,0.,0.,.115)
 # The boatman approaches the open bay while the camera is still on the pavilion.
 for t,p,yaw0 in [(139.,(-1.881,-.122,.242),134),(143.,(-1.596,.38,.233),117),(145.48,(-.674,.642,.458),96),(147.6,(-.116,.342,.161),143),(151.39,(-.107,.29,.166),133),(152.72,(-.156,.226,.161),124),(153.51,(-.194,.461,.163),185),(155.27,(-1.806,.019,.234),141)]:locate(m,t,p,yaw0)
 rest(m,149.,'stand');rest(m,151.12,'stand')
 pose(m,151.5,0.,(8,0,3));pose(m,152.68,0.,(16,3,-4));pose(m,153.5,0.,(13,-3,2))
 rest(m,153.57,'stand')
 # Release the right hand and take the passenger's forearm
 for t,pt,rr in [(28.51,(-.217,-.192,.225),(40,10,19)),(30.76,(-.20,-.268,.259),(19,-23,-13)),(31.31,(-.21,-.301,.34),(23,-38,0)),(150,(-.181,-.221,.133),(21,45,0)),(151.25,(-.268,-.406,.291),(4,-43,-14)),(152.61,(-.283,-.421,.319),(16,-57,-11)),(153.55,(-.19,-.326,.261),(13,-17,14))]:move_arm(m,-1,t,pt,rr,.46)
 eyes(m,[(0,8,-6),(23,17,-52),(27,10,-14),(29.26,19,-3),(30.31,15,7),(31,21,16),(35,7,-52),(43,2,-41),(55,7,-39),(75,6,-41),(81,11,-18),(84,23,3),(87,6,-42),(148,1,7),(152,11,-6),(153.32,14,-1),(154.41,11,-6),(155,11,-23),(158.5,3,-23),(160.85,5,-48),(162.42,1,-39),(163.1,4,-41),(164.29,3,-56),(165.8,6,-49),(167.6,9,-27),(174,7,-42),(180,4,-44)])
 blinking(m,22,88,738);blinking(m,149,180,327)
 feelings(m,smile=[(0,.0),(154,.09),(159,.17),(162.91,.45),(165.43,.27),(169,.11)],tense=[(0,.22),(160,.11),(163,.15),(165.1,.03)])
 lips(m);return m
def walk(s,t0,t1,p1,p2,yaw,N,mode='ground',lean=7):
 steps=mode=='steps'
 up=p2.z>p1.z
 # One stance foot stays on each tread. Footfall n coincides with the 3D riser, not the hip.
 def contact_at(index):
  z=V(p1).lerp(V(p2),sat(index/N))
  if steps:
   rung=index if up else 8-index
   z.y=-11.181+.347*rung-A0.y
   z.z=.356+rung*.1595 if rung<8 else 1.646
  return z
 N0=round(24*t0);N1=round(24*t1)
 for frame in range(N0,N1+1):
  t=frame/24;u=(frame-N0)/(N1-N0)
  w=u*N;n=min(N-1,int(w));k=w-n;side0=1 if n%2==0 else -1
  f=1. if n==0 else 0.
  prev=contact_at(max(n-1,0));now=contact_at(n);nxt=contact_at(n+1)
  phase=sat((k-.076)/.84) if steps else k
  flight=prev.lerp(nxt,ease(phase));rise=sin(pi*k)**2
  if steps:
   if up:flight.z=lerp(prev.z,nxt.z,ease(k/.736))+.069*rise
   else:flight.z=lerp(prev.z,nxt.z,ease((k-.266)/.734))+.079*rise
  else:flight.z+=.059*rise
  c=now.lerp(prev,.49*(1.-k)).lerp(nxt,.491*k)
  c.z+=.008*rise
  c.x+=side0*.021*rise
  if n==N-1:c=c.lerp(nxt,ease((k-.65)/.35)*.73)
  locate(s,t,c,yaw)
  st=.169*cos(pi*w)
  pose(s,t,0.,(lean+1.3*rise,-1.94*cos(pi*w),3.4*cos(pi*w)),-.01+.017*rise,st,.068*rise*side0)
  if steps:kf(s.stair,'value',t,.713+.097*rise)
  for sig in (-1,1):
   foot=now if sig==-side0 else flight
   dp=Euler(rad(0,0,-yaw)).to_quaternion()@(foot-c)
   a=(9.8 if steps else 7.2)*sin(2*pi*k) if sig==side0 else .0
   heel=V((sig*.103,.048,.048+(abs(a)*.0015)))+dp
   bone(s,'Foot'+side(sig),t,heel,(a,0,-4*sig))
 if steps:kf(s.stair,'value',t1+.31,0.)
def voyager(boat,actors):
 y=actor('yu',actors);y.base.parent=boat.ride
 for t,p,a in [(0,(.367,-1.882,.476),156),(20,(.367,-1.882,.476),156),(23.4,(.367,-1.847,.476),161),(24.11,(.374,-1.51,.47),176),(25.1,(.443,-1.067,.472),172),(26.02,(.437,-.723,.483),167),(26.68,(.498,-.381,.356),143),(27.53,(.446,-.097,.25),91),(28.22,BSEAT,89),(29.78,BSEAT,89),(32.68,BSEAT,89),(85.21,BSEAT,89),(85.82,(.466,.092,.26),141),(86.36,(.472,.465,.393),178),(86.71,(.472,.757,.467),180),(87.,(.47,1.004,.356),180)]:
  locate(y,t,p,a)
 for t,st,sp,stride,lift in [(0,0,(6,0,0),.0,0),(23.56,0,(9,2,3),.02,0),(24.1,0,(13,0,-3),-.176,0),(24.62,0,(19,-1,1),.04,.063),(25.19,0,(26,-5,2),.164,0),(25.87,0,(21,-7,-2),.0,-.123),(26.32,0,(17,-5,2),-.179,.0),(26.83,0,(13,4,2),.0,.104),(27.51,.13,(14,0,1),-.031,0),(28.82,.80,(26,-2,1),0,0),(29.98,1,(13,1,-4),0,0),(32.09,1,(9,-2,1),0,0),(34.75,1,(19,0,1),0,0),(36.48,1,(17,-1,2),0,0),(37.5,1,(9,0,0),0,0),(42.1,1,(5,2,-8),0,0),(51.,1,(5,-1,0),0,0),(80,1,(7,0,-4),0,0),(84.96,1,(14,1,-17),0,0),(85.84,.155,(22,6,-14),-.03,0),(86.41,0,(15,6,1),.174,.08),(86.87,0,(13,1,4),-.14,0)]:
  pose(y,t,st,sp,0,stride,lift)
 rest(y,0,'rubbing');rest(y,20.12,'rubbing');rest(y,21.42,'cold',.001);rest(y,23.56,'cold',.007)
 move_arm(y,1,25.43,(.248,-.321,-.013),(74,0,-12),.36)
 move_arm(y,-1,25.43,(-.16,-.187,.195),(34,9,49),.53)
 move_arm(y,1,26.64,(.279,-.156,.003),(81,2,1),.22)
 rest(y,27.47,'stand');rest(y,29.88,'sit');rest(y,33.02,'sit')
 for t,wt in [(33.9,0.),(34.67,.1),(35.06,.58),(35.98,1.),(36.47,1.)]:
  kf(boat.heater,'location',t,(1.044-wt*.102,.053,.16))
 kf(boat.heater,'location',36.48,(.942,.053,.16))
 rest(y,37.51,'cold');rest(y,45.92,'cold',-.014);rest(y,80,'cold');rest(y,85.08,'sit');rest(y,86.11,'stand')
 eyes(y,[(0,11,-9),(21.63,9,-11),(23.44,15,4),(25.43,20,4),(26.96,18,-12),(28.,7,3),(30.4,9,11),(34,9,13),(35.6,12,2),(37.51,6,-3),(39.39,-3,-10,2,-2,-4),(42.54,-6,-18,2,-3,-2),(45.91,-3,-2),(51,-2,1),(77,1,0),(81.45,-5,22),(84.5,4,14),(86.68,13,-11)])
 def loc(pt):return V(pt)-A0
 walk(y,87.,89.44,loc((-.01,-11.18,.356)),loc((-.206,-8.405,1.646)),180,8,'steps',13)
 walk(y,89.49,93.31,loc((-.206,-8.405,1.646)),loc((-1.576,-4.59,1.642)),199,9)
 # Keep yaw unwrapped to prevent turntable spins through an edit
 for t,pt,a in [(93.88,(-1.533,-4.32,FLOOR),189),(94.74,(-1.415,-3.937,FLOOR),167),(97.12,(-1.382,-3.602,FLOOR),159),(100.21,(-1.312,-3.523,FLOOR),157),(104.5,(-1.302,-3.47,FLOOR),158),(105.91,(-1.451,-3.017,FLOOR),147),(107.18,(-1.593,-2.428,FLOOR),138),(108.38,(-1.433,-1.52,GZ),133),(109.05,(-.812,-1.162,GZ),86),(109.65,(-.17,-1.376,GZ),44),(110.23,(0,GY+.505,GZ),0),(145.,(0,GY+.505,GZ),0)]:
  locate(y,t,loc(pt),a)
 for t,st,sp in [(94.83,0,(4,0,-2)),(98.3,0,(4,-2,3)),(102,0,(2,0,1)),(104.89,0,(9,1,-5)),(106,0,(9,2,-6)),(107.63,0,(4,0,-9)),(109.87,0,(13,1,3)),(110.51,.49,(21,0,3)),(111.29,1,(8,0,1)),(112.,1,(0,0,0))]:pose(y,t,st,sp)
 rest(y,89.16,'cold');rest(y,94.03,'cold',-.012);rest(y,102.78,'cold')
 rest(y,104.49,'salute');rest(y,105.48,'stand')
 move_arm(y,-1,106.32,(-.179,-.228,.234),(26,15,36),.27)
 move_arm(y,-1,107.47,(-.163,-.179,.197),(37,11,43),.27)
 rest(y,108.37,'cold');rest(y,110.0,'stand');rest(y,111.49,'sit')
 eyes(y,[(87,13,0),(88.31,7,4),(89.19,15,1),(90.11,19,4),(91.03,6,8),(92.34,4,-8),(93.6,11,-21),(95.1,19,-22),(98.19,18,4),(100.82,19,-3),(103.74,13,9),(104.77,22,7),(105.72,6,-2),(108,11,-24),(110.1,16,-4),(111.23,8,0)])
 blinking(y,20.1,88,367);blinking(y,91,180,856)
 return y

def last_leg(y):
 # Leave by the outer bay, then descend from the proper side of the stairs.
 def loc(pt):return V(pt)-A0
 for t,pt,yaw in [(145.73,(-.254,-1.32,GZ),-39),(146.49,(-1.23,-1.21,GZ),-82),(147.36,(-1.706,-2.86,GZ),-4),(147.96,(-1.061,-4.211,GZ),7)]:
  locate(y,t,loc(pt),yaw)
 walk(y,148,150,loc((-.68,-5.27,1.648)),loc((.083,-8.405,1.648)),9,8)
 walk(y,150.04,152.09,loc((.086,-8.54,1.64)),loc((-.145,-11.15,.37)),0,8,'steps',7)
 for t,pt,a in [(152.29,(.397,.936,.413),-31),(152.83,(.271,.601,.481),-51),(153.22,(.245,.301,.322),-69),(153.63,(.301,.12,.254),3),(154.31,BSEAT,70),(155.87,BSEAT,89),(158.02,BSEAT,99),(160.72,BSEAT,134),(165,BSEAT,151),(168.75,BSEAT,158),(172,BSEAT,141),(180,BSEAT,112)]:locate(y,t,pt,a)
 for t,st,sp in [(152.26,0,(12,7,-12)),(152.95,.10,(16,4,-32)),(153.66,.09,(11,-3,2)),(154.75,.44,(15,6,4)),(155.99,1,(14,-3,5)),(157.97,1,(6,2,4)),(160.04,1,(2,2,30)),(162.26,1,(5,0,43)),(166.85,1,(4,-2,47)),(169.5,1,(5,0,46)),(171.6,1,(8,-4,31)),(175.73,1,(7,0,19)),(180,1,(9,0,3))]:pose(y,t,st,sp)
 rest(y,146.3,'stand');rest(y,148,'cold');rest(y,150.61,'cold',-.008)
 for t,p in [(151.79,(-.289,-.256,.274)),(152.62,(-.349,-.367,.266)),(153.2,(-.221,-.323,.154)),(153.81,(-.307,-.143,.137))]:move_arm(y,-1,t,p,(18,-8,10),.32)
 rest(y,154.05,'stand');rest(y,156,'sit');rest(y,158,'cold');rest(y,169.,'cold',-.012)
 eyes(y,[(147,6,1),(148.41,5,0),(151.45,11,-4),(152.5,19,-30),(154.72,9,-1),(155.4,11,8),(157.25,4,-3),(158.33,0,21,1,0,8),(160.44,-5,53,1,-1,12),(163.77,-5,58,2,1,8),(166.1,-4,59,0,-1,6),(168.89,-2,58,2,1,4),(170.28,1,47,1,2,6),(173.31,3,32),(178.49,4,14),(180,3,9)])
 feelings(y,smile=[(145,.34),(148,.09),(156,.04),(161,.14),(165.5,.36),(168.67,.54),(172.6,.25),(177.3,.1)],raised=[(156,.02),(161.4,.29),(164.53,.12)])
def chair_person(k,stage,actors):
 s=actor(k,actors);s.base.parent=stage
 a=k=='ke';sign=-1 if a else 1
 seat=V((sign*.854,.044 if a else .067,.016));yaw=90 if a else -90
 locate(s,0,seat,yaw);pose(s,0,1);look(s,0,6,2);rest(s,0,'sit')
 cup,w=winecup(s.chest,('金陵一' if a else '金陵二'),1/s.m.h)
 side0=-1 if a else 1
 def lift(t,z,y=-.293,tilt=0):
  center=(side0*.068,y,z)
  kf(cup,'location',t,center);kf(cup,'rotation_euler',t,rad(-tilt,0,0))
  hold(s,t,center,tilt,only=side0)
 platez=(.296-seat.z)/s.m.h-SIT
 platey=-(.854-.304)/s.m.h
 def setdown(t):lift(t,platez,platey,0)
 for t in [0,91.3]:lift(t,.256)
 lift(94.1,.336);lift(97.88,.372);lift(98.78,.379)
 lift(101.01,.321);lift(102.39,.272);setdown(103.67)
 # cups remain in fixed table space while the hosts step away
 tablecup,tablewine=winecup(stage,'案 • '+s.m.name)
 tablecup.location=seat+Euler(rad(0,0,yaw)).to_quaternion()@V((s.m.h*side0*.068,s.m.h*platey,.296-seat.z))
 def vis(p,events):
  for obj0 in [p,*p.children_recursive]:
   for key in ('hide_render','hide_viewport'):anim(obj0,key,events)
 vis(tablecup,[(0,True),(103.667,False),(117.125,True),(129.375,False)])
 vis(cup,[(0,False),(103.667,True),(117.125,False),(129.375,True)])
 # blend out the hand curl away from the table
 k=s.hands[side0].data.shape_keys.key_blocks['bowl']
 anim(k,'value',[(103.69,1.),(104.36,.0),(116.64,0.),(117.12,1.),(129.37,1.),(129.99,0.)])
 rest(s,104.721,'sit')
 if a:
  eyes(s,[(0,7,0),(91,6,0),(94,4,-4),(97.28,7,-11),(98.04,1,-44,0,-4,-11),(98.7,-11,-58,2,-1,-9),(99.13,-12,-47),(99.69,1,-8),(100.41,-9,-39),(101.16,-9,-63,2,-3,-6),(102.54,-10,-65,3,0,-6),(103.8,-9,-61),(104.4,-7,-39),(105.6,3,-14),(106.83,4,-19),(107.93,8,-6),(109.37,9,-19),(111.23,5,-6),(113.4,11,23)])
  for t,v in [(104.19,90),(104.83,44),(105.39,-15),(106.24,-46),(107.34,-59),(108.83,8),(109.39,49),(110.64,81),(111.2,90)]:locate(s,t,seat,v)
  for t,st,sp in [(104.22,1,(0,0,0)),(104.96,.58,(22,3,-18)),(105.61,0,(9,0,-8)),(106.19,0,(13,-3,-7)),(107.08,0,(12,2,-10)),(108.45,0,(5,0,-7)),(109.19,.22,(14,0,4)),(110.37,.96,(12,-1,9)),(111.24,1,(1,0,2))]:pose(s,t,st,sp)
  rest(s,105.294,'stand')
  for t,p in [(105.7,(.16,-.326,.211)),(106.29,(.103,-.48,.245)),(106.94,(.089,-.43,.196)),(107.59,(.24,-.32,.245))]:move_arm(s,1,t,p,(27,14,-21),.38)
  rest(s,108.28,'salute');rest(s,109.71,'stand');rest(s,111.17,'sit')
  feelings(s,smile=[(0,.19),(94.9,.2),(97.8,.03),(99.46,.29),(100.67,.84),(102.34,.92),(103.5,.76),(105.08,.93),(109.47,.39),(122.18,.45),(127.5,.78),(130,.44),(138,.49),(146,.36),(156,.18)],raised=[(0,.03),(97.55,.05),(98.6,.89),(99.24,.48),(101.51,.61),(103.7,.23),(105.77,.15)])
  lips(s)
 else:
  eyes(s,[(0,11,-12),(92,1,-2),(98,2,8),(98.83,-8,32),(99.6,-3,5),(100.46,-12,29,2,-3,9),(103.73,-10,41),(106.46,14,15),(109.6,7,-12),(111.87,6,-28),(113.27,13,-19)])
  for t,sp in [(103.68,(0,0,0)),(105.4,(13,0,11)),(107.94,(21,-4,7)),(109.63,(9,-2,-10)),(111.55,(0,0,0))]:pose(s,t,1.,sp)
  for t,p in [(105.49,(.112,-.31,.13)),(107,(.079,-.412,.033)),(108.66,(.216,-.298,.029)),(109.99,(.281,-.263,.091))]:move_arm(s,1,t,p,(24,35,-18),.27)
  rest(s,112.4,'sit')
  feelings(s,smile=[(0,.3),(98,.0),(100.79,.67),(104.62,.72),(108.5,.27),(116.7,.54),(123.58,.71),(126.45,.3),(128.48,.62),(145.83,.36)],raised=[(0,.07),(97.53,.09),(99.78,.54),(102.18,.11)])
 pose(s,116.37,1.);setdown(117.125)
 for t,z,yy,tilt in [(118.5,.348,-.288,0),(119.42,.327,-.265,1),(122.43,.27,-.284,0),(125.,.297,-.279,0),(126.6,.419,-.248,0),(127.7,.424,-.244,2),(128.45,.261,-.266,0)]:
  lift(t,z,yy,tilt)
 setdown(129.375);rest(s,130.82,'sit')
 eyes(s,[(115.,8,-sign*24),(117.31,7,-sign*16),(120.13,0,-sign*25),(122.78,-5,sign*55,0,-1,9*sign),(125.49,1,sign*52),(126.05,2,sign*17),(127.4,5,-sign*13),(130,11,-sign*13),(134.23,1,-sign*21),(137.,-1,-sign*24),(140.9,1,-sign*29),(143.79,-6,-sign*25),(145.,-11,-sign*37),(147.39,-5,sign*44),(156.,6,sign*5),(169.,2,0)])
 for t,v in [(139.,1.),(141.9,1.),(145.,.754),(148,1.)]:
  pose(s,t,v,(9 if t>140 else 2,0,-12*sign if t>140 else 0))
 rest(s,140.,'sit');rest(s,142.5,'salute');rest(s,144.45,'salute',.016);rest(s,148.,'sit')
 blinking(s,90,170,234 if a else 78)
 return s

def wine_scene(s):
 # Three separate lifts. Each lip contact is solved from the current head pitch.
 cup,w=winecup(s.chest,'余 • 三大白')
 for sig in (-1,1):
  fitgrip(s,sig)
  kf(s.hands[sig].data.shape_keys.key_blocks['bowl'],'value',0,0.)
 tablecup,twin=winecup(None,'客位 • 待客')
 tablecup.location=STAGE+V((0,.137,.296))
 for par,vis in [(tablecup,True),(cup,False)]:
  for ob in [par,*par.children_recursive]:
   for key in ['hide_render','hide_viewport']:anim(ob,key,[(0,not vis),(111.75,vis),(137.125,not vis)])
 # Liquid remains horizontal while the bowl rises, the depth falls on each draught.
 twin.hide_render=True;twin.hide_viewport=True
 for attr in ('hide_render','hide_viewport'):
  for t in (0,111.75,137.125):kf(twin,attr,t,True)
 def place(t,y,z,tilt=0,pitch=0,yaw=0,twist=0,release=0):
  # Once the rim meets the lower lip, compensate for the head's nod and the rotating rim.
  if y is None:
   mouth=V((0,0,NECK))+Euler(rad(pitch,twist,yaw)).to_quaternion()@V((0,-.103,-.025))
   center=mouth-Euler(rad(-tilt,0,yaw)).to_quaternion()@V((0,.0568,.0386))
  else:center=V((0,y,z))
  hold(s,t,center+V((0,-.009*release,.044*release)),tilt,1-release,.046*release,yaw if y is None else 0)
  kf(cup,'location',t,center);kf(cup,'rotation_euler',t,rad(-tilt,0,yaw if y is None else 0))
  look(s,t,pitch,yaw,twist,(max(-2.,min(6.,pitch/3)),0.))
 for row in [
 (111.31,-.368,.137,0,19,0,0,1),(111.75,-.368,.137,0,23,0,0,.38),(112.09,-.368,.137,0,19),(112.46,-.368,.137,0,17),(113.83,-.368,.137,0,13),
 (114.34,-.351,.217,0,13,-8),(114.96,-.323,.351,0,6,-35,-2),(115.59,-.313,.363,0,8,-22),(116.17,-.294,.443,0,11,-6),(116.76,None,0,4,6),(117.07,None,0,19,1),(117.42,None,0,34,-7),(117.74,None,0,49,-11),(118.12,None,0,27,-4),(118.74,-.269,.402,0,6),(119.24,-.349,.222,0,12,7),
 (119.91,-.339,.193,0,16),(120.28,-.353,.183,0,16),(121.97,-.353,.183,0,17),(122.46,-.315,.232,0,4,-6),(123.41,-.299,.274,0,-6,-32,-1),(124.53,-.298,.28,0,-8,-36,1),(125.12,-.291,.347,0,-4,-22),(125.6,-.263,.488,0,5,-8),(125.98,None,0,6,5),(126.46,None,0,37,-7),(126.88,None,0,55,-13),(127.23,None,0,27,-6),(127.8,-.304,.359,0,2,12),(128.42,-.32,.211,0,6,21),
 (129.,-.353,.183,0,15,0),(130.92,-.353,.183,0,14),(131.47,-.318,.289,0,12,-8,-4),(132.,-.314,.338,0,15,-6,-7),(132.64,-.304,.43,0,17,-4,-4),(133.32,None,0,6,4),(133.87,None,0,26,-4),(134.26,None,0,47,-12),(134.81,None,0,62,-18),(135.14,None,0,56,-15),(135.57,None,0,19,-3),(136.05,-.26,.447,0,8,1,4),(136.72,-.337,.201,0,16,2,3),(137.12,-.368,.137,0,18),(137.46,-.368,.137,0,21,0,0,.59),(137.91,-.368,.137,0,20,0,0,1)]:
  place(*row)
 for t,st,sp in [(137.81,1.,(0,0,0)),(138.61,1.,(8,4,-3)),(140.19,1.,(5,0,-11)),(141.62,1.,(4,-1,13)),(142.62,1.,(11,1,7)),(143.22,.52,(23,0,8)),(143.83,0,(9,0,2)),(144.43,0,(21,-1,-6)),(145.,0,(8,0,-7))]:
  pose(s,t,st,sp)
 rest(s,138.68,'sit');rest(s,140.34,'salute');rest(s,141.95,'salute',.019);rest(s,144.1,'salute');rest(s,145.26,'salute',.021)
 eyes(s,[(138.56,12,9,1),(139.56,3,-42,2),(140.44,2,-44),(141.64,-1,34),(142.83,7,27),(143.87,18,16),(144.56,25,-21),(145.09,17,-36),(145.78,15,-17),(146.78,11,9)])
 feelings(s,smile=[(0,.03),(86,.03),(98.34,.07),(102.91,.43),(107,.51),(111,.17),(113,.24),(115.12,.37),(116.75,0),(118.6,.14),(121.33,.37),(123.21,.49),(125.8,.04),(127.66,.16),(131.8,.06),(136,.02),(139,.33),(142.4,.51),(144.84,.31)],raised=[(0,.08),(91,.05),(97.11,.28),(101.68,.33),(104.82,.14),(112.5,.14),(116.04,.18),(122,.13),(132,.0),(141,.24)],tense=[(0,.04),(115.36,.31),(118.8,.16),(124.19,.01),(130,.04),(133.24,.35),(135.1,.52),(137.45,.24),(140,.02)])
 for t in [116.86,126.14,133.56]:
  feelings(s,open=[(t-.51,0),(t-.13,.21),(t+.69,.11),(t+1.05,0)],round=[(t-.24,.0),(t,.37),(t+.73,.21),(t+1.14,.0)],blink=[(t-.39,0.),(t+.19,.42),(t+.49,.49),(t+1.1,.0)])
 from level import lake_in_a_cup
 lake_in_a_cup(cup,w)
 last_leg(s)
 return cup
def small_helper(stage,actors):
 s=actor('tong',actors);s.base.parent=stage
 seat=V((.459,-.523,.006));yaw=-135
 locate(s,0,seat,yaw)
 pose(s,0,1,(15,0,0));look(s,0,14,1);rest(s,0,'kneel')
 use(actors)
 heat=warmer(stage,(.06,-.475,0),True)
 jug=pot(stage)
 for sidekey,sign in [('R',-1),('L',1)]:
  data=s.head.d['hand'+sidekey];v=data['v']
  if sign<0:
   wrap=v+.873*data['shapes']['grip']+.061*data['shapes']['curl']
   off=np.array([.021,-.089,0])
   q=wrap-off
   rad0=np.maximum(1e-5,np.linalg.norm(q[:,:2],axis=-1))
   q[:,:2]*=np.maximum(1,.0134/rad0)[:,None]
   wrap=q+off
  else:
   from detail import support
   wrap=support(s,v,data['f'])
  key=shape(s.hands[sign],'扶壶' if sign==1 else '握柄',wrap,False)
  kf(key,'value',0,1.)
 plume=vapor(heat,(0,0,.345),'釜中沸',.34,.99)
 resting=(.06,-.475,.304)
 potlocal=Euler(rad(0,0,yaw)).to_quaternion()
 def pour(t,angle=0.,u=0.,z=.0,shift=0):
  # Solve spout over the centre of the larger cup; maintain handle in the right hand.
  az=122.
  q=Euler(rad(0,angle,az)).to_quaternion()
  target=V((.001+shift,.145,.419+z));local=V((.158,0,.191))
  position=V(resting).lerp(target-q@local,u)+V((0,0,.159*sin(u*pi)))
  kf(jug,'location',t,position);kf(jug,'rotation_euler',t,rad(0,angle,az))
  sp=(11.5+u*8.81,u*.63,u*3.1)
  pose(s,t,1,sp)
  # Both wrists and both sleeves react to the lifted ewer.
  for sign in [-1,1]:
   if sign==1:
    hand_local=Euler(rad(-2,-8,82)).to_quaternion()
    from detail import ANCHOR
    pivotpoint=V(ANCHOR)
   else:
    hand_local=Euler(rad(-1.7,4.1,90)).to_quaternion()
    pivotpoint=V((-.1004,0,.111))-hand_local@V((.021,-.089,0))*s.m.h
   contact=position+q@pivotpoint
   spine=Euler(rad(*sp)).to_quaternion()
   rel=spine.inverted()@(potlocal.inverted()@(contact-seat)/s.m.h-V((0,0,SIT)))
   orient=spine.inverted()@potlocal.inverted()@q@hand_local
   move_arm(s,sign,t,rel,orient,0.,0.)
  return position
 pour(0);pour(93.8);pour(97.6,.0,.088);pour(99.23);pour(109.81)
 for j,(start,duration,z) in enumerate([(112.24,1.52,0),(120.38,1.53,.046),(129.35,1.42,.046)]):
  pour(start-1.82);pour(start-1.2,7,.38,z);pour(start-.38,23,.932,z);pour(start,52,1,z)
  end=start+duration;pour(start+.531,64,1.,z);pour(end-.31,70,1.,z);pour(end,57.,1.,z);pour(end+.272,31,.928,z);pour(end+1.,7,.46,z);pour(end+1.63)
  stream=cord('酒线 • '+str(j+1),[(.0,0,.006,.76),(.001,.001,-.022,1),(-.003,.003,-.061,.83),(.0,.002,-.113,.76),(.0,0,-.141,.64)],.00368,palette().liquor,stage,4)
  stream.location=(.001,.145,.419+z)
  show(stream,start,end+.09)
  for t,sz in [(start,.16),(start+.16,1),(end-.18,.77),(end,.21),(end+.087,.002)]:kf(stream,'scale',t,(sz,sz,1.02))
  eyes(s,[(start-1.84,12,4),(start-.523,3,-6),(end,5,-4),(end+1.15,17,7)])
 eyes(s,[(92,6,-4),(94,13,5),(96.31,18,15),(99.49,-1,-13),(101.04,-19,-49),(106.46,-6,-34),(108.36,8,4),(134.24,2,11),(138.51,-4,17),(144,11,-18)])
 blinking(s,90,180,441)
 return s
def drama(boat,isle):
 group('13  |  走位   •   舟与岸');cruise(boat)
 actors=group('14  |  人物   •   表演')
 s=sailor(boat,actors);status('舟子 • 完成')
 y=voyager(boat,actors);wine_scene(y);status('余 • 完成')
 a=chair_person('ke',isle.stage,actors);b=chair_person('jin',isle.stage,actors)
 boy=small_helper(isle.stage,actors);status('亭中三人 • 完成')
 return dict(yu=y,ke=a,jin=b,zhou=s,tong=boy)


def pair_hands(boat,cast):
 """Match palms to one shared moving point in the boat coordinate frame."""
 a=cast['zhou'];b=cast['yu']
 for t,xyz in [(151.81,(.147,.577,1.18)),(152.27,(.168,.473,1.24)),(152.711,(.124,.432,1.17)),(153.07,(.110,.387,1.087)),(153.32,(.105,.33,1.041))]:
  sc.frame_set(ftime(t));bpy.context.view_layer.update()
  for s,sg in [(a,-1),(b,1)]:
   mat=s.chest.matrix_world.inverted()@boat.root.matrix_world
   v=mat@V(xyz)
   d=norm(v-V((sg*.17,0,.307)))
   q=V((0,-1,0)).rotation_difference(d)
   move_arm(s,sg,t,v-.087*d,q,.51,0)
 rest(b,153.65,'stand',sideonly=1)
def breath(cast):
 for key,s in cast.items():
  if key not in ['yu','zhou','ke']:continue
  use(s.co)
  puff=vapor(s.head.root,(0.,-.109,-.026),'白息 • '+s.m.name,.152,.28)
  puff.rotation_euler=rad(67,0,0)
  periods={'yu':[20.1,25.3,38.31,42.16,47.7,86.2,98.7,140.77,149.2,166.29,169.81],'ke':[100.79,102.87,106.1,125.6],'zhou':[28.65,34.33,51.6,151.5,161.29,163.62]}[key]
  for t in [0,*periods]:
   for u,sz,shift in [(0,.001,0),(.21,.52,.015),(.44,.94,.058),(.718,.74,.119),(.967,.001,.155)]:
    kf(puff,'scale',t+u,(sz*.86,sz*.77,sz));kf(puff,'location',t+u,(.009*sz,-.109-shift,-.026+shift*.37))
  for o in puff.children:
   for t in periods:
    if t==periods[0]:kf(o,'hide_render',0,True)
    kf(o,'hide_render',t,False);kf(o,'hide_render',t+1.,True)

