import json,time,math
from bridge import client,STORE
class Uplink:
 def __init__(self):
  ids=json.loads(STORE.read_text());self.cw=client()
  self.twins={k:self.cw.twin(twin_id=ids[k]) for k in ('rover','drone','wire','grip','reach','sample','fall')}
  self.cw.mqtt.connect();self.last={}
  self.views={k:t.pose.get(timeout=.04) for k,t in self.twins.items()}
 def update(self,m):
  poses=m.poses()
  changed={k:p for k,p in poses.items() if self.last.get(k)!=p}
  for attempt in range(3):
   for k,p in changed.items():self.twins[k].pose.set(p)
   deadline=time.monotonic()+1.6
   while time.monotonic()<deadline:
    ack={k:v.translation_dict() for k,v in self.views.items()}
    if all(ack[k] and math.dist([ack[k][i] for i in 'xyz'],p[:3])<.055 for k,p in poses.items()):
     self.last=poses;return ack
    time.sleep(.05)
   changed=poses
  raise TimeoutError('Missing Playground echo')
if __name__=='__main__':
 from operations import Survey
 m=Survey();link=Uplink()
 try:
  with open('survey.jsonl','w') as f:
   for i in range(320):
    ack=link.update(m);f.write(json.dumps(m.state()|dict(frame=i,echo=ack))+'\n');f.flush()
    if m.event:print(i,m.event,flush=True)
    if m.status!='running':break
    m.step();time.sleep(.16)
 finally:link.cw.disconnect()
