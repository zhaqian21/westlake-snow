# SPDX-License-Identifier: GPL-3.0-or-later
"""Procedural foley and field recordings for Huxin, stereo 48 kHz."""
import os,json,math,sys
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
root=Path(__file__).resolve().parents[1]
sr=48000;duration=180;N=duration*sr
rng=np.random.default_rng(4723)
def timebase(L):return np.arange(round(L*sr))/sr
def norm(x,amp=1):return (x*amp/max(.000001,np.max(np.abs(x)))).astype('f')
def filt(x,lo=35,hi=13600):
 return signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',fs=sr,output='sos'),x,axis=0).astype('f')
def envelope(n,fade=.05,end=.18):
 x=np.ones(n,'f')
 a,b=min(round(fade*sr),n//2),min(round(end*sr),n//2)
 if a:x[:a]=np.sin(np.linspace(0,np.pi/2,a))**2
 if b:x[-b:]=np.cos(np.linspace(0,np.pi/2,b))**2
 return x
def air(length,lo,hi):return norm(filt(rng.normal(size=round(sr*length)).astype('f'),lo,hi))
def add(track,t,sound,amp,pan=0,fade=.009,end=.091):
 start=round(sr*t);x=sound[:N-start].astype('f').copy()
 if len(x)<1:return
 level=amp*envelope(len(x),fade,end)
 if x.ndim==1:x=x[:,None]
 track[start:start+len(x)]+=x*level[:,None]*np.sqrt([1-pan,1+pan])
def get(file):
 fs,x=wavfile.read(file);x=x/32768 if x.dtype==np.int16 else x
 if fs!=sr:x=signal.resample_poly(x,sr//math.gcd(sr,fs),fs//math.gcd(sr,fs),axis=0)
 return np.float32(x)
cache={}
def sfx(name,start,L,lo=64,hi=9400,rate=1.):
 if name not in cache:cache[name]=get(root/('test/'+name+'.wav'))
 x=cache[name][round(start*sr):round((start+L*rate)*sr)]
 if rate!=1.:x=signal.resample_poly(x,100,round(100*rate))
 return norm(filt(x,lo,hi))
def room(x,tail=.35):
 a=timebase(tail);ir=air(tail,160,5820)*np.exp(-6.5*a/tail)
 ir[:916]=0
 for t,s in [(.0223,.81),(.0385,-.64),(.0643,.43),(.086,-.37)]:ir[round(sr*t)]+=s
 return signal.fftconvolve(x,ir.astype('f'))/np.sqrt(np.sum(ir**2))
def track():return np.zeros((N,2),'f')
def db(x):return 10*np.log10(max(1e-12,float(np.mean(x**2))))
def modal(length,notes,decay,power,drift=.0):
 t=timebase(length);x=np.zeros(len(t))
 for i,(f,d,p) in enumerate(zip(notes,decay,power)):
  x+=np.sin(2*np.pi*t*f+drift*np.cos(1.4*t)+.37*i)*np.exp(-t/d)*p
 return norm(x)
def effects():
 tr=track()
 # distant city watch, followed by a breath of silence
 g=modal(4.23,[167,168.5,248,368,473,628,968,2156],[1.51,1.36,1.116,1.41,.86,.69,.66,.19],[.32,.28,.09,.58,.21,.31,.28,.081],.016)
 add(tr,13.21,g,.113,-.18,.042,1.14)
 add(tr,13.34,room(g,1.25),.039,.33,.014,1.2)
 # snow, earth and step boards
 for i,t in enumerate([23.76,24.32,24.88,25.55,26.41,27.34,85.9,86.6,*np.arange(87.,89.49,.308),*np.arange(89.78,94.61,.478),*np.arange(148.04,150.01,.35),*np.arange(150.09,152.17,.25625),152.51,153.24]):
  a=rng.choice([1.13,3.28,5.36,6.73,9.46])
  x=sfx('step',a,.27,102,4847,rng.uniform(.82,.93))
  add(tr,t,x,.053 if 86<t<92 or 149<t<152 else .034,rng.uniform(-.17,.14),.017,.087)
  if i%2:
   y=sfx('foot',8.233,.29,82,4270,rng.uniform(.77,.949))
   add(tr,t+.016,y,.041,-.12)
 for t in (21.4,23.33,24.78,26.6,28.63,34.12,36.,38.87,85.48,86.75,94.,98.7,103.88,105.1,106.43,107.66,108.31,109.68,110.43,111.28,114.38,116.,117.85,119.37,122.55,125.84,127.49,131.31,133.42,135.64,137.55,139.71,143.3,144.83,146.81,150.12,152.31,153.36,155.59,158.44,160.27,167.48):
  dur=rng.uniform(.205,.53)
  x=sfx('coat',rng.uniform(.43,26.13),dur,89,rng.uniform(2100,5100),rng.uniform(.68,1.12))
  add(tr,t,x,rng.uniform(.010,.025)*(1.26 if 105<t<109 or 22<t<24 else 1),rng.uniform(-.32,.29),.077,.164)
 # Fibres slipping over wood and stone as the eye of the line comes free.
 for t,L in [(29.235,.66),(153.923,.45)]:
  q=air(L,390,3280)
  x=timebase(L)
  pulse=.58+.28*np.cos(2*np.pi*41*x)+.133*np.sin(2*np.pi*x*(127.+51*x))
  add(tr,t,q*pulse,.036,-.16,.07,.19)
  add(tr,t+.161,sfx('coat',4.17,.358,180,3210,.667),.047,-.22,.013,.11)
  add(tr,t+L-.03,modal(.42,[227,337,697],[.102,.059,.028],[.52,.18,.079]),.022,-.16,.005,.14)
 # stern pressure, wood, and natural lake drips
 for t in (26.5,27.37,28.91,30.47,83.71,85.29,86.32,152.16,153.17,154.96):
  a=sfx('boat',7.694,.42,75,3468,.88)
  add(tr,t,a,rng.uniform(.042,.078),.06,.016,.13)
  wood=modal(.63,[104,361,501,677],[.13,.077,.056,.044],[.61,.31,.17,.15])
  add(tr,t+.228,wood,.049,-.19)
 for i,t in enumerate([*np.arange(30.,53.5,3.17),80.29,83.26,*np.arange(155.18,179.2,3.17)]):
  # one quiet stroke and a smaller backwash
  level=np.interp(t,[28,35,44,57,79,80,85,156,161,169,175,179],[.104,.119,.067,.031,.03,.112,.088,.121,.049,.088,.083,.038])
  x=sfx('scull',rng.uniform(.08,.81),rng.uniform(1.1,1.9),74,4130,rng.uniform(.79,1.12))
  add(tr,t,x,level*(.69 if t<47 or t>80 else .41),-.16,.122,.211)
  y=sfx('boat',8.05,1.32,82,4260,rng.uniform(.84,1.17))
  add(tr,t+1.456,y,level*.34,.22,.19,.29)
 for t in [34.69,35.36,36.19]:
  add(tr,t,air(.055,1400,8000),.037,.21,.001,.034)
 # simmer is audible before the reveal
 for i,t in enumerate([84.01,102.84,121.296,139.891]):
  x=sfx('boil',1.4,min(20.32,148.4-t),180,6510,.874)
  g=np.interp(t+np.arange(len(x))/sr,[84,88,94,96,99,104,113,118,130,139,145,148],[.015,.031,.056,.091,.034,.025,.036,.022,.026,.019,.013,0])
  add(tr,t,x*g,.91,.147,.81,.89)
 # A separate section of each recording for each pour, with different drips.
 for t,span,src,q,rate,vol,drip in [
  (112.24,1.54,1.59,2.37,1.015,.058,5.60),
  (120.38,1.48,3.11,1.06,.926,.04,5.185),
  (129.35,1.41,3.822,3.28,.963,.054,5.105)]:
  x=sfx('liquid',src,span,206,7850,rate)
  add(tr,t,x,vol,.045,.045,.142)
  small=sfx('pour',q,span-.125,175,4350,rate*.956)
  add(tr,t+.041,small,.019 if q>2 else .026,-.09,.162,.173)
  add(tr,t+span+.034,sfx('liquid',drip,.31,450,6710,rate),.019 if q!=1.06 else .025,.095,.002,.13)
 # Contact of the foot on the mat, a short ring damped by the fingers and a secondary tap.
 def rest(t,level,f,ring,pan,mat):
  a=modal(.24,np.array([188,332,519,1033])*f,[.029,.021,.019,.011],[.45,.71,.27,.19])
  add(tr,t,a,level*.73,pan,.00065,.09)
  b=modal(.38,np.array([1806,1889,3197,4827,4922,5811,7372])*f,[.053,.036,.031,.045,.047,.018,.011],[.28,.24,.46,.29,.18,.17,.26])
  add(tr,t+.0003,b,level*ring,pan,.00041,.1)
  xx=timebase(.18)
  flick=air(.18,477,5560)*np.exp(-xx*141)
  add(tr,t,norm(flick),level*.71,pan,.0003,.028)
  add(tr,t+.028,room(np.pad(a,(0,len(b)-len(a)))+b*ring,.22),level*.071,-pan,.002,.07)
  tap=sfx('coat',mat,.178,690,5870,.96)
  add(tr,t-.081,tap,level*.37,pan,.048,.071)
 for row in [(94.995,.013,.82,.24,-.13,7.31),(111.715,.037,1.02,.37,.05,2.95),(114.216,.017,1.08,.16,.095,7.38),(119.82,.027,.844,.22,.006,8.99),(121.992,.015,.97,.14,.05,7.91),(129.39,.016,.842,.24,.118,3.67),(137.116,.075,.977,.59,-.026,9.02),(137.188,.016,1.011,.25,-.016,2.37)]:
  rest(*row)
 for t in [118.12,127.25,135.32]:
  add(tr,t,air(.281,330,1317),.013,.02,.068,.173)
 return tr
if __name__=='__main__':
 rng.bit_generator.state={'bit_generator':'PCG64','state':{'state':147140798727945707169388124597234423870,'inc':218346043666314719980401072202244002247},'has_uint32':0,'uinteger':0}
 tr=effects()*.9585493932609882
 wavfile.write(root/'voice/04_Foley.wav',sr,np.rint(tr*32768).astype('<i2'))

