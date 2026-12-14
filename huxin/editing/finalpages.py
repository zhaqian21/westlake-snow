# SPDX-License-Identifier: GPL-3.0-or-later
"""Produce contact pages from the 37 existing Cycles proof frames via direct typesetting."""
import sys,os,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(__file__).resolve().parents[1]
os.chdir(base)
def font(t,s):return ImageFont.truetype('master/fonts/'+('LXGWWenKai-Regular.ttf' if t=='title' else 'NotoSerifCJKsc-Regular.otf'),s)
paper='#f0ecdf';verm='#9e3a29';ink='#24353a';pale='#647070';silver='#beb9a9'
shots=json.loads(Path('edit/book.json').read_text('utf8'))
txt=font('body',23);small=font('body',20);time=font('body',17);title=font('title',53);scene=font('title',34)
def proofbook(i,subs,cols=3):
 w=570;h=round(w*9/16);line=25;article=134;side=74
 width=(w+line)*cols-line+side*2;height=(h+article)*((len(subs)+cols-1)//cols)+186
 page=Image.new('RGB',(width,height),paper);d=ImageDraw.Draw(page)
 d.text((side,31),'湖心亭看雪',font=title,fill=ink)
 d.text((side+344,57),'雪夜分镜　   剧照与入点',font=txt,fill=verm)
 d.text((width-side,60),f'卷  {i}  /  4       ·       24 帧每秒',font=small,fill=ink,anchor='ra')
 d.line((side,126,width-side,126),fill=silver,width=2)
 for j,v in enumerate(subs):
  x=side+(j%cols)*(w+line);y=161+(j//cols)*(h+article)
  im=Image.open(v['still']).convert('RGB');page.paste(im.resize((w,h),Image.LANCZOS),(x,y))
  d.text((x+1,y+h+12),f"{v['id']:02d}",font=txt,fill=verm)
  d.text((x+60,y+h+5),v['shot'],font=scene,fill=ink)
  d.text((x+w,y+h+18),f"{v['inpoint']}   |   {v['duration']} 秒",font=small,fill=pale,anchor='ra')
  desc=v['action']
  lines=[];t=''
  for ch in desc:
   if d.textlength(t+ch,font=small)>w-14 and ch not in '，。？！、':lines.append(t);t=ch
   else:t+=ch
  if t:lines.append(t)
  for row,t in enumerate(lines[:2]):d.text((x+1,y+h+57+29*row),t,font=small,fill=ink)
 out=f'art/卷{i}.jpg';page.save(out,quality=94,subsampling=0,optimize=True)
 return out
for j,(a,b) in enumerate([(0,9),(9,18),(18,28),(28,37)]):
 proofbook(j+1,shots[a:b])
# A condensed montage for chat and free-standing review.
keys=[1,4,8,9,10,12,13,14,16,19,23,25,28,34,36,37]
w=464;h=261;g=21;pad=49
page=Image.new('RGB',(2*pad+4*w+g*3,1400),paper);d=ImageDraw.Draw(page)
d.text((pad,20),'湖心亭看雪',font=title,fill=ink)
d.text((pad+330,44),'崇祯五年十二月　　初更',font=small,fill=verm)
d.text((page.width-pad,44),'三十七镜选页　　　西湖 · 雪夜',font=small,fill=ink,anchor='ra')
for ix,key in enumerate(keys):
 v=shots[key-1]
 x=pad+(ix%4)*(w+g);y=121+ix//4*316
 im=Image.open('art/film-stills/x1789.jpg' if key==9 else v['still'])
 page.paste(im.resize((w,h),Image.LANCZOS),(x,y))
 d.text((x,y+h+5),f'{key:02d}',font=small,fill=verm)
 d.text((x+48,y+h+5),v['shot'],font=small,fill=ink)
 d.text((x+w,y+h+7),v['inpoint'],font=time,fill=pale,anchor='ra')
page.save('deliverables/Storyboard.jpg',quality=94,subsampling=0)
print('Contact pages 4, selected stills',len(keys))

