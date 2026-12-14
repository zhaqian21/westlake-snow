# SPDX-License-Identifier: GPL-3.0-or-later
"""Fetch the published Qwen assets with content verification. Python 3.10+, requests."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import hashlib,sys,json,requests,os,time,shutil,re
here=Path(__file__).resolve().parent
os.chdir(here)
models={'design':'Qwen3-TTS-12Hz-1.7B-VoiceDesign','base':'Qwen3-TTS-12Hz-1.7B-Base','align':'Qwen3-ForcedAligner-0.6B'}
def say(*msg):print(time.strftime('%F %T'),*msg,flush=True)
def sha(file):
 h=hashlib.sha256()
 with file.open('rb') as f:
  while b:=f.read(4*2**20):h.update(b)
 return h.hexdigest()
def chunk(url,dst,begin,end,total):
 n=end-begin+1
 for i in range(6):
  try:
   have=dst.stat().st_size if dst.exists() else 0
   if have==n:return
   if have>n:have=0
   headers={'Range':f'bytes={begin+have}-{end}'} if (begin+have>0 or end+1<total) else {}
   with requests.get(url,headers=headers,stream=True,timeout=(12,45)) as r:
    r.raise_for_status()
    if headers and (r.status_code!=206 or not r.headers.get('Content-Range','').startswith('bytes %d-'%(begin+have))):raise IOError('range unavailable')
    with dst.open('ab' if have else 'wb') as out:
     for part in r.iter_content(256*1024):out.write(part)
   if n!=dst.stat().st_size:raise IOError('incomplete packet')
   return
  except Exception as e:
   say('retry',i,dst.name,type(e).__name__)
   time.sleep(2+i*2)
 raise IOError(dst)
def download(info,folder,tag,pre):
 p=info['Path']
 assert '..' not in p and re.match('^[a-zA-Z0-9._/-]+$',p) and not Path(p).is_absolute()
 target=folder/p;target.parent.mkdir(exist_ok=True,parents=True)
 n=int(info['Size']);h=info.get('Sha256') or ''
 if target.is_file() and target.stat().st_size==n and (not h or sha(target)==h):return
 if h and h in pre and pre[h].stat().st_size==n and sha(pre[h])==h:
  if not target.exists():os.link(pre[h],target);return
 url='https://modelscope.cn/models/Qwen/'+tag+'/resolve/master/'+p
 t=time.monotonic()
 if n<16*2**20:
  work=target.with_name(target.name+'.part')
  chunk(url,work,0,n-1,n)
 else:
  sz=48*2**20;tasks=[(i,min(i+sz,n)-1,target.with_name('.'+target.name+('.%03d'%(i//sz)))) for i in range(0,n,sz)]
  logging=max(1,len(tasks)//8)
  say('download',tag,p,n,len(tasks),'packets')
  with ThreadPoolExecutor(6) as pool:
   workers=[pool.submit(chunk,url,dst,i,j,n) for i,j,dst in tasks]
   for idx,f in enumerate(as_completed(workers),1):
    f.result()
    if idx%logging==0:say(tag,p,idx,'/',len(tasks))
  work=target.with_name(target.name+'.part')
  with work.open('wb') as out:
   for i,j,dst in tasks:
    with dst.open('rb') as f:shutil.copyfileobj(f,out,1024**2)
 if work.stat().st_size!=n or (h and sha(work)!=h):raise ValueError('checksum '+p)
 if n>16*2**20:
  for i,j,dst in tasks:dst.unlink()
 work.replace(target)
 if n>1*2**20:say('verified',p,n,round(n/2**20/max(1,time.monotonic()-t),1),'MiB/s')
def get(which,pre):
 tag=models[which];folder=here/'models'/which;folder.mkdir(parents=True,exist_ok=True)
 url='https://modelscope.cn/api/v1/models/Qwen/'+tag+'/repo/files?Revision=master&Recursive=true'
 rows=requests.get(url,timeout=25).json()['Data']['Files']
 entries=[row for row in rows if row['Size']>0 and row['Path'].rsplit('.',1)[-1] in ('json','safetensors','txt','model','tiktoken','md') and not row['Path'].startswith('examples')]
 assert entries and any(row['Path']=='model.safetensors' or row['Path'].endswith('safetensors') for row in entries)
 ordered=sorted(entries,key=lambda row:row['Size'])
 for row in ordered:
  download(row,folder,tag,pre)
  if row.get('Sha256'):pre[row['Sha256']]=folder/row['Path']
 data=[{k:row.get(k) for k in ('Path','Revision','Sha256','Size')} for row in entries]
 (folder/'_verified.json').write_text(json.dumps(dict(model='Qwen/'+tag,files=data),indent=2))
 say('READY',which,sum(r['Size'] for r in entries))
if __name__=='__main__':
 pre={}
 for which in sys.argv[1:] or ['design','base','align']:get(which,pre)

