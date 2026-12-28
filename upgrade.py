from pathlib import Path
p=Path('console.py');s=p.read_text(encoding='utf-8-sig').replace('from mission import Mission','from operations import Survey as Mission').replace('from bridge import Bridge','from uplink import Uplink as Bridge').replace('link.last=None','link.last={}').replace('.37 if link else .52','.08 if link else .42')
s=s.replace('  if self.path==\'/\':',"""  files={'/'+str(p).replace(chr(92),'/'):p for p in Path('vendor').rglob('*.js')}
  files.update({'/'+f:Path(f) for f in ['scene.js','Scout.glb','Drone.glb','Field.glb','Sample.glb','Grip.glb','Reach.glb','Wire.glb','Rock.glb']})
  if self.path in files:return self.respond(files[self.path].read_bytes(),'text/javascript' if self.path.endswith('.js') else 'model/gltf-binary')
  if self.path=='/':""")
s=s.replace('if self.path==\'/toggle\':playing=not playing',"""if self.path=='/toggle':playing=not playing""")
p.write_text(s,encoding='utf8')
p=Path('index.html');s=p.read_text(encoding='utf-8-sig').replace('</style>',"""#viewport{position:relative;aspect-ratio:1.72;overflow:hidden;border-radius:10px;background:#15232b;margin:10px 0}#viewport canvas{width:100%;height:100%;margin:0}#loading{position:absolute;left:25px;top:25px}select{padding:7px;background:#142128;color:#fff;border:1px solid #42545d;border-radius:6px}#map{width:100%}#air{color:#efb663}
</style><script type="importmap">{"imports":{"three":"/vendor/three.module.js"}}</script><script type=module src="/scene.js"></script>""")
s=s.replace('<canvas id=map','''<div id=viewport><div id=loading>Loading the survey field…</div></div><div class=row><b id=air></b><select aria-label="Camera" onchange="window.mode=this.value"><option value="auto">Director camera</option><option value="air">Overhead survey</option><option value="chase">Rover view</option><option value="wide">Entire field</option></select></div>
<canvas id=map''').replace('Inspect four sites. Sample uncertain readings again. Return to base.','Map the rockfall by tethered drone. Collect a core at site 01. Inspect all four sites and return home.').replace('let p=s.path.at(-1);',"""window.survey=s;$('air').textContent=s.phase+'  /  tether '+s.alt+' m  /  '+(s.picked?'core held':'no cargo');let p=s.path.at(-1);""")
s=s.replace('Cyberwave · pose output','Cyberwave · MQTT feedback').replace("s.block?'Rockfall at '+s.block.join(', ')", "s.scan.length?s.scan.length+' mapped by drone':s.block?'Rockfall at '+s.block.join(', ')")
s=s.replace('0,0,1150,750);','0,0,1150,750);if(s.alt===9){c.beginPath();c.arc(p[0]*50+25,p[1]*50+25,300,0,7);c.fillStyle="#296158";c.fill()}')
p.write_text(s,encoding='utf8')
