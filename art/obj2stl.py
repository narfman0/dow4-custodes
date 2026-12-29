"""obj2stl.py -- <in.obj> <out.stl>: all objects of an OBJ joined, coincident points welded"""
import bpy,sys
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.obj_import(filepath=a[0],forward_axis='Y',up_axis='Z')
ms=[o for o in bpy.data.objects if o.type=='MESH']; print('PART objects',len(ms),max(len(o.data.vertices) for o in ms))
for o in ms: o.select_set(True)
bpy.context.view_layer.objects.active=ms[0]
if len(ms)>1: bpy.ops.object.join()
o=bpy.context.object; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-4); bpy.ops.object.mode_set(mode='OBJECT')
bpy.ops.wm.stl_export(filepath=a[1]); print('PART done',len(o.data.vertices))
