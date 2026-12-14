# SPDX-License-Identifier: GPL-3.0-or-later
"""Typeset an offline film, cast, reference and shot browser from the final master selection."""
import os,sys,json,csv,re,subprocess,shutil,hashlib,html
from pathlib import Path
from PIL import Image
from jinja2 import Environment,FileSystemLoader,select_autoescape
import markdown
from pick_frames import gather,labels,slots
root=Path(__file__).resolve().parents[1];os.chdir(root)
art=Path('art');dest=Path('deliverables')
def js(f):return json.loads(Path(f).read_text('utf-8-sig'))
def digest(fn):return hashlib.sha256(Path(fn).read_bytes()).hexdigest()
def text(fn,txt):Path(fn).write_text(txt,encoding='utf8')
def clock(fr):
 t=fr-1
 return '%02d:%02d:%02d'%(t//1440,(t//24)%60,t%24)
def output(src,dst,width=960,quality=93,thumb=False):
 with Image.open(src) as im:
  if thumb:im.thumbnail((width,width),Image.LANCZOS)
  elif im.width>width:im=im.resize((width,round(im.height*width/im.width)),Image.LANCZOS)
  im.convert('RGB').save(dst,quality=quality,progressive=True,subsampling=0)
parts=[
 ('一','初更','大雪三日，湖中人鸟声俱绝。',1,3),
 ('二','独往','天与云、与山、与水，上下一白。',4,9),
 ('三','相逢','湖中焉得更有此人！',10,18),
 ('四','三白','余强饮三大白而别。',19,28),
 ('五','回舟','莫说相公痴，更有痴似相公者。',29,37)]
cast=[
 ('zhou','舟子','褐衣 · 裹帕','他一直都在。解缆、靠岸、搀人，直至归途中才听见他说话。','褐色短衫外束绦，布帕叠裹，鬓边与胡须夹灰。低头看桨时，领口出现一道冷光。',34),
 ('yu','余','湖蓝 · 毳领','出发时只看前方。船头再次转向湖中，他回望亭里的火光。','深蓝色右衽长衣，外罩厚披肩，毳领间用一枚小铜扣相连。袖沿的窄锦随三次举杯出现在近景里。',8),
 ('ke','金陵客一','赭衣 · 玉扣','他一转身便认出了同好。话音刚落，人已起身来牵客人的衣袖。','赭红织物，袖缘有暖色窄边，巾前缀浅色小饰。下颌较宽，颏须较长，眉梢先动。',16),
 ('jin','金陵客二','松绿 · 墨巾','起先仍捧着杯。听到同伴一声招呼，他便往身旁让出一席。','松绿色长衣与浅缘，身量较高，胡须较短。面对第一位客人而坐，视线越过酒壶。',15),
 ('tong','童子','灰绿 · 双髻','俯身看炉，听见说话声才抬眼。席间三度执壶，添满同一只杯。','双髻系带，灰绿色夹衣，窄袖露出本白内衬。身量与两位客人拉开，方便看清壶柄和杯口。',14)]
shots=js('master/shots.json');speech=js('master/speech.json')
refs=js('edit/references.json')
scene=js('master/portrait_preflight.json')
assert scene['overall_status']=='PASS' and scene['sha256']==js('master/portrait.json')['sha256']
j=gather(True)
proofs=[dict(frame=f,label=tag,filename=j[f]['lossless'],thumb=j[f]['web']) for f,tag in labels.items()]
for ref in refs:
 assert digest(ref['path'])==ref['sha256']
 ref['thumb']=f"art/ref/{ref['id']}.jpg"
 output(ref['path'],ref['thumb'],900,92,True)
for item in ['ensemble']+[c[0] for c in cast]:
 output(f'art/cast/{item}.png',f'art/cast/{item}.jpg',2320 if item=='ensemble' else 720,95)
a=['# 湖心亭看雪 · 分镜与声音','',
'全片 180 秒，24 帧每秒，共 4,320 帧。时间码从 00:00:00 起算，依次为分、秒、帧。起点对应 Blender 第 1 帧，表内出点为下一镜的第一帧。旁白和对白按开口时刻归入镜头。第 9 镜沿湖面升起，焦距由 34 毫米逐步收至 27 毫米，结束前回到 28 毫米。','']
fields=['镜号','章节','镜名','入点','出点','首帧','尾帧','时长秒','焦距毫米','光圈','表演与运镜','台词','选帧']
rows=[]
for ii,r in enumerate(shots):
 n=r['id'];fr=slots[ii];start=r['frame'];end=round(r['end']*24)
 assert start<=fr<=end and int(j[fr]['shot'].split()[0])==n
 part=next(p for p in parts if p[3]<=n<=p[4])
 title=f"{n:02d}　{r['shot']}"
 line=[('旁白' if q['speaker']=='余' else '金陵客' if q['speaker']=='客' else q['speaker'])+'　'+q['caption'] for q in speech if r['t']<=q['spoken_start']<r['end']]
 op='f / '+str(r['aperture']) if r['aperture'] else '全景深'
 lens=str(r['lens']) if n!=9 else '34 → 27 → 28'
 jpg='art/film-stills/%04d.jpg'%fr
 r.update(ch=part[1],ref=fr,caption='　'.join(line),dialogue=line,inpoint=clock(start),outpoint=clock(end+1),duration='%0.2f'%(r['end']-r['t']),last=end,stop=op,focal=lens,still=jpg,variants=[fr])
 rows.append([f'{n:02}',r['ch'],r['shot'],r['inpoint'],r['outpoint'],start,end,r['duration'],lens,op,r['action'],r['caption'],fr])
 if n==part[3]:a+=['',f'## {part[0]}　{part[1]}','',part[2],'','| 镜头 | 入点 / 出点 | 帧段 | 摄影 | 动作 | 声音 |','|---|---|---|---|---|---|']
 a.append(f"| [{title}](../{jpg}) | {r['inpoint']} → {r['outpoint']} | {start}–{end} | {lens} mm · {op} | {r['action']} | {r['caption'] or '—'} |")
assert sum(len(k['dialogue']) for k in shots)==27
a+=['','## 三次举杯的入点','',
'| 酒次 | 斟满 | 举饮 | 见底 |','|---|---|---|---|']
for ix,r in enumerate(scene['liquids']):a.append('| '+str(ix+1)+' | '+' | '.join(str(fr)+' · '+clock(fr) for fr in r.values())+' |')
text('edit/分镜表.md','\n'.join(a)+'\n')
with open('edit/分镜表.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(fields);w.writerows(rows)
text('edit/book.json',json.dumps(shots,ensure_ascii=False,indent=2))
subprocess.run([sys.executable,'tools/finalpages.py'],check=True)
def mdfile(f):
 source=Path(f).read_text('utf-8-sig')
 body=markdown.markdown(source,extensions=['tables','sane_lists'])
 for item in ('录音时间表.json','speech.json'):body=body.replace(f'href="{item}"',f'href="edit/{item}"')
 body=body.replace('href="voice_edit.json"','href="master/voice_edit.json"')
 return body.replace('<h1>湖心亭看雪</h1>','').replace('<table>','<div class="references"><table>').replace('</table>','</table></div>').replace('href="https://','target="_blank" rel="noreferrer" href="https://')
entry=Environment(loader=FileSystemLoader('tools'),autoescape=select_autoescape(('html','j2')))
template=entry.get_template('film.j2')
links=[
('正片 · 4K','deliverables/Huxin_4K.mp4','中文字幕 · 24 帧每秒'),
('正片 · 1080p','deliverables/Huxin_1080p.mp4','中文字幕 · 五个章节'),
('Blender 总工程','master/Film.blend','两套场景 · 原位剪辑与混音'),
('五人试装','deliverables/Costumes.blend','独立灯光与服饰'),
('三十七镜','edit/分镜表.csv','分镜和台词 · CSV'),
('使用手册','master/README.md','校验、续渲与合成'),
('原文字幕','master/Huxin.zh.srt','中文字幕 · SRT'),
('逐字时码','master/voice_edit.json','声线、入点与停顿'),
('素材清单','master/sources.csv','来源及授权 · CSV'),
('分镜选页','deliverables/Storyboard.jpg','十六幅剧照'),
('雪夜初更','deliverables/Huxin_Story.mp3','完整声音 · 3 分钟'),
('亭中相逢','deliverables/Huxin_Guest_Warm_Film.mp4','金陵客 · 温和版'),
('无字画面母版', 'deliverables/Huxin_ImageMaster_444_10bit.mp4', '4K · 10 位 · 无声'),
('混音母带', 'master/Huxin_Mix.wav', '48 kHz · 双声道'),
('局部修改', 'README.md', '补渲与分段合成'),
('三人声线', 'voice/README.md', '配音与补录')]
stems=[(label,p.as_posix()) for label,p in zip(('旁白','现场对白','湖水与风','动作与器物','弦声'),sorted(Path('master/stems').glob('*wav')))]
mediaInfo='1920 × 1080　 · 　24 帧每秒'
htmlfile=template.render(shots=shots,cast=cast,parts=parts,sig=scene['sha256'],links=links,proofs=proofs,media='deliverables/Huxin_1080p.mp4',mediaInfo=mediaInfo,audio='',references=refs,notes=mdfile('edit/美术与考据.md'),credits=mdfile('master/CREDITS.md'),stems=stems,voice=speech,stats=scene['stats'],timed=[])
text('湖心亭看雪.html',htmlfile)
print('Film book',len(shots),len(refs),len(proofs),len(htmlfile))
