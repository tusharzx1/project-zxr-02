import ctypes as ct,os
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from urllib.parse import parse_qs
class Blob(ct.Structure):_fields_=[('size',ct.c_uint32),('data',ct.c_void_p)]
def seal(data):
 buf=ct.create_string_buffer(data);src=Blob(len(data),ct.addressof(buf));dst=Blob()
 if not ct.windll.crypt32.CryptProtectData(ct.byref(src),None,None,None,None,1,ct.byref(dst)):raise OSError()
 p=Path(os.environ['LOCALAPPDATA'])/'ZXR02';p.mkdir(exist_ok=True)
 (p/'token.bin').write_bytes(ct.string_at(dst.data,dst.size))
 ct.windll.kernel32.LocalFree(ct.c_void_p(dst.data))
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def send(self,s):
  self.send_response(200);self.send_header('Cache-Control','no-store');self.send_header('Content-Type','text/html');self.send_header('Content-Security-Policy',"default-src 'none'; form-action 'self'; frame-ancestors 'none'");self.end_headers();self.wfile.write(s.encode())
 def do_GET(self):
  self.send('<title>ZXR02 local import</title><h2>ZXR02 / Local Cyberwave setup</h2><form method=post autocomplete=off><label>Cyberwave token <input type=password name=t autocomplete=off></label><button>Save encrypted on this PC</button></form>')
 def do_POST(self):
  if self.headers.get('Origin')!='http://127.0.0.1:8749' or self.headers.get('Host')!='127.0.0.1:8749':return self.send_error(403)
  token=parse_qs(self.rfile.read(min(8192,int(self.headers['Content-Length']))).decode()).get('t',[''])[0].strip()
  if len(token)<16 or any(c.isspace() for c in token):return self.send_error(400)
  seal(token.encode());self.send('Saved using Windows DPAPI. Close this tab.');self.server.done=True
server=HTTPServer(('127.0.0.1',8749),Handler);server.done=False
while not server.done:server.handle_request()
