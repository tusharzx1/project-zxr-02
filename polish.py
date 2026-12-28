from pathlib import Path
p=Path('index.html');s=p.read_text();a=s.index('<footer>');b=s.index('</footer>')+9;bar=s[a:b];s=s[:a]+s[b:];s=s.replace('<main>',bar+'<main>').replace('footer{border-top','footer{position:sticky;top:0;background:#0d1419;z-index:10;padding-bottom:8px;border-top').replace('aspect-ratio:1.72','max-height:60vh;aspect-ratio:1.72')
s=s.replace('>Director camera','>Director camera').replace(' · 10 m grid',' · 10 m grid')
p.write_text(s)
p=Path('console.py');s=p.read_text().replace('if self.path==\'/toggle\':playing=not playing',"""if self.path=='/toggle' and mission.status=='running':
    if error and link:
     try:link.update(mission)
     except Exception:return self.send_error(503)
     error=''
    playing=not playing""").replace('global playing,mission,events,snapshots','global playing,mission,events,snapshots,error').replace('mission=Mission();playing=False;events=[];snapshots=[]\n','mission=Mission();playing=False;events=[];snapshots=[];error=""\n')
p.write_text(s)
p=Path('bridge.py');p.write_text(p.read_text(encoding='utf-8-sig').split('def provision')[0],encoding='utf8')
p=Path('deploy.py');s=p.read_text(encoding='utf-8-sig').replace('d=json.loads(STORE.read_text())',"""if STORE.exists():
 d=json.loads(STORE.read_text())
else:
 cw=client()
 env=cw.environments.create(name='ZXR02 Blind Survey 42',visibility='private')
 d={'environment':str(env.uuid)}
 STORE.write_text(json.dumps(d));cw.disconnect()""").replace("start={'drone'", "start={'field':(0,0,0),'rover':(-90,0,0),'fall':(0,0,-15),'drone'")
p.write_text(s)

