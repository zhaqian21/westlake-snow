# SPDX-License-Identifier: GPL-3.0-or-later
"""Cast three original synthetic characters, then direct continuous takes by scene.
The narrator prompt is generated within this production. No real-person reference is used.
"""
import argparse,os,sys,time,hashlib,random,json,math,re
from pathlib import Path
from reading import guides,auditions,phonetic,groups,base,lines
os.chdir(base)
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',TOKENIZERS_PARALLELISM='false',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1')
def note(*args):print(time.strftime('%Y-%m-%d %H:%M:%S'),*args,flush=True)
out=Path('takes');out.mkdir(exist_ok=True)
def save(path,content):
 tmp=path.with_name('.'+path.name+'.tmp')
 tmp.write_text(json.dumps(content,ensure_ascii=False,indent=2)+'\n','utf8');tmp.replace(path)
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text('utf-8-sig'))
def clean(txt):return re.sub('[^\u3400-\u9fff]', '',txt)
def prepare(a):
 tasks=[];ref=a.ref
 if a.script:
  tasks=read(Path(a.script))
  if isinstance(tasks,dict):tasks=tasks['tasks']
  return tasks
 if a.mode=='design':
  for actor,text,prompt in auditions():
   if a.only and actor not in a.only.split(','):continue
   parts=[1,2,3] if actor.startswith('yu') else [20] if actor.startswith('ke') else [27]
   tasks.append(dict(actor=actor,name=actor+a.suffix,text=text,ids=parts,direction=prompt))
 else:
  assert ref and re.fullmatch('[0-9a-zA-Z_-]+',ref)
  for take in (int(j) for j in a.takes.split(',')):
   for idx,group in enumerate(groups):
    if a.only and str(idx+1) not in a.only.split(','):continue
    if not idx and not a.opening:continue
    text=phonetic(group,take).rstrip('，')+('。' if phonetic(group,take).endswith('，') else '')
    tasks.append(dict(actor='yu',name=ref+'_g%02d_t%d'%(idx+1,take)+a.suffix,text=text,ids=group))
 return tasks
def checked(work):
 seen=set()
 for task in work:
  assert re.fullmatch('[0-9a-zA-Z_-]+',task['name']) and task['name'] not in seen
  seen.add(task['name'])
  n=sum(len(clean(lines[i-1]['caption'])) for i in task['ids'])
  assert len(clean(task['text']))==n,(n,task)
 return work
def run(a):
 global sf,torch,np
 work=checked(prepare(a))
 if a.list:
  for job in work:print(job['name'],job['ids'],job['text'])
  return
 fresh=[]
 for job in work:
  name=job['name']
  p=out/(name+'.json');w=out/(name+'.wav')
  if p.exists() and w.exists():
   prev=read(p)
   assert prev['sha256']==sha(w) and all(prev[k]==v for k,v in job.items()),'choose a new take name'
  else:fresh.append(job)
 if not fresh:note('already recorded');return
 import torch,numpy as np,soundfile as sf
 from qwen_tts import Qwen3TTSModel
 assert torch.cuda.is_available()
 torch.set_num_threads(2)
 stamp=time.monotonic();dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
 note('initializing',a.mode,torch.__version__,dtype,torch.cuda.get_device_name(),torch.cuda.mem_get_info())
 model=Qwen3TTSModel.from_pretrained(str(base/'models'/a.mode),device_map='cuda:0',dtype=dtype,attn_implementation='sdpa')
 prompt=None
 if a.mode=='base':
  meta=read(out/(a.ref+'.json'));ref=out/(a.ref+'.wav')
  assert meta['method']=='design' and meta['sha256']==sha(ref)
  prompt=model.create_voice_clone_prompt(ref_audio=str(ref),ref_text=meta['text'],x_vector_only_mode=False)
 note('loaded',round(time.monotonic()-stamp,2),'s')
 ram=torch.cuda.get_device_properties(0).total_memory/2**30
 limit=a.batch if a.batch else (5 if ram>=22 else 3 if ram>=14 else 1)
 # Gather related lengths so shorter lines do not spend a full batch waiting for a long phrase.
 def takekeys(task):return (-len(clean(task['text'])),task['name'])
 fresh=sorted(fresh,key=takekeys)
 packets=[]
 while fresh:
  n=1;largest=len(clean(fresh[0]['text']))
  while n<min(limit,len(fresh)) and len(clean(fresh[n]['text']))>=.70*largest:n+=1
  packets.append(fresh[:n]);fresh=fresh[n:]
 stats=[]
 while packets:
  packet=packets.pop(0);names=[x['name'] for x in packet];texts=[x['text'] for x in packet]
  seed=(a.seed+int(hashlib.sha256(','.join(names).encode()).hexdigest()[:6],16))%(2**31)
  random.seed(seed);torch.manual_seed(seed);np.random.seed(seed)
  cfg=dict(temperature=a.temp if a.temp is not None else (.84 if a.mode=='design' else .74),top_k=43,top_p=.943,repetition_penalty=1.052,subtalker_dosample=True,subtalker_top_k=42,subtalker_top_p=.974,subtalker_temperature=.84,max_new_tokens=math.ceil(60+max(len(clean(q)) for q in texts)*8.2))
  st=time.monotonic();torch.cuda.reset_peak_memory_stats()
  note('recording',names,cfg['max_new_tokens'],'tokens max')
  try:
   with torch.inference_mode():
    kw=dict(text=texts,language=['Chinese']*len(texts),**cfg)
    if a.mode=='design':
     waves,hz=model.generate_voice_design(instruct=[z['direction'] for z in packet],**kw)
    else:
     waves,hz=model.generate_voice_clone(voice_clone_prompt=prompt,non_streaming_mode=a.full,**kw)
   torch.cuda.synchronize()
  except torch.cuda.OutOfMemoryError:
   if len(packet)==1:raise
   n=max(1,len(packet)//2)
   packets=[packet[:n],packet[n:]]+packets
   note('reduce batch',names,n);torch.cuda.empty_cache();continue
  elapsed=round(time.monotonic()-st,3)
  assert len(waves)==len(packet) and hz==24000
  info=dict(method=a.mode,reference=a.ref if a.mode=='base' else None,seed=seed,sample_rate=hz,config=cfg,full=a.full,packet=names,seconds=elapsed,peak_GiB=round(torch.cuda.max_memory_allocated()/2**30,3),reserved_GiB=round(torch.cuda.max_memory_reserved()/2**30,3))
  for item,y in zip(packet,waves):
   y=np.ravel(y).astype(np.float32)
   assert np.isfinite(y).all() and y.size>=hz//3 and np.max(np.abs(y))>1e-3
   pk=float(np.max(np.abs(y)));y*=min(1.,.906/max(.001,pk))
   p=out/(item['name']+'.wav')
   tmp=out/('.'+item['name']+'.wav');sf.write(str(tmp),y,hz,subtype='PCM_24');tmp.replace(p)
   meta={**item,**info,'duration':round(len(y)/hz,5),'raw_peak':round(pk,5),'sha256':sha(p)}
   save(p.with_suffix('.json'),meta);stats.append(meta['duration'])
   note('saved',item['name'],meta['duration'],'s',item['text'])
  note('batch',info['seconds'],'s peak',info['peak_GiB'],'GiB allocated',info['reserved_GiB'],'GiB reserved')
 note('COMPLETE',len(stats),'takes, audio',round(sum(stats),2),'s, total wall',round(time.monotonic()-stamp,2),'s')
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('mode',choices=['design','base'])
 p.add_argument('--seed',type=int,default=121633)
 p.add_argument('--temp',type=float)
 p.add_argument('--batch',type=int,default=0)
 p.add_argument('--ref',default='')
 p.add_argument('--takes',default='0,1')
 p.add_argument('--only',default='')
 p.add_argument('--suffix',default='')
 p.add_argument('--opening',action='store_true')
 p.add_argument('--script')
 p.add_argument('--full',action='store_true')
 p.add_argument('--list',action='store_true')
 run(p.parse_args())
