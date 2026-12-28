from bridge import *
from concurrent.futures import ThreadPoolExecutor
import threading
d=json.loads(STORE.read_text());l=threading.Lock()
def save(k,v):
 with l:
  d[k]=v;STORE.write_text(json.dumps(d,indent=2))
def go(k):
 cw=client();name={'rover':'Scout','field':'Field'}[k]+'.glb'
 if k+'Fresh' not in d:
  a=cw.assets.create(name='ZXR02 survey '+k+' Z',description='Z up survey',visibility='private',fixed_base=k=='field')
  save(k+'Fresh',str(a.uuid))
 a=d[k+'Fresh']
 if not d.get(k+'Ready'):
  cw.api.src_app_api_assets_upload_glb(a,file=(name,(HERE/name).read_bytes()));save(k+'Ready',True)
 t=cw.twins.update(d[k],asset_uuid=a,environment_uuid=d['environment'],name='ZXR02 '+k,position_x=-90 if k=='rover' else 0,position_y=0,position_z=0)
 print(k,t.asset_uuid==a,flush=True)
 if t.asset_uuid==a:save(k+'Asset',a)
 cw.disconnect()
with ThreadPoolExecutor(2) as pool:list(pool.map(go,['field','rover']))
