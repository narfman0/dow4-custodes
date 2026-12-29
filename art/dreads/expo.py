"""expo.py -- <places.json> <kit dir> <out dir>: parts in their straight places as STL files, to look at with grid.py"""
import bpy, sys, json, os
import numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index("--") + 1:]; os.makedirs(A[2], exist_ok=True)
for k, (f, m) in json.load(open(A[0]))["parts"].items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.stl_import(filepath=f"{A[1]}/{f}"); bpy.context.object.matrix_world = Matrix(m); bpy.ops.wm.stl_export(filepath=f"{A[2]}/{k}.stl")
