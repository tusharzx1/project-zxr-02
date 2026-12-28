from bridge import *
m=Mission();link=Bridge()
try:
 with open('telemetry.jsonl','w',encoding='utf8') as f:
  for i in range(250):
   ack=link.update(m)
   f.write(json.dumps(dict(frame=i,echo=ack,**m.state()))+'\n');f.flush()
   if m.status!='running':break
   m.step()
  print(m.status,len(m.path),m.reports)
finally:link.cw.disconnect()
