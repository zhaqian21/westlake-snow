# SPDX-License-Identifier: GPL-3.0-or-later
"""Dialogue, ambience and music. Recreate the five 48 kHz stems from the selected 24 kHz takes.
The cue times for the two speaking characters follow the Blender film. No voice conversion
or wordwise resynthesis is applied in post. All edits are in the quiet space between lines.
"""
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d,maximum_filter1d
from pathlib import Path
import os,json,hashlib,subprocess,sys,re,shutil,math,collections
root=Path(__file__).resolve().parents[1]
os.chdir(root)
from trio import bp,data,fade
h=48000
n=180*h
out=Path('voice/final')
out.mkdir(exist_ok=True,parents=True)
stems=out/'stems';stems.mkdir(exist_ok=True)
names=['01_Narration','02_Dialogue','03_Lake','04_Foley','05_Strings']
raw=Path('voice/raw')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text('utf-8-sig'))
script=read('master/speech.json')
def note(*s):print(*s,flush=True)
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf8')
# In and out points in the raw take, offset from subtitle-in for the first voiced syllable,
# active-voice reference RMS, optional breath trim. Spoken phrasing is never quantized.
cuts={
 1:('yuB',0,3.53,.105,.151),2:('yuB',3.58,4.96,.12,.142),3:('yuB',4.96,7.83,.17,.144),
 4:('t3g2',.36,2.875,.105,.143),
 5:('yuB_g02_t0',2.89,4.49,.16,.147),
 6:('t4g2',4.095,6.125,.12,.142),
 7:('t3g2',6.05,8.32,.17,.153),
 8:('yuB_g03_t1',.045,2.23,.075,.139),
 9:('yuB_g03_t1',2.26,5.919,.01,.144),
 10:('yuB_g03_t1',5.92,7.60,.235,.14),
 11:('t4g4',.02,1.52,.12,.138),
 12:('t4g4',1.88,4.48,.047,.143),
 13:('t4g4',4.70,6.58,.13,.145),
 14:('t4g4',6.65,9.155,.065,.143),
 15:('t4g4',9.28,12.08,.152,.141),
 16:('t3g5',.10,1.435,.16,.145),
 17:('t3g5',1.465,3.868,.134,.149),
 18:('t3g5',3.88,6.95,.186,.143),
 19:('yuB_g05_t0',6.28,8.40,.13,.139),
 20:('echo3',0,3.60,.195,.163),
 21:('t3g6',.06,1.56,.15,.145),
 22:('t3g6',1.61,4.48,.095,.143),
 23:('yuB_g07_t0',.12,1.687,.175,.146),
 24:('yuB_g07_t0',1.693,4.0,.12,.142),
 25:('t3g8',.155,1.564,.165,.139),
 26:('yuB_g08_t1',1.68,3.36,.21,.142),
 27:('zhouL',.24,5.54,.19,.127)}
# Track the actor directions and time codes. Only sound in this half-open region is used.
def fetch(k):
 f=raw/k;r=read(f.with_suffix('.json'));s=read(f.with_suffix('.sync.json'))
 assert r['sha256']==s['sha256']==sha(f.with_suffix('.wav'))
 return data(f.with_suffix('.wav')),r,s
def dB(v):return round(20*np.log10(max(1e-12,float(v))),2)
def measure(p):
 z=subprocess.run(['ffmpeg','-hide_banner','-nostats','-v','info','-threads','3','-i',str(p),'-af','ebur128=peak=true:framelog=verbose','-f','null','-'],capture_output=True,check=True)
 log=z.stderr.decode('utf8','replace').split('Summary:')[-1]
 def val(k):return float(re.search(k+r'\s+([-.\d]+)',log)[1])
 return dict(lufs=val('I:'),dbtp=val('Peak:'),range=val('LRA:'))
def stereo():return np.zeros((n,2),'f')
def voice(c,layer):
 i=c['id'];key,a,b,offset,rms=cuts[i];x,meta,sy=fetch(key)
 y=x[round(a*h):round(b*h)].astype('f')
 timing=next(t for t in sy['cues'] if t['id']==i)
 start=c['start']+offset-timing['start']+a
 trim=(2.42,2.63) if i==27 else None
 if trim:
  left=fade(y[:round((trim[0]-a)*h)],.003,.012)
  right=fade(y[round((trim[1]-a)*h):],.012,.015)
  y=np.concatenate([left,right])
 def place(t):return round(t-timing['start']+c['start']+offset-((trim[1]-trim[0]) if trim and t>trim[1] else 0),4)
 # The breaths are part of the take. Preserve them with a gentle filter and moderate sibilance reduction.
 talk=i in (20,27)
 pan=-.074 if i==20 else .100 if i==27 else 0.
 y=bp(y,81 if i==27 else 72,8050 if i==27 else 10200)
 y-=.17*bp(y,5200,9900)
 loud=np.mean(y[:len(y)//1920*1920].reshape(-1,1920)**2,axis=1)
 level=np.sqrt(np.mean(loud[loud>loud.max()*.021]))
 y*=rms/level
 y=fade(.94*np.tanh(y/.94),.010,.035)
 outpoint=round(start*h);stop=outpoint+len(y)
 assert 0<=outpoint<stop<n
 if i==20:
  assert abs(start-100.595)<.0001, start
 reflections=[(.021,.098),(.034,.063),(.079,.045)] if i==20 else [(.024,.035),(.128,.025)] if i==27 else [(.034,.022)]
 diffused=bp(y,165,4800)
 for ch in [0,1]:
  layer[outpoint:stop,ch]+=y*np.sqrt(1.+pan*(2*ch-1))
  for delay,amt in reflections:
   j=outpoint+round((delay+.003*ch)*h)
   layer[j:j+len(y),ch]+=diffused*amt
 chars=re.sub('[^\u3400-\u9fff]','',c['caption']);assert len(chars)==len(timing['chars'])
 timed=[dict(char=k,start=place(d['a']),end=place(d['b'])) for k,d in zip(chars,timing['chars'])]
 start0=place(timing['start']);end0=place(timing['end'])
 assert start0>=c['start']-.002 and end0<=c['end']+.30,(c['id'],start0,end0,c['end'])
 note(i,key,c['caption'],start0,end0,'peak',dB(np.abs(y).max()))
 return dict(id=i,text=c['caption'],actor=c['speaker'],take=key,take_hash=meta['sha256'],inpoint=a,outpoint=b,trim=trim,pcm_start=round(start,5),pcm_stop=stop/h,spoken_start=start0,spoken_end=end0,chars=timed)
def write(path,x):wavfile.write(path,h,np.rint(x.clip(-.9999,.9999)*32768).astype('<i2'))
def master():
 narration=stereo();dialogue=stereo()
 cues=[voice(c,dialogue if c['id'] in (20,27) else narration) for c in script]
 for u,v in zip(cues,cues[1:]):assert u['spoken_end']<v['spoken_start']
 # The two voices are mixed independently. In particular, the guest is the exact selected performance.
 approved=read('master/warm.json')
 guest=cues[19];assert guest['take']==approved['voice']=='echo3'
 for timed,mark in zip(guest['chars'],approved['marks']):
  assert mark['char']==timed['char'] and abs(mark['onset']-timed['start'])<.0001
  assert abs(mark['end']-timed['end'])<.0001
 beds=[data(Path('audio/stems')/(k+'.wav')) for k in names[2:]]
 assert all(x.shape==(n,2) for x in beds)
 beds[1]=data(Path("voice/04_Foley.wav"))
 layers=[narration,dialogue,*beds]
 mix=sum(layers)
 test=out/'audition.wav'
 write(test,mix)
 m=measure(test)
 target=-17.5
 gain=min(target-m['lufs'],-1.55-m['dbtp'],-1.4-dB(max(abs(q).max() for q in layers)))
 gain=round(gain,3)
 for layer in layers:layer*=10**(gain/20)
 mix=sum(layers)
 note('mix pass',m,'trim',gain)
 for z,track in zip(layers,names):write(stems/(track+'.wav'),z)
 dst=out/'Huxin_Mix.wav'
 write(dst,mix);after=measure(dst)
 save(out/'voice_edit.json',dict(language='zh',fps=24,rate=48000,seconds=180,method='Qwen3-TTS VoiceDesign + Base, forced alignment, manual edit by phrase',gain_db=gain,integrated=after,sha256=sha(dst),cues=cues))
 note('included',round(sum(t['spoken_end']-t['spoken_start'] for t in cues),3),'seconds',after)
 if '--commit' in sys.argv:
  assert after['dbtp']<=-1.2 and -19<=after['lufs']<=-16.5
  for file in [dst,out/'voice_edit.json',*stems.glob('*.wav')]:
   dest=Path('master')/file.relative_to(out);dest.parent.mkdir(exist_ok=True)
   tmp=dest.with_name('.'+dest.name+'.incoming')
   shutil.copy2(file,tmp);assert sha(tmp)==sha(file)
   os.replace(tmp,dest)
  note('premix and stems approved for conform')
if __name__=='__main__':master()
