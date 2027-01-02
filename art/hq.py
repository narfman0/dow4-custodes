"""hq.py -- <hq.glb> <guard.glb> <out dir>: the headquarters with giant Guard statues: one mesh, one double-width sheet (left: building, right: statue).

The building comes with its skeleton and clips (dow4-factions tools/remake/addstages.py); the statues follow its joints statue0 to statue4, so they are set up last."""
import bpy, sys, os
import numpy as np
from mathutils import Vector, Matrix
hq, gu, out = sys.argv[sys.argv.index("--") + 1:]; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def load(f):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in old]
    for o in list(new):
        if o.type == "ARMATURE": o.data.pose_position = "REST"
    bpy.context.view_layer.update(); ms = [o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere")]
    for o in ms:
        m = o.matrix_world.copy(); o.parent = None; o.modifiers.clear(); o.vertex_groups.clear(); o.data.transform(m); o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in ms: o.select_set(True)
    bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    return bpy.context.object
def pics(o):
    d = {}
    for m in o.data.materials:
        b = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"][0]
        def img(s):
            st = [l.from_node for l in s.links]
            while st:
                n = st.pop()
                if n.type == "TEX_IMAGE": return n.image
                st += [l.from_node for i in n.inputs for l in i.links]
        d = dict(base=img(b.inputs["Base Color"]), normal=img(b.inputs["Normal"]), orm=img(b.inputs["Roughness"])); break
    return d
def rigged(f):
    """The building as it is, on its skeleton in rest pose, with all its clips."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in old]; a = next(o for o in new if o.type == "ARMATURE"); a.data.pose_position = "REST"
    ms = [o for o in new if o.type == "MESH" and not o.name.startswith("Icosphere")]; [bpy.data.objects.remove(o) for o in new if o.type == "MESH" and o not in ms]; assert len(ms) == 1, ms; bpy.context.view_layer.update(); print("PART clips", [x.name for x in bpy.data.actions], "world", [round(v, 3) for r in ms[0].matrix_world for v in r]); return ms[0], a
H, ARM = rigged(hq); ACTS = list(bpy.data.actions); ph = pics(H); G = load(gu); pg = pics(G); [bpy.data.actions.remove(x) for x in list(bpy.data.actions) if x not in ACTS]; print("PART", len(H.data.polygons), len(G.data.polygons), ph, pg)
# the statue: thinner mesh, smooth
m = G.modifiers.new("d", "DECIMATE"); m.ratio = .4; bpy.context.view_layer.objects.active = G; bpy.ops.object.modifier_apply(modifier="d")
def uv(o, k):
    u = o.data.uv_layers.active.data; a = np.empty(len(u) * 2); u.foreach_get("uv", a); a = a.reshape(-1, 2); a[:, 0] = np.mod(a[:, 0], 1.000001) * .5 + k; u.foreach_set("uv", a.ravel())
uv(H, 0); uv(G, .5); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def ground(x, y): ok, p, n, *_ = sc.ray_cast(dg, Vector((x, y, 60)), Vector((0, 0, -1))); return p.z if ok else 0
G.hide_set(True); G.hide_viewport = True; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
b = [Vector(c) for c in H.bound_box]; lo = [min(p[i] for p in b) for i in range(3)]; hi = [max(p[i] for p in b) for i in range(3)]; print("PART box", [round(v, 2) for v in lo + hi]); roof = ground(.15, .15); print("PART roof", round(roof, 2))
G.hide_viewport = False; G.hide_set(False); parts = [H]; gold = None
def plinth(x, y, z, r, h):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=r, depth=h, location=(x, y, z + h / 2)); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); u = o.data.uv_layers.active.data
    for i in range(len(u)): u[i].uv = SPOT
    parts.append(o); follow(o)
def follow(o):
    o.vertex_groups.clear(); g = o.vertex_groups.new(name=f"statue{(len(parts) - 2) // 2}"); g.add(range(len(o.data.vertices)), 1.0, "REPLACE")
# a plain gold point of the statue sheet for the plinths
im = pg["base"]; px = np.array(im.pixels[:]).reshape(im.size[1], im.size[0], 4)[:, :, :3]; n = 16; q = px[:im.size[1] // n * n, :im.size[0] // n * n].reshape(im.size[1] // n, n, im.size[0] // n, n, 3)
s = np.linalg.norm(q.mean((1, 3)) - np.array((.55, .40, .17)), axis=2) + 2 * q.std((1, 3)).max(-1); j, i = np.unravel_index(s.argmin(), s.shape); SPOT = ((i * n + n / 2) / im.size[0] * .5 + .5, (j * n + n / 2) / im.size[1])
for x, y, z, sz, turn in ((0, 0, roof, 1.95, 0), (-4.1, -5.0, lo[2], 1.6, 0), (4.1, -5.0, lo[2], 1.6, 0), (-4.1, 5.0, lo[2], 1.6, 180), (4.1, 5.0, lo[2], 1.6, 180)):
    h = .5 if z > 0 else 1.3; plinth(x, y, z, .75 * sz, h); o = G.copy(); o.data = G.data.copy(); sc.collection.objects.link(o); o.data.transform(Matrix.Translation((x, y, z + h)) @ Matrix.Rotation(np.radians(turn), 4, "Z") @ Matrix.Scale(sz, 4)); parts.append(o); follow(o)
bpy.data.objects.remove(G)
for d, k in ((ph, "h"), (pg, "g")):
    for n, i in d.items():
        if i: i.filepath_raw = f"{out}/{k}_{n}.png"; i.file_format = "PNG"; i.save()
import subprocess
subprocess.run(["/usr/bin/python3", "-c", """
import sys,os
from PIL import Image
o=sys.argv[1]
for n in ("base","normal","orm"):
    im=Image.new("RGB",(4096,2048),{"base":(120,90,50),"normal":(128,128,255),"orm":(255,150,0)}[n])
    for k,x in (("h",0),("g",2048)):
        f=f"{o}/{k}_{n}.png"
        if os.path.exists(f):
            a=Image.open(f).convert("RGB").resize((2048,2048),Image.LANCZOS)
            if k=="g" and n=="base":                      # statues: one metal
                import numpy as np
                q=np.asarray(a,np.float32)/255; y=(q@np.array([.2126,.7152,.0722],np.float32)); r=q[...,0]>q[...,1]*2.2; y=np.where(r,y*3.2+.12,y); t=np.clip(y/.75,0,1); c=[np.interp(t,(0,.12,.5,1),v) for v in ((20,60,190,250),(12,36,132,214),(4,12,52,128))]; a=Image.fromarray(np.stack(c,-1).astype(np.uint8))
            im.paste(a,(x,0))
    im.save(f"{o}/s_{n}.png")
""", out], env={"PATH": "/usr/bin"}, check=True)
M = bpy.data.materials.new("golden_bastion"); M.use_nodes = True; N, L = M.node_tree.nodes, M.node_tree.links; B = [x for x in N if x.type == "BSDF_PRINCIPLED"][0]
def tex(n, data=True):
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f"{out}/s_{n}.png"); t.image.pack()
    if data: t.image.colorspace_settings.name = "Non-Color"
    return t
L.new(tex("base", False).outputs[0], B.inputs["Base Color"]); nm = N.new("ShaderNodeNormalMap"); L.new(tex("normal").outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], B.inputs["Normal"]); s = N.new("ShaderNodeSeparateColor"); L.new(tex("orm").outputs[0], s.inputs[0]); L.new(s.outputs[1], B.inputs["Roughness"]); L.new(s.outputs[2], B.inputs["Metallic"])
g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = N.new("ShaderNodeGroup"); gn.node_tree = g; L.new(s.outputs[0], gn.inputs[0])
bpy.ops.object.select_all(action="DESELECT")
for o in parts:
    o.data.materials.clear(); o.data.materials.append(M); o.data.uv_layers.active.name = "UVMap"; o.select_set(True)
    for l in [x for x in o.data.uv_layers if x != o.data.uv_layers.active]: o.data.uv_layers.remove(l)
bpy.context.view_layer.objects.active = H; bpy.ops.object.join(); H.name = "bld_hq"; bpy.context.view_layer.update(); ARM.data.pose_position = "POSE"
b = [Vector(c) for c in H.bound_box]; print("PART box", [round(f(p[i] for p in b), 2) for f in (min, max) for i in range(3)], len(H.data.polygons))
ARM.select_set(True)
if ARM.animation_data:
    for t in list(ARM.animation_data.nla_tracks): ARM.animation_data.nla_tracks.remove(t)
for b in ARM.pose.bones: b.matrix_basis = Matrix.Identity(4)
# a stage clip names only the joints it moves; the export would write the others as the last clip left them: they get one key in the finished building's place
for act in ACTS:
    ARM.animation_data_create(); ARM.animation_data.action = act; ARM.animation_data.action_slot = act.slots[0]; have = {c.data_path.split('"')[1] for l in act.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves if '"' in c.data_path}
    for b in ARM.pose.bones:
        if b.name in have: continue
        b.rotation_mode = "QUATERNION"; b.matrix_basis = Matrix.Identity(4)
        for k in ("location", "rotation_quaternion", "scale"): b.keyframe_insert(k, frame=act.frame_range[0])
    print("PART clip", act.name, len(have), "joints of its own of", len(ARM.pose.bones))
bpy.ops.export_scene.gltf(filepath=f"{out}/bld_hq.glb", use_selection=True, export_yup=True, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_optimize_animation_size=False, export_def_bones=False, export_rest_position_armature=False); print("PART done")
