# SPDX-License-Identifier: GPL-3.0-or-later
"""Short audition using the same lake, stove and boat tracks as the picture."""
from pathlib import Path
from scipy.io import wavfile
from scipy import signal
import numpy as np,os,subprocess,sys
r=Path(__file__).resolve().parents[1];os.chdir(r)
h=48000
def data(p):
 fs,x=wavfile.read(p)
 x=x.astype('f')/(32768 if x.dtype==np.int16 else 2147483648)
 if fs==24000:x=signal.resample_poly(x,2,1,axis=0)
 else:assert fs==h
 return x
def bg(a,t):
 i=round(a*h);n=round(t*h)
 beds=[data(f)[i:i+n] for f in sorted(Path('audio/stems').glob('*.wav'))[2:]]
 if a<103.94 and a+t>103.62:
  beds[1]*=np.interp(a+np.arange(n)/h,[103.52,103.655,103.93,104.28],[1.,.055,.055,1.])[:,None]
 return sum(beds)
def bp(y,a,b):return signal.sosfilt(signal.butter(2,(a,b),'bandpass',fs=h,output='sos'),y)
def fade(y,lead,tail):
 a,b=round(lead*h),round(tail*h)
 v=np.ones(len(y))
 v[:a]=np.sin(np.linspace(0,np.pi/2,a))**2;v[-b:]=np.cos(np.linspace(0,np.pi/2,b))**2
 return y*v if y.ndim==1 else y*v[:,None]
def take(d,name,a,b,t,lev=.14,pan=0,room=0,skip=None):
 x=data('voice/raw/'+name+'.wav')[round(a*h):round(b*h)]
 if skip:
  l,j=skip
  x=np.r_[fade(x[:round(l*h)],.002,.012),fade(x[round(j*h):],.012,.01)]
 x=bp(x,72 if room!=2 else 81,10200 if room!=2 else 8050)
 x=x-.17*bp(x,5200,9900)
 loud=np.mean(x[:len(x)//1920*1920].reshape(-1,1920)**2,axis=1)
 x*=lev/np.sqrt(np.mean(loud[loud>np.max(loud)*.021]))
 x=fade(.94*np.tanh(x/.94),.01,.035)
 t0=round(t*h)
 for ch in [0,1]:
  d[t0:t0+len(x),ch]+=x*np.sqrt(1+pan*(2*ch-1))
  for delay,amt in ([(.021,.098),(.034,.063),(.079,.045)]if room==1 else [(.024,.035),(.128,.025)]if room==2 else [(.034,.022)]):
   i=t0+round((delay+.003*ch)*h)
   d[i:i+len(x),ch]+=bp(x,165,4800)*amt
def combine(parts,p):
 y=np.vstack([fade(q,.22,.48) for q in parts])
 p=Path(p);wavfile.write(p.with_suffix('.wav'),h,np.round(y*(32767*min(1.08,.8/np.max(abs(y))))).astype(np.int16))
 subprocess.run(['ffmpeg','-hide_banner','-v','error','-y','-i',str(p.with_suffix('.wav')),'-c:a','libmp3lame','-b:a','256k','-metadata','title=湖心亭看雪 · 三人试音',str(p)],check=True)
 print(p,len(y)/h)
if __name__=='__main__':
 d=bg(.7,12.2)
 take(d,'yuB',0,3.53,.975,.151)
 take(d,'yuB',3.58,4.96,6.44,.14)
 take(d,'yuB',4.96,7.83,8.58,.144)
 e=bg(97.65,7.83)
 take(e,'yuB_g05_t0',6.28,8.4,.62,.139)
 take(e,'keC',0,3.04,3.775,.176,-.074,1)
 f=bg(156.92,9.92)
 take(f,'yuB_g08_t1',1.68,3.36,.36,.142)
 take(f,'zhouL',.24,5.5,4.07,.127,.10,2,(2.18,2.39))
 combine([d,e,f],'deliverables/Huxin_ThreeVoices.mp3')

