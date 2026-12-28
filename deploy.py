from bridge import *
import concurrent.futures as futures,threading
lock=threading.Lock()
if STORE.exists():
 d=json.loads(STORE.read_text())
else:
 cw=client()
 env=cw.environments.create(name='ZXR02 Blind Survey 42',visibility='private')
 d={'environment':str(env.uuid)}
 STORE.write_text(json.dumps(d));cw.disconnect()
def stage(pair):
 key,file=pair
 if d.get(key+'Version')==3:return
 cw=client()
 def save(k,v):
  with lock:
   d[k]=v;STORE.write_text(json.dumps(d,indent=2))
 if key+'Asset' not in d:
  a=cw.assets.create(name='ZXR02 '+key,description='Survey instruments',visibility='private')
  save(key+'Asset',str(a.uuid))
 if not d.get(key+'V3data'):
  cw.api.src_app_api_assets_upload_glb(d[key+'Asset'],file=(file,(HERE/file).read_bytes()))
  save(key+'V3data',True)
 if key not in d:
  start={'field':(0,0,0),'rover':(-90,0,0),'fall':(0,0,-15),'drone':(-90,1.14,2.311),'wire':(-90,1.14,2.1),'sample':(-16.49,40,.16),'grip':(-90,-5.27,2.42),'reach':(-90,-5.27,2.42)}[key]
  tw=cw.twins.create(asset_id=d[key+'Asset'],environment_id=d['environment'],name='ZXR02 '+key,position_x=start[0],position_y=start[1],position_z=start[2],rotation_w=.70710678 if key=='reach' else 1,rotation_x=-.70710678 if key=='reach' else 0)
  save(key,str(tw.uuid))
 save(key+'Version',3);print(key,flush=True);cw.disconnect()
with futures.ThreadPoolExecutor(max_workers=4) as pool:
 jobs=[pool.submit(stage,p) for p in dict(rover='Scout.glb',drone='Drone.glb',field='Field.glb',wire='Wire.glb',sample='Sample.glb',reach='Reach.glb',grip='Grip.glb',fall='Rock.glb').items()]
 for j in jobs:j.result()
