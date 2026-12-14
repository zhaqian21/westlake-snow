# SPDX-License-Identifier: GPL-3.0-or-later
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
from pathlib import Path
rng=np.random.default_rng(422)
sr=48000
N=30*sr;t=np.arange(N)/sr;tau=2*np.pi
def note(midi):return 440*2**((midi-69)/12)
def filt(y,hz,band):
 return sosfilt(butter(3,hz,fs=sr,output='sos',btype=band),y,axis=0)
def color(t,lo,hi):
 return filt(rng.normal(size=len(t)),[lo,hi],'bandpass')
def fade(t,a,b):return np.clip((t-a)/(b-a),0,1)**2*(3-2*np.clip((t-a)/(b-a),0,1))
def normal(x):return x/np.sqrt(np.mean(x*x))
def balance(x,p):return x[:,None]*np.sqrt([1-p,1+p])
music=np.zeros((N,2),float)
def at(start,x,vol,pan):
 i=int(sr*start);dur=min(N-i,len(x));music[i:i+dur]+=balance(x[:dur]*vol,pan)
def string(start,mid,vel,pan=0,slide=0):
 tt=t[:sr*6];freq=note(mid)
 detune=.0032*np.exp(-tt/.037)+.0027*np.sin(tt*29)*fade(tt,.24,.91)+slide*fade(tt,.37,.69)
 phi=np.cumsum((1+detune)*freq*tau/sr)
 y=0.
 for i in range(1,19):
  r=1.00004*i**2
  q=.66*np.sin(i*1.03)+.34*np.sin(i*.57)
  a=(1.5*q/(i**1.09))*(1+.14*rng.normal())*(1+.76*np.exp(-((i*freq-830)/120)**2))
  e=np.exp(-tt*(1+.45*(freq/300)+i*.135+i*i*.023))
  ph=phi*i*np.sqrt(1+.000084*(i*i-1))+rng.uniform(-.18,.18)
  y+=a*e*(np.sin(ph)+.19*np.sin(ph*.9987+.62))
 y+=.186*normal(color(tt,800,4400))*np.exp(-tt*104)
 y+=.14*normal(color(tt,145,412))*np.exp(-tt*18)
 at(start,y*fade(tt,0,.005)*(1-fade(tt,4,5.98)),vel,pan)
def flute(start,seq,vel,pan):
 # pitches with glissando over the change of fingering
 dur=seq[-1][0]+.25;tt=t[:int(sr*dur)];midi=np.full_like(tt,seq[0][1],float)
 breath=fade(tt,0,.38)*(1-fade(tt,dur-.92,dur))
 for i,(s,p) in enumerate(seq):
  if i:
   f=fade(tt,s-.068,s+.042)
   midi=midi*(1-f)+f*p
   breath*=1-.19*np.exp(-((tt-s)/.083)**2)
 midi+=-.46*np.exp(-tt/.118)+.082*np.sin(tt*31-.3*np.sin(tt*.85))*fade(tt,.25,.86)+.044*np.sin(tt*6)
 ph=np.cumsum(tau*note(midi)/sr)
 a=normal(color(tt,812,3200))
 b=normal(color(tt,270,510))
 noise=normal(color(tt,3,7))
 y=(np.sin(ph)+.19*np.sin(2*ph+.16)+.134*np.sin(3*ph+.13)+.038*np.sin(4*ph-.41)+.014*np.sin(5*ph))
 y=.73*y*(.945+.039*noise)+a*(.026+.093*np.exp(-tt/.22))+.063*b
 at(start,y*breath,vel,pan)
# D gong. Phrases linked to the bridge, ascent, reveal and wake
for a in [(.97,50,.33,-.19),(1.12,57,.15,.21),(2.31,64,.19,.17),(3.79,66,.2,-.13,.026),(5.38,69,.12,.22),(6.61,57,.21,-.17),(6.76,62,.155,.03),(8.3,64,.12,.24),(10.7,54,.15,-.33),(11.06,61,.071,-.17,.05946),(12.56,57,.13,.17),(13.81,62,.2,-.11),(14.45,69,.113,.26),(15.23,73,.11,.23,-.05612),(15.93,71,.16,.31),(17.18,47,.21,-.27),(17.4,54,.115,.18),(18.96,62,.13,.24),(20.41,64,.12,-.11),(21.96,45,.18,-.22),(22.17,57,.123,.11),(23.43,66,.18,.05),(24.2,64,.15,.19),(25.68,50,.24,-.13),(25.86,57,.12,.15),(26.05,62,.18,-.02),(27.34,74,.048,.23)]:
 string(*a)
flute(6.14,[(0,69),(1.56,71),(2.56,69),(3.12,66),(4.81,64),(6.6,64)],.124,.14)
flute(16.36,[(0,66),(1.44,69),(2.79,74),(4.45,71),(5.26,69),(6.86,66),(7.83,64),(9.3,62),(11.35,62)],.107,-.18)
for start,dur,a,b in [(0,9,38,45),(5,11,42,50),(11,9,38,45),(15,10,35,42),(20,8,33,45),(23,7,38,50)]:
 tt=t[:sr*dur]
 for pitch in [a,b]:
  for pan in [-.57,.57]:
   ph=tau*tt*note(pitch)*(1+.003*pan)
   y=(np.sin(ph)+.53*np.sin(ph*2.001+.17)+.25*np.sin(ph*3.001))+np.sin(ph*.998-.216)
   y*=fade(tt,0,dur*.39)*(1-fade(tt,dur*.53,dur))
   at(start,y,.0145,pan)
for k in range(2):
 tt=t[:sr*4];ir=rng.normal(size=len(tt))*np.exp(-tt*2.54)*fade(tt,.025,.082)
 ir=filt(ir,5910,'lowpass');ir=filt(ir,184,'highpass');ir/=np.linalg.norm(ir)
 wet=fftconvolve(music[:,k]*.7+music[:,1-k]*.3,ir)[:N];music[:,k]+=.37*wet
def field(name,start,dur):
 rate,y=wavfile.read('work/'+name+'.wav')
 x=y[round(sr*start):round(sr*(start+dur))].astype(float)/32768
 return normal(filt(filt(x,78,'highpass'),9800,'lowpass'))
shore=field('Mick_',13,30)
forest=field('xkeril',3,30)
far=field('Magnesus',2,22)
wind=np.column_stack([normal(color(t,110,490))+.21*normal(color(t,650,2460)) for k in range(2)])
scene=shore*(.031-.024*fade(t,4,16)+.007*fade(t,22,26))[:,None]
scene+=forest*(.003+.004*np.cos(t*.44)**4)[:,None]
tw=t[:len(far)]
scene[6*sr:6*sr+len(far)]+=far*(.008*fade(tw,0,3)*(1-fade(tw,16,21)))[:,None]
scene+=wind*(.005+.009*fade(t,3,21)+.0025*np.sin(t*1.17))[:,None]
y=(music*.765+scene)*fade(t,0,.75)[:,None]*(1-fade(t,27.24,29.996))[:,None]
y=np.tanh(y*1.78)*.728
print('RMS',20*np.log10(np.std(y)),'Peak',20*np.log10(np.max(abs(y))))
wavfile.write('delivery/Morning.wav',sr,np.int16(y*32767))
for k,v in [('score',music),('atmos',scene)]:wavfile.write('work/'+k+'.wav',sr,np.int16(32767*v.clip(-1,1)))

