import bpy as b,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent);sys.path.insert(0,os.getcwd())
from mission import *
from bridge import xy
b.ops.wm.read_factory_settings(use_empty=True)
def mat(n,c):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1);return m
soil=mat('Basalt',(.076,.114,.14));stone=mat('Shale',(.28,.32,.34));base=mat('Home',(.07,.83,.59));station=mat('Marker',(.98,.53,.05));alert=mat('Fall',(.9,.14,.05))
def box(x,y,z,w,d,h,m):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=b.context.object;o.scale=(w,d,h);o.data.materials.append(m)
box(0,0,-.7,W*10,H*10,1,soil)
for p in SITES+[HOME]:
 x,y=xy(p)
 for i in (-1,1):
  box(x+i*4,y,0,.5,8,.1,base if p==HOME else station)
  box(x,y+i*4,0,8,.5,.1,base if p==HOME else station)
def rock(x,y,m):
 b.ops.mesh.primitive_ico_sphere_add(subdivisions=2,location=(x,y,0))
 o=b.context.object;o.scale=(4.8,4.8,5);o.data.materials.append(m)
for p in sorted(field(42)):rock(*xy(p),stone)
def export(n):b.ops.export_scene.gltf(export_yup=False,filepath=os.path.abspath(n+'.glb'))
export('Field')
b.ops.object.select_all(action='SELECT');b.ops.object.delete();rock(0,0,alert);export('Rock')
