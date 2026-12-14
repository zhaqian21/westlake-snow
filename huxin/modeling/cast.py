# SPDX-License-Identifier: GPL-3.0-or-later
"""五个叙事角色 / facial morphs, individual cloth, linked controls."""
from core import *
from faceplus import face_detail
from mathutils.bvhtree import BVHTree
P={
'yu':('余','354451','263847','c2afa0','51453d','20212a',1.,1.00),
'ke':('客一 · 赭','703c35','552a24','d0af7a','41302b','231b1d',1.13,.976),
'jin':('客二 · 松','365750','213935','99b4a0','35312e','242528',.965,1.025),
'zhou':('舟子','655340','413328','a58b6a','4d4136','3a302a',1.01,.95),
'tong':('童子','63695e','404739','c1ab81','62554d','2b2c28',.90,.795)}
def outfit(key):
 name,main,dark,trim,fur,cap,w,h=P[key]
 p=NS(name=name,w=w,h=h,id=key)
 p.base=cloth(name+' • 襟',main,1 if key in ('jin','ke') else 0)
 p.dark=cloth(name+' • 缘',dark)
 p.trim=cloth(name+' • 绲边',trim,1)
 p.fur=cloth(name+' • 毛领',fur,2)
 p.cap=patina(name+' • 巾',cap,.69,scale=235,d=.00063,sheen=.12)
 p.lining=cloth('中衣 • 本白','e0d5b9')
 p.black=patina('乌靴 • 布履','221d1b',.57,scale=76,d=.0007)
 p.tape=newmat('丝绦 • 乌缎','17171b',.47,sheen=.15)
 p.hair=patina('青丝','171513',.49,scale=85,d=.00043,sheen=.1)
 p.jade=patina('玉 • 素扣','9daba1',.21,scale=11,d=.0001,coat=.27)
 p.gilt=patina('铜饰 • 小','bf9855',.33,.73,scale=170,d=.00042)
 return p
def portrait(file,kind,role):
 label=file+' / '+role
 if label in D.materials:return D.materials[label]
 skin=kind=='skin';mask=kind in ('lash','brow')
 col=('cf9980' if skin else '302522' if mask else '6a5247')
 m=newmat(label,col,.49 if skin else .14 if kind=='eye' else .55,coat=.27 if kind=='eye' else .0)
 t,p=tp(m)
 im=tex(t,A/file,-1090,400)
 rgb=im.outputs[0]
 if skin:
  factor={'yu':'f5efe6','ke':'ded8d3','jin':'f9efe2','zhou':'d4c6b7','tong':'fff4ed'}[role]
  rgb=mix(t,rgb,rgba(factor),1,'MULTIPLY',-670,440)
  desat=node(t,'ShaderNodeHueSaturation',-370,480);send(t,.68 if role in ('ke','zhou') else .78,desat,'Saturation');send(t,rgb,desat,'Color');rgb=desat.outputs[0]
  send(t,.126,p,'Subsurface Weight');send(t,(1,.43,.24),p,'Subsurface Radius');send(t,.0024,p,'Subsurface Scale')
  send(t,.37,p,'Specular IOR Level');send(t,.024,p,'Sheen Weight')
  cc=coords(t,(1,1,1),'Object',(-1200,-240))
  n=noise(t,cc,1342,2.4,.57,-870,-290)
  mottle=noise(t,cc,92,4.6,.61,-1170,-520)
  tint=mix(t,(.672,.562,.573,1),(1.20,1.039,.921,1),mottle,x=-664,y=-573)
  rgb=mix(t,rgb,tint,.52,'MULTIPLY',-201,550)
  height=mix(t,n,im.outputs[0],.33,'MULTIPLY',-550,-180)
  bump(t,p,height,.00022,.44)
  send(t,mix(t,(.29,)*3+(1,),(.587,)*3+(1,),n,x=-490,y=90),p,'Roughness')
 if mask:
  send(t,mathnode(t,'MULTIPLY',im.outputs[1],.37 if kind=='brow' else .87,-450,210),p,'Alpha');rgb=mix(t,rgb,rgba('261f1a'),.7,'MIX',-420,300)
 if kind=='eye':
  hue=node(t,'ShaderNodeHueSaturation',-830,300);send(t,rgb,hue,'Color')
  send(t,.59,hue,'Saturation');send(t,.91,hue,'Value')
  rgb=mix(t,hue.outputs[0],(.83,.942,.97,1.),.56,'MULTIPLY',-630,231)
  send(t,rgb,p,'Emission Color');send(t,.036,p,'Emission Strength')
  send(t,im.outputs[1],p,'Alpha')
  send(t,.08,p,'Coat Roughness');send(t,.32,p,'Specular IOR Level')
 send(t,rgb,p,'Base Color')
 return m
def part(data,mat,name,parent,pos=(0,0,0),subs=1):
 o=mesh(name,data['v'],data['f'],mat,parent,pos,smooth=True,uv=data['uv'])
 for k,delta in data['shapes'].items():shape(o,k,delta)
 return subdiv(o,subs)
def newhead(key,par=None,pos=(0,0,0),cost=None,groom=True):
 import hashlib
 expected={'jin': 'd2fcb48aac66b05477304d732caa5ad7e4efb74788d7895b11254018182c4be2', 'ke': 'b085f99ff141b905bcc4a9626df9ddcc5256dfcf9daac3286864befafae25b82', 'tong': 'b57e1780820fbd34f09e56e56337c503a6879e86ee438ee5a7c187d1d5d3bf12', 'yu': '1d897835055790346f97a53c2100cb52a8af577f11eb0d910e64872dc3ebe194', 'zhou': '7914be0ed376ce1e036f5bd89aca77abf517adae2f99ac33daaedac439dde8ff'}
 if key not in expected:raise ValueError('Unknown character')
 payload=(A/(key+'.pkl')).read_bytes()
 if hashlib.sha256(payload).hexdigest()!=expected[key]:raise ValueError('Unverified character file: '+key)
 d=pickle.loads(payload)
 m=cost or outfit(key);s=NS(m=m,d=d,eyes=[],parts=[],key=key,skin=portrait(d['texture'],'skin',key))
 s.root=pivot(m.name+' | 颈首',par,pos)
 # Keep the upper lip in place when smiling with closed teeth.
 f=d['face'];v=f['v'];delta=f['shapes']['smile'];x,y,z=v.T
 rho=np.exp(-((x/.022)**2+((z+.035)/.010)**2))*np.clip((-y-.056)/.021,0,1)
 delta[:,2]+=rho*.0023
 if key=='ke':
  v=d['face']['v'];q=d['face']['shapes']['smile'];x,y,z=v.T
  rho=np.exp(-((np.abs(x)-.025)/.016)**2-((z+.022)/.016)**2)*np.clip((-y-.042)/.042,0,1)
  q[:,2]+=rho*.0041;q[:,0]+=rho*.002*np.sign(x);q[:,1]-=rho*.002
  bb=d['brow']['v'];bb[:,2]+=.001*np.cos((abs(bb[:,0])-.008)*54)
 s.face=part(d['face'],s.skin,'面部 • '+m.name,s.root,subs=2);s.parts.append(s.face)
 for k,n in [('brow','眉'),('lash','睫'),('teeth','齿')]:
  o=part(d[k],portrait(d[k]['texture'],k,key),n,s.root);s.parts.append(o)
 for j,sig in [('L',1),('R',-1)]:
  ar=d['eye'+j];pos=d['eye']*[sig,1,1]
  eye=part(ar,portrait(ar['texture'],'eye',key),'眼 • '+j,s.root,pos)
  s.eyes.append(eye)
 from complexion import sculpt
 sculpt(s)
 if groom:grooming(s);face_detail(s)
 return s
def morph(s,k,t,v):
 if k=='open' and hasattr(s,'tongue'):
  kf(s.tongue,'location',t,(0,s.ty+.014+.002*v,s.tz-.001-.0156*v))
 if k=='open' and hasattr(s,'chin'):
  kf(s.chin,'location',t,(0,.0071*v,-.0125*v))
 if k=='smile' and hasattr(s,'browhair'):
  kf(s.browhair,'location',t,(0,-.0003*v,.0026*v))
  kf(s.browhair,'scale',t,(1.+.067*v,1,1.-.085*v))
 for part in s.parts:
  keys=part.data.shape_keys
  if keys and (x:=keys.key_blocks.get(k)) is not None:kf(x,'value',t,v)
from groom import facial_hair as hairvolume
def grooming(s):
 key=s.key;m=s.m;head=s.root
 r=rng('headwear'+key);stage=pivot('束发 • '+m.name,head)
 if key=='tong':stage.scale=(.925,)*3
 from groom import temples
 temples(s,stage)
 from detail import nape
 nape(s)
 def wrap(name,z,w,sz,mat,slope=0,rr=.1):
  def fold(v,a,i):
   u=sin(a*3+1.7)*.001+sin(a*11-.6)*.00035
   return (v.x+u*sin(a),v.y-u*cos(a),v.z-.013*(1-cos(a))+slope*sin(a)+.0012*sin(a*3))
  return ring(name,[(z,.082+w,.108+w),(z+sz*.08,.085+w,.11+w),(z+sz*.68,.085+w,.11+w),(z+sz,.082+w,.107+w)],mat,stage,n=64,sub=1,jit=fold)
 if key=='tong':
  wrap('包髻',.086,0,.034,m.cap,.003)
  for sign in (-1,1):
   pp=(.042*sign,.019,.15)
   ell('双髻',pp,(.038,.044,.038),m.hair,stage)
   tor('扎髻',(.042*sign,.019,.137),.032,.004,m.dark,stage)
   cord('系带',[(.04*sign,.045,.14),(.055*sign,.096,.104),(.044*sign,.108,.06)],.003,m.cap,stage)
 elif key=='zhou':
  ring('布帕 • 风帽',[(.047,.089,.109),(.104,.096,.126),(.149,.086,.117),(.169,.036,.071,0,.018),(.167,.008,.021,0,.05)],m.cap,stage,n=48,sub=2,jit=lambda v,a,i:(v.x+.002*sin(a*8),v.y,v.z+(.03*cos(a) if i<2 else .002*sin(a*12))))
  for i in range(4):wrap('叠帕',.071+i*.009,.005-i*.0003,.024,m.dark if i==0 else m.cap,(1 if i%2 else -1)*.014)
  ell('绳扣',(0,.128,.079),(.046,.025,.033),m.dark,stage)
 else:
  # cloth caps with an angled crown and separate hem 
  H={'yu':.205,'ke':.186,'jin':.221}[key];powr={'yu':.59,'ke':.94,'jin':.46}[key]
  def fold(v,a,i):
   w=.0018*sin(a*7)+.001*sin(a*9+v.z*27)
   t=sat((v.z-.086)/(H-.086))
   u=lerp(1,powr,ease(t*1.9))
   x=v.x*max(.01,abs(sin(a)))**(u-1);y=(v.y-.012*t)*max(.01,abs(cos(a)))**(u-1)+.012*t
   return x+w*sin(a),y-w*cos(a),v.z+(.017*cos(a) if i==0 else t*(-.011*cos(a)+.002*sin(a*3)))
  ring('巾 • 素纱',[(.056,.085,.104),(.095,.087,.111),(.122,.086,.109),(.151,.081,.105,0,.008),(H-.009,.074,.089,0,.012),(H,.073,.088,0,.012),(H+.002,.025,.034,0,.012),(H-.004,.007,.012,0,.012)],m.cap,stage,n=64,sub=2,jit=fold)
  wrap('巾 • 勒额',.085,.008,.024,m.tape);wrap('巾 • 缘',.086,.009,.0043,m.cap)
  wrap('巾 • 褶一道',.100,.008,.008,m.cap,.003)
  for sign in (-1,1):
   z=.105;wd=.042 if key=='yu' else .031
   rows=[]
   for l in range(12):
    t=l/11;row=[]
    for i in range(6):
     u=i/5-.5;row.append((sign*(.041+t*.014+sin(t*8)*.009)+wd*u,.101+.027*sin(3.18*t)+.006*sin(6*u),z-t*(.175 if key!='jin' else .132)-u*.014))
    rows.append(row)
   solid(surf('垂带',rows,m.cap,stage,cycle=False,sub=1),.0022)
  if key=='ke':
   ell('巾前 • 素玉',(0,-.116,.1),(.009,.004,.012),m.jade,stage)
   ell('冠扣',(0,-.12,.101),.003,m.gilt,stage)
 hairvolume(s,stage)

