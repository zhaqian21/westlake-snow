# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify each muxed AAC programme against the entire approved 48 kHz print master."""
from pathlib import Path
import os,subprocess,re,json,sys,hashlib
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate,correlation_lags
import conform as c
dest=Path('production/completion')
def sound(fn):
 props=c.read(fn.with_suffix('.video.json'))
 assert props['sha256']==c.digest(fn)
 assert props['audio_mix']==c.digest('master/Huxin_Mix.wav')
 assert props['subtitle']==c.digest('master/Huxin.ass')
 assert props['segments'][20]['file'].startswith('reel_2401')
 review=c.read(c.output/(props['segments'][20]['file'][:-4]+'.json'))
 assert review['sha256']==props['segments'][20]['sha256'] and review['source']=='camera/M6/reel_2401_2520.mp4'
 hz,x=wavfile.read('master/Huxin_Mix.wav')
 cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','3','-i',str(fn),'-map','0:a:0','-c:a','pcm_s16le','-f','s16le','-']
 y=np.frombuffer(subprocess.check_output(cmd),dtype='<i2').reshape(-1,2)
 assert hz==48000 and len(x)==8640000 and len(x)<=len(y)<=len(x)+1024
 h=hashlib.sha256(y.tobytes()).hexdigest()
 v=x.astype('f');u=y[:len(x)].astype('f')
 d=v-u
 snr=round(float(10*np.log10(np.sum(v*v,dtype=np.float64)/np.sum(d*d,dtype=np.float64))),3)
 score=float(np.sum(v*u,dtype=np.float64)/np.sqrt(np.sum(v*v,dtype=np.float64)*np.sum(u*u,dtype=np.float64)))
 assert score>=.997 and snr>=23
 lags=[]
 for q in c.read('master/voice_edit.json')['cues']:
  f=round(q['spoken_start']*hz)
  a=v[f:f+24000,0];b=u[f-500:f+24500,0]
  offset=int(correlate(b,a,mode='valid',method='fft').argmax())-500
  lags.append(offset)
 assert max(map(abs,lags))<2
 chapters=[q['tags']['title']for q in props['media']['chapters']]
 assert chapters==['初更','独往','相逢','三白','回舟']
 assert len(props['segments'])==36
 report=dict(file=fn.name,muxed_hash=props['sha256'],decoded_audio_sha256=h,seconds=180,expected_stereo_pcm_frames=len(x),decoder_samples=len(y),correlation=round(score,9),decoded_audio_snr_db=snr,offset_samples_per_spoken_cue=lags,chapters=chapters,guest_reel=review['source'],integrity='PASS')
 c.save(dest/(fn.stem+'-sound.json'),report)
 print('SOUND VERIFIED',fn.name,score,snr,'maximum offset',max(map(abs,lags)),flush=True)
 return report
if __name__=='__main__':
 res=[]
 for name in sys.argv[1:] or ['1080p','4K']:
  res.append(sound(Path('deliverables')/('Huxin_'+name+'.mp4')))
 assert len({r['decoded_audio_sha256']for r in res})==1
