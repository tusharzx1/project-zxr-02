import bpy as b,json,math,os
from mathutils import Vector as V
from pathlib import Path
os.chdir(Path(__file__).parent)
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene
records=[json.loads(line) for line in open('survey.jsonl')]
def empty(n):
 o=b.data.objects.new(n,None);s.collection.objects.link(o);o.empty_display_size=.25;return o
parts={}
for k,name in dict(field='Field',rover='Scout',drone='Drone',sample='Sample',reach='Reach',grip='Grip',fall='Rock',wire='Wire').items():
 b.ops.object.select_all(action='DESELECT')
 b.ops.import_scene.gltf(filepath=os.path.abspath(name+'.glb'))
 items=list(b.context.selected_objects)
 root=parts[k]=empty(k);fix=empty(name+' Z');fix.parent=root;fix.rotation_euler.x=-math.pi/2
 for o in items:
  if not o.parent:o.parent=fix
for a in b.data.materials:
 if a.use_nodes:
  for node in a.node_tree.nodes:
   if node.type=='BSDF_PRINCIPLED':
    node.inputs['Metallic'].default_value=min(.55,node.inputs['Metallic'].default_value)
s.world=b.data.worlds.new('Sky');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.39,.51,.65,1)
b.ops.object.light_add(type='SUN',rotation=(.62,-.48,.75));b.context.object.data.energy=2.9;b.context.object.data.angle=.19
b.ops.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.lens=39;cam.data.clip_end=900
prev={}
for i,r in enumerate(records):
 f=i*4+1
 for k,p in r['poses'].items():
  o=parts[k];o.location=p[:3];yaw=p[5]
  if k in prev:yaw=prev[k]+math.remainder(yaw-prev[k],math.tau)
  prev[k]=yaw;o.rotation_euler=(*p[3:5],yaw)
  for attr in ['location','rotation_euler']:o.keyframe_insert(attr,frame=f)
  if k=='wire':o.scale.z=max(.01,r['alt']+.12)/9;o.keyframe_insert('scale',frame=f)
 pos=parts['rover'].location.copy()
 target=pos+V((0,0,2.1));off=V((11,-12,7))
 if 3<=i<=32:target=pos+V((0,0,5.4));off=V((14,-18,6))
 if 15<=i<=20:target=pos;off=V((0,-11,120))
 if 47<=i<=77:target=parts['grip'].location+V((0,0,-.08));off=V((1.65,-4.1,1.1))
 if 79<=i<=145:target=V((0,0,0));off=V((0,-65,289))
 cam.location=target+off;cam.rotation_euler=(-off).to_track_quat('-Z','Y').to_euler()
 for attr in ['location','rotation_euler']:cam.keyframe_insert(attr,frame=f)
s.frame_end=605;s.render.fps=16;s.frame_set(61)
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.denoiser='OPTIX';s.cycles.device='GPU';s.render.use_persistent_data=True
pr=b.context.preferences.addons['cycles'].preferences;pr.compute_device_type='OPTIX';pr.refresh_devices()
for d in pr.devices:d.use=d.type=='OPTIX'
s.render.resolution_percentage=100;s.render.resolution_x=960;s.render.resolution_y=540
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.overlay.show_overlays=False;a.spaces.active.shading.color_type='MATERIAL'
s.frame_set(41);b.ops.wm.save_as_mainfile(filepath=os.path.abspath('ZXR02-Survey.blend'))
for i in [10,62,0]+[j for j in range(len(records)) if j not in (10,62,0)]:
 s.frame_set(i*4+1);s.render.filepath='//shots/%03d.png'%i;b.ops.render.render(write_still=True)
