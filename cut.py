import json,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
records=[json.loads(l) for l in open('survey.jsonl')]
@lru_cache(None)
def font(sz):
 p=Path('C:/Windows/Fonts/segoeuib.ttf')
 return ImageFont.truetype(str(p) if p.exists() else 'DejaVuSans.ttf',sz)
mint='#75f0bb';white='#eaf2f5';muted='#95acbc';gold='#ffbc69'
out=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1400x820','-r','20','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','17','-movflags','+faststart','ZXR02-Demo.mp4'],stdin=subprocess.PIPE)
def text(x,y,s,size,col=white):draw.text((x,y),s,font=font(size),fill=col)
def pt(p):return (1026+15*p[0],177+15*p[1])
for i,r in enumerate(records):
 im=Image.new('RGB',(1400,820),'#0d151d');draw=ImageDraw.Draw(im)
 im.paste(Image.open('shots/%03d.png'%i),(30,117))
 text(30,24,'ZXR02    /    Blind survey',36);text(30,74,'CYBERWAVE PLAYGROUND    •    3D TELEMETRY REPLAY    /    RUN 42',17,mint)
 text(1020,34,'SAMPLE RETURN',18,muted);text(1020,65,'Core held' if r['picked'] else 'Core pending',24,gold)
 text(1020,117,'OPERATOR MAP',18,muted)
 for p in r['walls']:
  x,y=pt(p);draw.rectangle((x-6,y-6,x+6,y+6),'#ff7348' if p==r['block'] else '#93a5ad' if p in r['known'] else '#374958')
 a=pt(r['path'][-1])
 if len(r['path'])>1:draw.line(list(map(pt,r['path'])),mint,3)
 if r['route']:draw.line([a]+list(map(pt,r['route'])),white,2)
 for p in r['sites']:
  x,y=pt(p);draw.ellipse((x-6,y-6,x+6,y+6),gold)
 x,y=a;draw.ellipse((x-7,y-7,x+7,y+7),white)
 text(1020,423,'TETHER       DISTANCE       REPLANS',16,muted)
 text(1020,453,f"{r['alt']:g} m",25);text(1127,453,str(r['metres'])+' m',25);text(1282,453,str(r['replans']),25)
 text(1020,516,'ANOMALY VOTES    /    k-NN',17,muted)
 for j,v in enumerate(r['reports']):
  text(1020,554+35*j,"Site 0%d     %-10s    %d/11"%(v['site']+1,'Anomaly' if v['flag'] else 'Normal',round(v['vote']*11)),20,gold if v['flag'] else mint)
 title=next(t for n,t in [(3,'Inspect four sites and retrieve a sample.'),(15,'A rockfall blocks the path. Launch the tethered drone.'),(21,'The aerial scan adds 13 obstacles to the map.'),(34,'Reel the drone back in before driving.'),(47,'A* finds a route around the rockfall.'),(59,'Lower the gripper at Site 01.'),(65,'Check proximity and attach the sample.'),(78,'Lift the core and resume the survey.'),(104,'Collect extra readings when the classifier is uncertain.'),(122,'Replan as the range sensors discover obstacles.'),(151,'All four sites inspected. Return to base.'),(999,'Core returned. Two anomalies flagged.')] if i<n)
 text(32,682,title,27);text(32,743,'Kinematic simulation   /   Synthetic observations   /   100 local runs   /   376 of 400 classifications correct',17,muted)
 draw.rectangle((32,789,32+1335*(i+1)/len(records),792),mint)
 repeat=55 if i in (0,151) else 18 if i in (15,62,78,109,121) else 7 if i<=77 else 3
 payload=im.tobytes()
 for _ in range(repeat):out.stdin.write(payload)
out.stdin.close();assert out.wait()==0
