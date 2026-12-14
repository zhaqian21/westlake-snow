# SPDX-License-Identifier: GPL-3.0-or-later
"""Stable facial capillaries, lip colour, fine creases and beard shadow.
Three scalar fields are painted from the neutral 3D face landmarks for each role.
No projection from a photograph, all image data are generated and embedded."""
from core import *
def sculpt(s):
 key=s.key;data=s.d;role=s.m.name
 matte=s.skin.copy();matte.name='肤色与肌理 • '+role
 s.face.data.materials[0]=matte
 t,p=tp(matte)
 me=s.face.data
 v=data['face']['v'];ex,ey,ez=data['eye']
 # Store coordinates on vertices before facial poses and Catmull-Clark.
 name='表情前 • 面部坐标'
 attr=me.attributes.new(name,'FLOAT_VECTOR','POINT')
 uv=np.zeros_like(v,dtype=np.float32);uv[:,0]=v[:,0]/.176+.5;uv[:,1]=v[:,2]/.188+.5
 uv[:,2]=np.clip((-v[:,1]-.024)/.039,0,1)
 attr.data.foreach_set('vector',uv.ravel())
 age={'yu':.34,'ke':.88,'jin':.26,'zhou':1.,'tong':.015}[key]
 # All features are registered relative to the base mesh's eye and lip centres in metres.
 w=h=1024
 zz,x=np.mgrid[0:h,0:w].astype('f')
 x=(x+.5-w/2)*(.176/w);z=(zz+.5-h/2)*(.188/h);a=np.abs(x)
 rs=np.random.default_rng(3815+ord(key[0])+len(key)*72)
 def gauss(x,w):return np.exp(-np.square(x/w))
 def spot(a0,z0,w,h):return gauss(a-a0,w)*gauss(z-z0,h)
 rip=.00017*np.sin(256*x+473*z)+.00009*np.sin(1837*x-1133*z)+.00009*np.cos(4682*x+3220*z)+.00016*np.sin(734*z-365*x)
 z0={'ke':-.0344,'yu':-.0302,'zhou':-.0356,'jin':-.0302,'tong':-.027}[key]
 # Cylindrical falloff at the corners of the mouth.
 edge=z0-.0012*np.cos(166*x)+.00105*(a/.023)**2+.00058*np.sin(122*x)
 lips=gauss(z-edge,.0058)*np.exp(-((a/.0224)**6))
 philtrum=spot(.0034,-.019,.0018,.0055)
 cheek=spot(.041,ez-.024,.022,.019)
 nose=spot(.0,.002,.014,.009)*.97
 eyelid=spot(ex,ez-.002,.018,.008)
 below=spot(ex,ez-.010,.013,.0054)
 colour=.39*cheek+.72*lips+.21*eyelid+.55*nose+.11*philtrum+.14*spot(.017,.000,.012,.019)
 lay=spot(.031,-.017,.017,.039)
 dark=.14*eyelid+.069*below+.10*spot(.01,.023,.0082,.018)+.11*spot(.051,ez-.008,.016,.018)+.085*spot(.017,-.007,.004,.004)+.055*philtrum
 if key!='tong':
  fc={'ke':.035,'zhou':.039,'yu':.023,'jin':.026}[key]
  dark+=.32*gauss(x,fc)*gauss(z-z0+.029,.02)+.225*spot(.015,z0+.015,.011,.006)
  dark+=.072*spot(.05,-.025,.012,.032)
 valley=np.zeros_like(x);ridge=np.zeros_like(x)
 def groove(dist,sig,weight,contrast):
  nonlocal valley,ridge,dark
  q=gauss(dist,sig)*weight;valley+=q;ridge+=gauss(dist+sig*1.6,sig*1.33)*weight*.66
  dark+=contrast*q
 # Lower orbit and faint secondary fold
 off=.0026*((a-ex)/.014)**2+.00115*np.sin(x*78)
 groove(z-ez+.0088-off+rip,.00087,gauss(a-ex,.013)*(.36+.56*age),.148)
 groove(z-ez+.0121-off+rip,.00048,gauss(a-ex+.001,.012)*age,.16)
 groove(z-ez+.0134-.0017*((a-ex)/.017)**2+rip,.0023,gauss(a-ex,.012)*age*.53,.154)
 groove(z-ez-.00487+.002*((a-ex)/.013)**2+rip,.00064,gauss(a-ex,.014)*(.35+.4*age),.174)
 # Laugh lines outside the eyelids, thin and irregular instead of engraved
 for j,(sl,dz) in enumerate([(.29,.0024),(-.036,-.00092),(-.39,-.0027),(-.51,-.0047)]):
  dist=z-ez-(a-ex-.015)*sl-dz+rip*1.79+.00077*np.sin(x*300+j*1.1)
  mask=gauss(a-ex-.023,.0086)*np.clip((a-ex-.011)*210,0,1)
  groove(dist,.00047,mask*(age**1.2)*(.62 if j<3 else .33),.25)
 # Curves from the nostril around the outside of the lip.
 fold=.0154-.454*z-.0047*np.square((z+.011)/.033)
 groove(a-fold-.00161+rip,.00113,gauss(z+.02,.019)*(.21+.72*age),.233)
 groove(a-fold-.0023+rip,.00328,gauss(z+.022,.024)*(.34+.36*age),.084)
 # Forehead folds stop before the temples.
 for i in range(3):
  m=gauss(x+.002*i,.038+i*.002)
  cur=.008*(x/.045)**2+.0015*np.cos(152*x+.7*i)
  groove(z-ez-.026-i*.008+cur+rip*1.7,.00049,m*(age**1.5)*.53,.20)
 # Scattered sun flecks; work on tiny subregions rather than the entire texture.
 for i in range(int(160+750*age)):
  xp=rs.uniform(-.069,.069);zp=rs.uniform(-.056,.078)
  if abs(xp)<.019 and zp<.018:continue
  ix=int(w*(xp/.176+.5));iz=int(h*(zp/.188+.5))
  sub=np.s_[iz-11:iz+12,ix-11:ix+12]
  rad=rs.uniform(.00023,.00087)
  dot=gauss(x[sub]-xp,rad)*gauss(z[sub]-zp,rad*rs.uniform(.54,1.32))
  dark[sub]+=dot*rs.uniform(.026,.143)*(.53+.74*age)
 vgrain=rs.normal(0,1,x.shape).astype('f')
 height=.53-.30*valley+.25*ridge+vgrain*.06
 img=np.stack([np.clip(colour+.045*lay,.0,1),np.clip(dark+.015*vgrain,0,.96),np.clip(height,.006,.996),np.ones_like(x)],axis=-1)
 texture=D.images.new('表情纹理 • '+role,width=w,height=h,alpha=False)
 texture.colorspace_settings.name='Non-Color';texture.pixels.foreach_set(img.astype('f').ravel());texture.update();texture.pack()
 co=node(t,'ShaderNodeAttribute',-1950,1620,attribute_name=name)
 coords=node(t,'ShaderNodeSeparateXYZ',-1435,1816);send(t,co.outputs['Vector'],coords,0)
 im=node(t,'ShaderNodeTexImage',-1666,1524,image=texture);im.extension='EXTEND'
 send(t,co.outputs['Vector'],im,0)
 split=node(t,'ShaderNodeSeparateXYZ',-1310,1524);send(t,im.outputs[0],split,0)
 tone0,depth0,height=split.outputs[0:3]
 fac=coords.outputs['Z']
 red=mathnode(t,'MULTIPLY',tone0,fac,-1030,1750)
 dep=mathnode(t,'MULTIPLY',depth0,fac,-1030,1576)
 old=p.inputs['Base Color'].links[0].from_socket
 a=mix(t,old,(1.061,.615,.62,1.),red,'MULTIPLY',-740,1604)
 b=mix(t,a,(.242,.166,.177,1.),dep,'MULTIPLY',-387,1604)
 send(t,b,p,'Base Color')
 prev=p.inputs['Normal'].links[0].from_socket
 layer=bump(t,p,height,.00082,.85,86,1320)
 send(t,prev,layer,'Normal');send(t,fac,layer,'Strength')
 send(t,.148 if key in ('yu','jin','tong') else .094,p,'Subsurface Weight')
 send(t,.0021,p,'Subsurface Scale')
 p.location.x=456;t.nodes.get('Material Output').location.x=881

