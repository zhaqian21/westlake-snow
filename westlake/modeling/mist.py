# SPDX-License-Identifier: GPL-3.0-or-later
group('10  |  山岚 • Morning mist')
def cloud(name,pos,dim,rate,offset):
 m=base(name,(.75,.83,.936));m.cycles.volume_sampling='DISTANCE'
 m.cycles.volume_step_rate=3.5
 o=box(name,pos,dim,m)
 sh=Shade(m)
 # smoothly taper the bounded fog to zero in every direction
 rel=sh.v('SUBTRACT',sh.co.outputs['Generated'],.5,0)
 rad=sh.v('LENGTH',rel,None,1)
 vol=sh.ramp(rad,.494,.25,2)
 pn=sh.n('VectorMath',-1,'微风 • Airflow');pn.operation='ADD';sh.set(pn,0,sh.P)
 for f in [1,720]:
  pn.inputs[1].default_value=(f*.026+offset,-f*.008,0);pn.inputs[1].keyframe_insert(data_path='default_value',frame=f)
 lin(sh.T)
 p=sh.v('MULTIPLY',pn.outputs[0],(.009,.014,.069),0)
 layer=sh.ramp(sh.noise(p,1,3),.348,.695)
 factor=sh.math('MULTIPLY',sh.math('MULTIPLY',layer,vol,5),rate,6)
 fog=sh.n('VolumePrincipled',9,'晨雾 • Scattering')
 sh.set(fog,'Density',factor);sh.set(fog,'Color',(.81,.91,1));sh.set(fog,'Anisotropy',.34)
 sh.set(fog,'Emission Color',(.82,.867,.956));sh.set(fog,'Emission Strength',sh.math('MULTIPLY',factor,.34,7))
 sh.set(sh.out,'Volume',fog.outputs[0])
cloud('北里湖 • 薄雾',(-420,240,5),(1280,360,45),.005,0)
cloud('泼墨 • 山岚',(-1050,520,30),(2200,500,112),.0034,493)
cloud('平湖 • 晓烟',(-467,-116,2),(770,145,23),.0036,262)
s.cycles.volume_max_steps=48;s.cycles.volume_step_rate=4.0
