# SPDX-License-Identifier: GPL-3.0-or-later
"""Run on the same host as studio.py. Standard library only.
Use Python 3.11 in the service directory.
If HUXIN_TEXT is unset the request is read-only.
"""
import json,hashlib,os,time,urllib.request as req
from pathlib import Path
def huxin_check():
 link=req.build_opener(req.ProxyHandler({}))
 uri='http://127.0.0.1:8765'
 status=json.load(link.open(uri+'/health',timeout=6))
 print(json.dumps(status,ensure_ascii=False),flush=True)
 if not status['ready'] or not os.getenv('HUXIN_TEXT'):return
 role=os.getenv('HUXIN_ROLE','yu')
 args={'role':role,'text':os.environ.pop('HUXIN_TEXT'),'temperature':float(os.getenv('HUXIN_TEMP','.76'))}
 query=req.Request(uri+'/speak',data=json.dumps(args).encode(),headers={'Content-Type':'application/json'})
 print('Recording',role,flush=True)
 take=json.load(link.open(query,timeout=560))
 loc=Path(__file__).resolve().parent/take['file']
 assert take['sha256']==hashlib.sha256(loc.read_bytes()).hexdigest()
 print(json.dumps(take,ensure_ascii=False),flush=True)
 print('Take and alignment:',loc.parent.parent/(take['name']+'.zip'),flush=True)
huxin_check()

