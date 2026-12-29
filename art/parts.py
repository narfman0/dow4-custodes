"""parts.py -- <out.png> <columns> <file.stl>... : contact sheet of kit parts, front view, with size and lowest/highest corner printed"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
D = os.environ.get("KITS", os.path.expanduser("~/.cache/custodes")) + "/kits/"; a = sys.argv[sys.argv.index("--") + 1:]; out, cols, files = a[0], int(a[1]), a[2:]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rows = math.ceil(len(files) / cols)
for i, f in enumerate(files):
    v = f.split("@")[1] if "@" in f else "F"; bpy.ops.wm.stl_import(filepath=D + f.split("@")[0]); o = bpy.context.object
    if len(o.data.polygons) > 200000: m = o.modifiers.new("d", "DECIMATE"); m.ratio = 200000 / len(o.data.polygons); bpy.ops.object.modifier_apply(modifier="d")
    p = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", p); p = p.reshape(-1, 3); lo, hi = p.min(0), p.max(0); print("PART", i, f, lo.round(1).tolist(), hi.round(1).tolist(), flush=True)
    q = (p - (lo + hi) / 2) / max(hi - lo)
    if v == "L": q = np.stack([q[:, 1], -q[:, 0], q[:, 2]], 1)
    if v == "B": q = q * (-1, -1, 1)
    q = q * .94 + ((i % cols), 0, -(i // cols)); o.data.vertices.foreach_set("co", q.ravel()); o.data.update()
    bpy.ops.object.text_add(location=(i % cols - .48, -.7, -(i // cols) + .42), rotation=(math.pi / 2, 0, 0)); t = bpy.context.object; t.data.body = f"{i} {f.split('/')[-1][:28]}"; t.data.size = .055
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.type = "ORTHO"; c.data.ortho_scale = max(cols, rows); c.location = ((cols - 1) / 2, -20, -(rows - 1) / 2); c.rotation_euler = (math.pi / 2, 0, 0)
sc.render.engine = "BLENDER_WORKBENCH"; sc.display.shading.light = "MATCAP"; sc.display.shading.show_cavity = True; sc.display.shading.cavity_type = "BOTH"; sc.render.resolution_x, sc.render.resolution_y = cols * 330, rows * 330; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
