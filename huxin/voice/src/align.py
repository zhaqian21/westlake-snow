# SPDX-License-Identifier: GPL-3.0-or-later
"""Timestamp Mandarin lines. Run with PYTHONPATH=$PWD/align_packages from the isolated voice directory."""
import sys,os,re,hashlib,json,time,argparse,zipfile,subprocess
from pathlib import Path
from speak import sha,read,save,clean,note,base,out
from reading import labels
def verify_audio(p,pic):
 assert re.fullmatch('[0-9a-zA-Z_-]+',pic['name']) and sha(p)==pic['sha256']
def align(jobs):
 import torch
 from qwen_asr import Qwen3ForcedAligner
 torch.set_num_threads(2)
 note('loading forced aligner')
 a=Qwen3ForcedAligner.from_pretrained(str(base/'models/align'),dtype=torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16,device_map='cuda:0',attn_implementation='sdpa')
 for start in range(0,len(jobs),6):
  part=jobs[start:start+6]
  note('timing',[q['name'] for q in part])
  with torch.inference_mode():
   batch=a.align(audio=[str(out/(q['name']+'.wav')) for q in part],text=[q['text'] for q in part],language=['Chinese']*len(part))
  assert len(batch)==len(part)
  for item,r in zip(part,batch):
   cs=[dict(char=x.text,a=round(float(x.start_time),4),b=round(float(x.end_time),4)) for x in r]
   orig=clean(item['text'])
   assert ''.join(c['char'] for c in cs)==orig and len(orig)==len(cs),(orig,cs)
   j=0;scenes=[]
   for idx in item['ids']:
    n=len(clean(labels[idx]))
    sub=cs[j:j+n];j+=n
    scenes.append(dict(id=idx,caption=labels[idx],start=sub[0]['a'],end=sub[-1]['b'],chars=sub))
   assert j==len(cs)
   warning=[k for k,c in enumerate(cs) if c['b']-c['a']<.055 or c['b']>item['duration']+.03 or c['b']-c['a']>1.36]
   save(out/(item['name']+'.sync.json'),dict(sha256=item['sha256'],cues=scenes,check=warning))
   note(item['name'],[round(v['end']-v['start'],2) for v in scenes],warning)
 note('sync peak device allocation',round(torch.cuda.max_memory_allocated()/2**30,2),'GiB')
def report(args):
 names=sorted(p.stem for p in out.glob('*.wav') if re.fullmatch(args.match,p.stem))
 assert names,args.match
 todo=[]
 for name in names:
  item=read(out/(name+'.json'));verify_audio(out/(name+'.wav'),item)
  f=out/(name+'.sync.json')
  if not f.exists() or read(f)['sha256']!=item['sha256']:todo.append(item)
 if todo and not args.skip:align(todo)
 if args.zip:
  z=Path(args.zip)
  tmp=z.with_suffix('.partial')
  with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as ar:
   for name in names:
    for ext in ['.wav','.json','.sync.json']:
     f=out/(name+ext)
     if f.is_file():ar.write(f,f.name)
     else:assert args.skip
  tmp.replace(z);note('export',len(names),z,z.stat().st_size,sha(z))
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('--match',default='.*')
 ap.add_argument('--zip')
 ap.add_argument('--skip',action='store_true')
 report(ap.parse_args())
