"""Validate shot annotations and export a portable, offline film study."""
import base64, json, subprocess, sys, math, html
from pathlib import Path
from collections import Counter
import cv2 as cv
from PIL import Image, ImageDraw, ImageFont
from analyze import dump, film

d=Path(sys.argv[1]).resolve()
def read(name):return json.loads((d/name).read_text(encoding='utf-8-sig'))
def check(test,why):
    if not test:raise ValueError(why)
def text(s):return isinstance(s,str) and s.strip()
def uri(path,mime='image/jpeg'):
    return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()
meta=read('film.json'); t=read('times.json'); data=read('study.json'); n=meta['frames'];src=Path(meta['source'])
check(len(t)==n+1 and all(b>a for a,b in zip(t,t[1:])),'Timestamps invalid')
for field in 'title brand summary style sound takeaway production limitations'.split():
    check(text(data.get(field)),field+' missing')
check(data['voiceover'] in ['Yes','No','Unknown'],'voiceover')
roles='Hook|Problem|Product intro|Feature reveal|Demo|Social proof|Pricing|CTA|Outro|Other'.split('|')
def frame(x):return type(x)==int and 0<=x<n
for name in ['brand','product','ui']:
    x=data['first'][name];check(x is None or frame(x),'first '+name)
for i,event in enumerate(data['events']):
    check(len(event)==3 and frame(event[0]) and all(map(text,event[1:])),f'Event {i+1}')
data['events'].sort(key=lambda e:e[0])
raw=data.pop('scenes');check(raw and raw[0][0]==0,'Start at frame zero')
scenes=[];groups=[];features=set()
for i,row in enumerate(raw):
    why=f'Check scene {i+1}'
    check(len(row)==11,why+' field count')
    start,key,seq,role,feat,medium,entry,camera,tags,copy,desc=row
    end=raw[i+1][0] if i+1<len(raw) else n
    check(frame(start) and frame(key) and type(end)==int and start<=key<end<=n,why+' frame range')
    check(role in roles and all(map(text,[seq,medium,entry,camera,desc])) and isinstance(feat,str),why+' labels')
    check(all(isinstance(v,list) and all(map(text,v)) for v in (copy,tags)),why+' lists')
    if feat.strip():features.add(feat.strip())
    if not groups or groups[-1]['name']!=seq:
        groups.append(dict(name=seq,start=start,count=0,index=i))
    groups[-1].update(end=end,count=groups[-1]['count']+1,seconds=round(t[end]-t[groups[-1]['start']],4))
    scenes.append(dict(start=start,key=key,end=end,sequence=seq,role=role,feature=feat,medium=medium,
        entry=entry,exit=raw[i+1][6] if end<n else 'End',camera=camera,techniques=tags,copy=copy,description=desc,
        start_s=t[start],end_s=t[end],key_s=t[key],duration=round(t[end]-t[start],6)))
data.update(scenes=scenes,sequences=groups,features=sorted(features),duration=t[-1],frames=n,
            average=t[-1]/len(scenes),fps=meta['fps'],size=[meta['width'],meta['height']],
            roles=dict(Counter(x['role'] for x in scenes)),cta=next((x['start'] for x in scenes if x['role']=='CTA'),None))
dump(d/'breakdown.json',data)
frames=d/'frames';frames.mkdir(exist_ok=True)
v=film(src);wanted={x['key']:i for i,x in enumerate(scenes)}
for f in range(n):
    check(v.grab(),f'Missing source frame {f}')
    if f in wanted:
        ok,img=v.retrieve();check(ok and cv.imwrite(str(frames/f'{f}.jpg'),img,[cv.IMWRITE_JPEG_QUALITY,95]),'Frame export failed')
v.release()
def font(size,bold=False):
    for face in (('segoeuib.ttf','DejaVuSans-Bold.ttf') if bold else ('segoeui.ttf','DejaVuSans.ttf')):
        try:return ImageFont.truetype(face,size)
        except OSError:pass
    return ImageFont.load_default()
def fit(s,ft,maxw):
    if ft.getlength(s)<=maxw:return s
    while s and ft.getlength(s+'…')>maxw:s=s[:-1]
    return s+'…'
def stamp(s):
    m,r=divmod(round(s*100),6000)
    return f'{m:02}:{r//100:02}.{r%100:02}'
boards=[]
for page in range(0,len(scenes),12):
    batch=scenes[page:page+12]
    cols=min(len(batch),3);w=464;h=min(480,round(w*meta['height']/meta['width']))
    width=cols*(w+18)+54
    board=Image.new('RGB',(width,144+math.ceil(len(batch)/cols)*(h+91)),'#f6f4ef')
    draw=ImageDraw.Draw(board)
    def label(x,y,s,size=19,b=False,color='#242339',limit=w):
        ft=font(size,b);draw.text((x,y),fit(s,ft,limit),font=ft,fill=color)
    label(36,18,f"{data['brand'].upper()}    /    MOTION STUDY      {page//12+1:02}    ·    {meta['fps']:g} FPS",18,True,'#65528a',width-72)
    label(34,49,data['title'],36,True,limit=width-72)
    for j,s in enumerate(batch):
        x=36+(j%cols)*(w+18);y=115+(j//cols)*(h+91)
        pic=Image.open(frames/f"{s['key']}.jpg")
        pic.thumbnail((w,h),Image.Resampling.LANCZOS)
        board.paste(pic,(x+(w-pic.width)//2,y+(h-pic.height)//2))
        label(x,y+h+5,f"{page+j+1:02}   {s['sequence']}",21,True)
        label(x,y+h+37,f"{stamp(s['start_s'])} – {stamp(s['end_s'])}    /    F{s['key']}    ·    {s['role']}",17,color='#65528a')
    path=d/f'board-{page//12+1:02}.jpg';board.save(path,quality=94);boards.append(path)
# Browser playback copy for input containers or codecs without native support.
codec=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name','-of','csv=p=0',str(src)],text=True).splitlines()
play=d/'playback.mp4'
check(play.resolve()!=src.resolve(),'Use an output folder separate from input')
# Keep only the main video and optional first audio stream. Drop inherited metadata.
cmd=['ffmpeg','-v','error','-y','-i',str(src),'-map','0:v:0','-map','0:a:0?','-map_metadata','-1','-map_chapters','-1']
if src.suffix.lower()=='.mp4' and 'h264' in codec and all(x in ['h264','aac'] for x in codec):
    cmd+=['-c','copy']
else:
    cmd+=['-vf','pad=ceil(iw/2)*2:ceil(ih/2)*2','-fps_mode','passthrough','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-c:a','aac']
subprocess.run(cmd+[str(play)],check=True)
data.update(times=t,wave=meta['audio'].get('envelope',[]))
for s in scenes:s['image']=uri(frames/f"{s['key']}.jpg")
payload=json.dumps(data,ensure_ascii=False).replace('<',r'\u003c')
template=(Path(__file__).resolve().parents[1]/'assets'/'viewer.html').read_text(encoding='utf8')
url=uri(play,'video/mp4') if play.stat().st_size<90_000_000 else play.name
page=template.replace('@VIDEO@',html.escape(url,quote=True)).replace('@DATA@',payload)
(d/'index.html').write_text(page,encoding='utf8')
print(d/'index.html',len(scenes),'scenes',len(groups),'sequences',len(boards),'boards','linked video' if url==play.name else 'embedded video')
