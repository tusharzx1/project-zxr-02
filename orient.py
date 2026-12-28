"""Wrap Blender glTF Y-up exports in a Z-up root for the Cyberwave editor."""
import json,struct,math
from pathlib import Path
def convert(file):
 raw=Path(file).read_bytes()
 size=struct.unpack_from('<I',raw,12)[0]
 d=json.loads(raw[20:20+size])
 tail=raw[20+size:]
 for scene in d['scenes']:
  if any(d['nodes'][i].get('name')=='Z-up survey' for i in scene['nodes']):continue
  d['nodes'].append(dict(name='Z-up survey',children=scene['nodes'],rotation=[math.sqrt(.5),0,0,math.sqrt(.5)]))
  scene['nodes']=[len(d['nodes'])-1]
 data=json.dumps(d,separators=(',',':')).encode()
 data+=b' '*(-len(data)%4)
 Path(file).write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(data)+len(tail),len(data),b'JSON')+data+tail)
if __name__=='__main__':
 for name in ('Field.glb','ZXR02.glb','Rock.glb'):convert(name)
