"""Generate a narrated-by-captions telemetry replay, without any credentials."""
import json,math,subprocess
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache
records=[json.loads(line) for line in Path('telemetry.jsonl').read_text().splitlines()]
assert records[-1]['status']=='complete'
for r in records:
 x,y=r['path'][-1]
 assert math.dist([r['echo']['x'],r['echo']['y']],[(x-11)*10,(7-y)*10])<.05
@lru_cache(None)
def font(size,bold):
 path=Path('C:/Windows/Fonts')/('segoeuib.ttf' if bold else 'segoeui.ttf')
 return ImageFont.truetype(str(path) if path.exists() else 'DejaVuSans.ttf',size)
mint='#76f4bd';gold='#ffbf69';white='#eff7fa';gray='#9cb4c0';bg='#0c151c'
def text(x,y,s,size=22,col=white,bold=False):draw.text((x,y),s,fill=col,font=font(size,bold))
def pt(p):return (64+p[0]*34,141+p[1]*34)
cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','12','-i','-','-i','rover.png','-filter_complex','[1:v]scale=184:138[p];[0:v][p]overlay=1038:101:shortest=0','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','Survey.mp4']
out=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for idx,r in enumerate(records):
 length=50 if idx in (0,len(records)-1) else 23 if r['event'].startswith('Station') or idx==3 else 5
 for j in range(length):
  im=Image.new('RGB',(1280,720),bg);draw=ImageDraw.Draw(im)
  text(44,24,'ZXR02    /    Blind survey',33,white,True)
  text(839,37,'CYBERWAVE   /   PLAYGROUND REPLAY',20,mint,True)
  draw.line((44,85,1234,85),'#38444d')
  for x in range(23):
   for y in range(15):
    u,v=pt((x,y));p=[x,y]
    fill=('#ef6547' if p==r['block'] else '#758c9b' if p in r['known'] else '#354550' if p in r['walls'] else '#15242d')
    draw.rounded_rectangle((u-16,v-16,u+16,v+16),4,fill)
  path=list(map(pt,r['path']));a,b=path[-1]
  if len(path)>1:
   u,v=path[-2];t=min(1,(j+1)/5);a=u+(a-u)*t;b=v+(b-v)*t;path[-1]=(a,b);draw.line(path,mint,4)
  if r['route']:draw.line([(a,b)]+list(map(pt,r['route'])),'#a5b9cc',3)
  for n,p in enumerate(r['sites']+[[2,7]]):
   u,v=pt(p);done=n==4 or any(x['site']==n for x in r['reports'])
   draw.ellipse((u-14,v-14,u+14,v+14),mint if done else gold)
   text(u-6,v-13,'H' if n==4 else str(n+1),18,bg,True)
  draw.ellipse((a-11,b-11,a+11,b+11),white,'#258878',3)
  text(861,112,'DISTANCE',15,gray,True);text(860,133,str(r['metres'])+' m',32)
  text(861,186,'REPLANS',15,gray,True);text(860,207,str(r['replans']),30)
  text(861,264,'ANOMALY VOTES    /    11 NEIGHBORS',16,gray,True)
  for n in range(4):
   h=303+n*40;report=next((x for x in r['reports'] if x['site']==n),None)
   text(861,h,'Site 0'+str(n+1),20)
   if report:text(954,h,('Anomaly' if report['flag'] else 'Normal')+'    '+str(round(report['vote']*11))+'/11',20,gold if report['flag'] else mint)
   else:text(954,h,'Awaiting scan',20,gray)
  text(862,494,'100 LOCAL TRIALS',16,gray,True)
  text(862,527,'100 successful returns',22,mint)
  text(862,562,'376 / 400 correct classifications',19)
  text(47,644,'Synthetic range and soil sensors   /   Cyberwave pose echoes   /   10 m per cell',17,gray)
  title='Four sites. No obstacle map.' if idx<3 else 'Rockfall blocks the route. A* replans.' if idx<10 else r['event'] or ('Returning to base' if len(r['reports'])==4 else 'Scanning for obstacles')
  if r['status']=='complete':title='Home safe. Two sites flagged.'
  text(47,595,title,26,white,True)
  draw.rectangle((44,688,44+1190*(idx+1)/len(records),692),mint)
  out.stdin.write(im.tobytes())
out.stdin.close();assert out.wait()==0
