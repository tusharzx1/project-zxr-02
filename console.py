import json, sys, os, time, threading
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from operations import Survey as Mission
os.chdir(Path(__file__).parent)
lock=threading.Lock()
link=None;mission=Mission();playing=False;events=[];snapshots=[];error=''
def tick():
 global playing,error
 while True:
  with lock:
   if playing:
    mission.step()
    if mission.event:events.insert(0,mission.event)
    if link:
     try:link.update(mission)
     except Exception as e:
      error=type(e).__name__;playing=False
    snapshots.append(mission.state()|{'path':list(mission.path),'route':list(mission.pilot.route),'reports':list(mission.reports)})
    if mission.status!='running':playing=False
  time.sleep(.08 if link else .42)
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def respond(self,data,typ='application/json'):
  self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(data)
 def do_GET(self):
  files={'/'+str(p).replace(chr(92),'/'):p for p in Path('vendor').rglob('*.js')}
  files.update({'/'+f:Path(f) for f in ['scene.js','Scout.glb','Drone.glb','Field.glb','Sample.glb','Grip.glb','Reach.glb','Wire.glb','Rock.glb']})
  if self.path in files:return self.respond(files[self.path].read_bytes(),'text/javascript' if self.path.endswith('.js') else 'model/gltf-binary')
  if self.path=='/':return self.respond(Path('index.html').read_bytes(),'text/html; charset=utf-8')
  if self.path=='/rover.png':return self.respond(Path('rover.png').read_bytes(),'image/png')
  with lock:
   if self.path=='/log':return self.respond(json.dumps(snapshots).encode())
   self.respond(json.dumps(mission.state()|dict(playing=playing,events=events[:4],online=bool(link),error=error)).encode())
 def do_POST(self):
  global playing,mission,events,snapshots,error
  if self.headers.get('X-Console')!='survey' or self.headers.get('Host')!='127.0.0.1:8732':return self.send_error(403)
  with lock:
   if self.path=='/toggle' and mission.status=='running':
    if error and link:
     try:link.update(mission)
     except Exception:return self.send_error(503)
     error=''
    playing=not playing
   if self.path=='/reset':
    mission=Mission();playing=False;events=[];snapshots=[];error=""
    if link:link.last={};link.update(mission)
   if self.path=='/block':mission.block()
  self.respond(b'{}')
if __name__=='__main__':
 http=ThreadingHTTPServer(('127.0.0.1',8732),Handler)
 if '--cloud' in sys.argv:
  from uplink import Uplink as Bridge
  link=Bridge();link.update(mission)
 threading.Thread(target=tick,daemon=True).start()
 print('http://127.0.0.1:8732',flush=True)
 try:http.serve_forever()
 finally:
  if link:link.cw.disconnect()
