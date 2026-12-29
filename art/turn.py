"""turn.py -- <in.stl> <out.stl> <axis> <degrees> [scale]: turn a part and put it on the ground, middle at x 0"""
import bpy,sys,math,numpy as np
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.stl_import(filepath=a[0]); o=bpy.context.object; s=float(a[4]) if len(a)>4 else 1
o.data.transform(Matrix.Rotation(math.radians(float(a[3])),4,a[2])@Matrix.Scale(s,4)); p=np.array([v.co for v in o.data.vertices]); o.data.transform(Matrix.Translation((-(p[:,0].min()+p[:,0].max())/2,0,-p[:,2].min()))); bpy.ops.wm.stl_export(filepath=a[1]); print('PART',p.min(0),p.max(0))
