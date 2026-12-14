# SPDX-License-Identifier: GPL-3.0-or-later
"""Local-only Mandarin dialogue service for the three synthetic voices in Huxin.
Start in the supplied TTS environment. No network calls or real-person reference voices."""
import os,sys,math,hashlib,threading,time,uuid,json,re,traceback,zipfile,fcntl
from pathlib import Path
from http.server import ThreadingHTTPServer,BaseHTTPRequestHandler
here=Path(__file__).resolve().parent
os.chdir(here)
cast=here/'takes'
out=here/'live';out.mkdir(exist_ok=True)
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
roles={'yu':'yuB','ke':'echo3','zhou':'zhouL'}
pinned={'yuB':'76000ca1f83e9a310f731d26a0671bba6ece5e62d6b1bcb9183871b6e66dda96','echo3':'447299d6fac745f5b9d4394bef48cd2ded9d70952794cecc7dbb9809a95d2fb0','zhouL':'1e62361ce5ea7d3c61d6bb1919f50f776154199390b45cfcbba252d8e106781c'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(d):return json.dumps(d,ensure_ascii=False,indent=2).encode('utf8')
def note(*x):print(time.strftime('%Y-%m-%d %H:%M:%S'),*x,flush=True)
lock=threading.Lock()
stats=dict(ready=False,device=None,port=8765,pid=os.getpid(),roles=roles,models=[],requests=0,sample_rate=24000,endpoint='/speak',phase='boot')
models={};presets={}
def startup():
 global torch,np,sf
 import torch,soundfile as sf,numpy as np
 from qwen_tts import Qwen3TTSModel
 from qwen_asr import Qwen3ForcedAligner
 torch.set_num_threads(2)
 assert torch.cuda.is_available()
 stats.update(device=torch.cuda.get_device_name(0))
 for f in pinned:
  assert sha(cast/(f+'.wav'))==pinned[f],f
 args=dict(dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,device_map='cuda:0',attn_implementation='sdpa')
 for mode,typ in [('base',Qwen3TTSModel),('align',Qwen3ForcedAligner),('design',Qwen3TTSModel)]:
  stats.update(phase='loading '+mode)
  note('Loading',mode)
  models[mode]=typ.from_pretrained(str(here/'models'/mode),**args)
  stats['models'].append(mode)
  stats.update(vram_mib=round(torch.cuda.memory_allocated()/1048576))
  note(mode,stats['vram_mib'],'MiB')
 stats.update(phase='voice prompts')
 with torch.inference_mode():
  for actor,name in roles.items():
   data=json.loads((cast/(name+'.json')).read_text('utf-8-sig'))
   assert data['sha256']==pinned[name]
   presets[actor]=models['base'].create_voice_clone_prompt(ref_audio=str(cast/(name+'.wav')),ref_text=data['text'],x_vector_only_mode=False)
   note('character',actor,name)
 stats.update(ready=True,phase='idle',vram_mib=round(torch.cuda.memory_allocated()/1048576))
 note('READY',stats)
def render(q):
 if not isinstance(q,dict):raise ValueError('JSON object required')
 text=q.get('text',q.get('input',''))
 role=q.get('role',q.get('voice','yu'));direction=q.get('direction','')
 if role not in roles:raise ValueError('role must be yu, ke or zhou')
 if not isinstance(text,str) or not 1<=len(text.strip())<=96 or not re.search('[\u3400-\u9fff]',text):raise ValueError('1–96 characters of Mandarin text')
 if not isinstance(direction,str) or len(direction)>400:raise ValueError('invalid direction')
 if direction and q.get('mode')!='design':raise ValueError('direction requires explicit mode=design for a new voice')
 temp=float(q.get('temperature',.76));seed=int(q.get('seed',int.from_bytes(os.urandom(4),'little')%2147483647))
 if not .3<=temp<=1.2 or not 0<=seed<2**31:raise ValueError('out of range')
 tag=role+'_'+uuid.uuid4().hex[:16]
 dst=out/(tag+'.wav');meta=dst.with_suffix('.json')
 t=time.monotonic();stats.update(phase='generating '+role)
 torch.manual_seed(seed);np.random.seed(seed)
 cfg=dict(temperature=temp,top_k=43,top_p=.943,repetition_penalty=1.052,subtalker_dosample=True,subtalker_top_k=42,subtalker_top_p=.974,subtalker_temperature=.84,max_new_tokens=min(890,64+len(text)*9))
 with torch.inference_mode():
  req=dict(text=[text],language=['Chinese'],**cfg)
  if direction:
   waves,h=models['design'].generate_voice_design(instruct=[direction],**req)
  else:
   waves,h=models['base'].generate_voice_clone(voice_clone_prompt=presets[role],non_streaming_mode=False,**req)
  y=np.asarray(waves[0],dtype='f').ravel()
  if h!=24000 or len(y)<.22*h or not np.isfinite(y).all() or abs(y).max()<.001:raise RuntimeError('bad waveform')
  y*=min(1.,.906/float(abs(y).max()))
  sf.write(dst,y,h,subtype='PCM_16')
  marks=[]
  if q.get('align',True):
   stats.update(phase='alignment')
   a=models['align'].align(audio=[str(dst)],text=[text],language=['Chinese'])[0]
   marks=[dict(char=x.text,a=round(float(x.start_time),4),b=round(float(x.end_time),4)) for x in a]
  torch.cuda.synchronize()
 chars=lambda t:re.sub('[^\u3400-\u9fff]','',t)
 info=dict(name=tag,actor=role,text=text,reference=roles[role] if not direction else None,method='design' if direction else 'base',direction=direction,seed=seed,config=cfg,sample_rate=h,seconds=round(len(y)/h,5),latency_s=round(time.monotonic()-t,3),sha256=sha(dst),file='live/'+dst.name,marks=marks,alignment_ok=bool(marks) and chars(''.join(m['char'] for m in marks))==chars(text))
 meta.write_bytes(enc(info))
 with zipfile.ZipFile(here/(tag+'.zip'),'w',compression=zipfile.ZIP_DEFLATED) as z:
  z.write(dst,dst.name);z.write(meta,meta.name)
 stats.update(requests=stats['requests']+1,last=tag,vram_mib=round(torch.cuda.memory_allocated()/1048576))
 note('wrote',tag,info['seconds'],'s',info['latency_s'],'s wall',len(marks),'marks')
 return info,dst
class Handle(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def send(self,code,data,wav=False):
  b=data if wav else enc(data)
  self.send_response(code);self.send_header('Content-Type','audio/wav' if wav else 'application/json; charset=utf-8')
  self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store');self.end_headers()
  try:self.wfile.write(b)
  except (ConnectionResetError,BrokenPipeError):pass
 def do_GET(self):
  if self.path in ['/health','/voices']:return self.send(200,dict(stats,busy=lock.locked()))
  return self.send(404,{'error':'unknown path'})
 def do_POST(self):
  if self.path not in ['/speak','/v1/audio/speech']:return self.send(404,{'error':'unknown path'})
  if self.headers.get_content_type()!='application/json':return self.send(415,{'error':'expected application/json'})
  if not stats['ready']:return self.send(503,{'error':'loading'})
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<8192:raise ValueError('size')
   req=json.loads(self.rfile.read(n))
  except (ValueError,TypeError):return self.send(400,{'error':'invalid JSON'})
  if not lock.acquire(blocking=False):return self.send(409,{'error':'busy'})
  try:
   info,dst=render(req)
   if self.path=='/v1/audio/speech':return self.send(200,dst.read_bytes(),True)
   return self.send(200,info)
  except (ValueError,TypeError) as e:return self.send(400,{'error':str(e)[:125]})
  except Exception:
   traceback.print_exc();torch.cuda.empty_cache()
   return self.send(500,{'error':'synthesis failed, see studio.log'})
  finally:stats.update(phase='idle');lock.release()
def init():
 try:startup()
 except Exception:
  traceback.print_exc();sys.stderr.flush();stats.update(phase='failed');server.shutdown()
if __name__=='__main__':
 with open(out/'studio.lock','a') as lease:
  fcntl.flock(lease,fcntl.LOCK_EX|fcntl.LOCK_NB)
  with ThreadingHTTPServer(('127.0.0.1',8765),Handle) as server:
   threading.Thread(target=init,daemon=True).start()
   server.serve_forever()

