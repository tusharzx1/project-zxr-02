import bpy as b,os
from mathutils import Vector
os.chdir(os.path.dirname(__file__))
for a in b.data.materials:
 if a.use_nodes:
  for node in list(a.node_tree.nodes):
   if node.type=='TEX_IMAGE':a.node_tree.nodes.remove(node)
s=b.context.scene;s.frame_set(96)
def export(n,objects,offset=(0,0,0)):
 b.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 b.context.view_layer.objects.active=objects[0]
 b.ops.object.convert(target='MESH')
 for o in b.context.selected_objects:
  mat=o.matrix_world.copy();o.parent=None;o.matrix_world=mat
 b.ops.object.join();o=b.context.object
 o.location-=Vector(offset);b.ops.object.transform_apply(location=True,rotation=True,scale=True)
 o.name=n;b.ops.export_scene.gltf(filepath=os.path.abspath(n+'.glb'),export_yup=False,use_selection=True,export_animations=False)
 b.ops.object.delete()
def meshes():return [o for o in s.objects if o.type in ('MESH','CURVE','FONT')]
export('Drone',[o for o in meshes() if o.users_collection[0].name.startswith('06 |')],(0,1.14,2.311))
export('Grip',[o for o in meshes() if o.name.startswith(('Finger','Palm','Knuckle','Pin.')) and o.matrix_world.translation.y<-3],(0,-3.29,2.42))
export('Scout',meshes())
def shape(name,color,r,h,z):
 b.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=h,location=(0,0,z))
 o=b.context.object;m=b.data.materials.new(name);m.diffuse_color=(*color,1);o.data.materials.append(m)
shape('Cable',(.97,.48,.04),.032,9,-4.5)
export('Wire',meshes())
shape('Core',(.98,.25,.045),.105,.32,0)
shape('Band',(.94,.81,.24),.111,.073,-.066)
export('Sample',meshes())
shape('Reach',(.63,.65,.7),.043,1.98,.99)
export('Reach',meshes())

