"""blendinfo.py -- <file.blend>: objects with place, turn, size"""
import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index("--") + 1])
for o in bpy.data.objects:
    if o.type != "MESH": print("PART", o.type, o.name); continue
    from mathutils import Vector
    c = [o.matrix_world @ Vector(x) for x in o.bound_box]; lo = [round(min(p[i] for p in c), 1) for i in range(3)]; hi = [round(max(p[i] for p in c), 1) for i in range(3)]
    print("PART", o.name, "|", o.data.name, len(o.data.polygons), "hide", o.hide_render, o.hide_viewport, "lo", lo, "hi", hi, "rot", [round(a * 57.3) for a in o.matrix_world.to_euler()], "scale", [round(s, 3) for s in o.matrix_world.to_scale()], [m.type for m in o.modifiers], "par", o.parent.name if o.parent else None)
