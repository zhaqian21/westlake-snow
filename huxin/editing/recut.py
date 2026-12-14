# SPDX-License-Identifier: GPL-3.0-or-later
"""Reassemble from local 5 s reels, preserving the release. Run from Huxin with Python 3.9+."""
import argparse, hashlib, json, os, re, shutil, struct, subprocess, sys, wave
from pathlib import Path
import conform as c

if not __debug__:
    raise SystemExit("Run Python without -O to keep verification enabled.")
cache = c.output
clean = 'ImageMaster_444_10bit'

def frame_reel(src, a, dst):
    preset = c.read(src/'hx.preset.json')
    assert (preset['width'],preset['height'],preset['depth'],preset['preview']) == (3840,2160,16,0)
    assert re.fullmatch('[a-f0-9]{64}',preset['sha256'])
    rows = {}
    for log in src.glob('take-hx-*.jsonl'):
        for line in log.read_text('utf-8-sig').splitlines():
            if not line: continue
            try: r = json.loads(line)
            except ValueError: continue
            if r.get('event')=='start': assert r['preset']==preset
            if r.get('event')!='frame': continue
            f = r['frame']
            if r['timestamp'] >= rows.get(f,{}).get('timestamp',0): rows[f] = r
    sequence = []
    for f in range(a,a+120):
        p = src/('hx_%04d.png'%f)
        assert f in rows and p.is_file(), 'Missing frame or journal for '+str(f)
        row = rows[f]
        with p.open('rb') as fp: buf=fp.read(29)
        assert buf[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>IIBB',buf[16:26])==(3840,2160,16,2),p
        assert p.stat().st_size==row['size'] and c.digest(p)==row['sha'],p
        sequence.append(row)
    assert len(set(r['sha'] for r in sequence))==120, 'Duplicate images within '+dst.stem
    filt='scale=w=iw:h=ih:out_color_matrix=bt709:out_range=tv:in_range=full:flags=accurate_rnd+full_chroma_int+bitexact,format=yuv444p10le,setsar=1'
    cmd=['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','2','-framerate','24',
         '-start_number',str(a),'-i',str(src/'hx_%04d.png'),'-frames:v','120','-an','-vf',filt,'-fps_mode','passthrough',
         '-c:v','libx264','-threads','3','-preset','fast','-profile:v','high444','-crf','8',
         '-x264-params','rc-lookahead=10:aq-mode=3:keyint=48:min-keyint=12:force-cfr=1',*c.options,
         '-movflags','+faststart','-n',str(dst)]
    subprocess.run(cmd,check=True)
    return dict(source=preset,source_frames=sequence)

def take(src, a, dest):
    folder=dest/'clean'
    folder.mkdir(exist_ok=True)
    dst=folder/(c.name(a)+'.mp4')
    if src.is_dir():
        meta=frame_reel(src,a,dst)
    else:
        assert src.suffix.lower()=='.mp4'
        shutil.copyfile(src,dst)
        assert c.digest(src)==c.digest(dst)
        meta=dict(source=dict(kind='supplied clean 5-second reel',file=src.name))
    props=c.check(dst,120,master=True,decode=True)
    c.validate_time(dst,120)
    meta.update(name=c.name(a),clip=dst.name,first=a,last=a+119,sha256=c.digest(dst),size=dst.stat().st_size,stream=props)
    c.save(dst.with_suffix('.json'),meta)
    return dst,meta

def delivery(p,info,idx,threads,force):
    prof=c.variants[idx]
    _,crf,tag,_=prof
    if not force:
        old=cache/(info['name']+'-'+tag+'.mp4')
        meta=old.with_suffix('.json')
        if old.exists() and meta.exists():
            record=c.read(meta)
            if record['key']==[info['sha256'],c.subsha,tag,crf,'zimg-v2'] and c.digest(old)==record['sha256']:
                return old
    return c.encode(p,info,prof,threads)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--name',required=True,help='New folder under revisions, e.g. guest_v2')
    parser.add_argument('--take',action='append',default=[],metavar='START=PATH',
                        help='Repeat for 5 s groups. PATH points to hx PNGs with logs, or a 4:4:4 clean reel.')
    parser.add_argument('--format',choices=['4K','1080p','master','both','all'],default='4K')
    parser.add_argument('--threads',type=int,default=6)
    args=parser.parse_args()
    assert 1<=args.threads<=64
    assert re.fullmatch(r'[a-zA-Z0-9_\-\u3400-\u9fff]{1,60}',args.name), 'Use a simple revision name'
    picks={}
    for item in args.take:
        k,s=item.split('=',1); a=int(k)
        assert s and a in c.expected and a not in picks, 'Valid starts are 1, 121, 241, …, 4201'
        picks[a]=Path(s).resolve(strict=True)
    dest=c.root/'revisions'/args.name
    if dest.exists(): parser.error('Choose a new name, already exists: '+str(dest))
    dest.mkdir(parents=True)
    c.output=dest/'finish';c.output.mkdir()
    c.products=dest
    modes={'4K':[0],'1080p':[1],'both':[0,1],'all':[0,1],'master':[]}[args.format]
    if modes:
        with wave.open(str(c.sound/'Huxin_Mix.wav'),'rb') as aud:
            assert (aud.getframerate(),aud.getnframes(),aud.getnchannels())==(48000,8640000,2)
    table={}; provenance=[]
    orig={r['first']:r for r in c.read(c.stack/'camera.json')['originals']}
    for a in c.expected:
        if a in picks:
            c.say('checking replacement',a)
            p,info=take(picks[a],a,dest)
        else:
            p,info=c.source(a)
            assert orig[a]['sha256']==info['sha256'] and orig[a]['version']==p.parent.name
        clips=[None,None]
        for idx in modes: clips[idx]=delivery(p,info,idx,args.threads,a in picks)
        table[a]=(p,info,None,clips)
        provenance.append(dict(first=a,last=a+119,substituted=a in picks,clean_sha256=info['sha256'],
                               used_original_copies=[c.variants[i][2] for i in modes if clips[i].parent==cache]))
    c.save(dest/'reels.json',provenance)
    for idx in modes: c.conform(table,c.variants[idx][2],idx)
    if args.format in ('master','all'): c.conform(table,clean)
    c.say('Verified revision',dest)
if __name__=='__main__': main()

