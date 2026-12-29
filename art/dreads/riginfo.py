"""riginfo.py -- <glb>...: bones (heads in metres, parent), clips with length, foot travel; mesh height"""
import bpy, sys, os
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); arm = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
    print("PART ##", os.path.basename(f), "fps", bpy.context.scene.render.fps, "armature", [list(map(lambda v: round(v, 3), r)) for r in arm.matrix_world])
    use = {}
    for o in bpy.data.objects:
        if o.type == "MESH":
            print("PART mesh", o.name, len(o.data.polygons), [round(x, 2) for x in o.dimensions])
            for v in o.data.vertices:
                for g in v.groups:
                    if g.weight > .3: use[o.vertex_groups[g.group].name] = use.get(o.vertex_groups[g.group].name, 0) + 1
    for b in arm.data.bones:
        h = arm.matrix_world @ b.head_local; t = arm.matrix_world @ b.tail_local; print("PART b", b.name, "<", b.parent.name if b.parent else None, [round(x, 2) for x in h], "verts", use.get(b.name, 0))
    print("PART clips", ", ".join(f"{a.name}:{int(a.frame_range[1] - a.frame_range[0])}" for a in bpy.data.actions))
