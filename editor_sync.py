import time,math,json,urllib.request
from concurrent.futures import ThreadPoolExecutor
from bridge import client,STORE
def worker(key):
 c=client();ids=json.loads(STORE.read_text());last=None
 while True:
  try:
   with urllib.request.urlopen('http://127.0.0.1:8732/state',timeout=5) as f:s=json.load(f)
   p=s['poses'][key];scale=max(.01,(s['alt']+.12)/9) if key=='wire' else 1.
   if p+[scale]!=last:
    x,y,z,roll,pitch,yaw=p
    cr,sr=math.cos(roll/2),math.sin(roll/2);cy,sy=math.cos(yaw/2),math.sin(yaw/2)
    t=c.twins.update(ids[key],position_x=x,position_y=y,position_z=z,rotation_w=cr*cy,rotation_x=sr*cy,rotation_y=sr*sy,rotation_z=cr*sy,scale_z=scale)
    assert abs(t.position_x-x)<.01 and abs(t.position_y-y)<.01
    last=p+[scale];print(key,s['phase'],flush=True)
  except Exception as e:print(key,type(e).__name__,flush=True)
  time.sleep(.4)
with ThreadPoolExecutor(7) as pool:list(pool.map(worker,['rover','drone','sample','wire','grip','reach','fall']))
