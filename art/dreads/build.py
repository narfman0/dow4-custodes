"""build.py -- <model> [--fast]: a print kit of a walker, standing straight as sculpted -> low mesh on an own skeleton.

Every kit part belongs to ONE bone (rigid armour, no blends), so nothing can tear. Parts, joints and colours per model:
<model>.py (dict C). Writes work/<model>.blend (mesh + skeleton, metres, feet at height 0) and out/<model>.share.npy;
anim.py makes the clips and the GLB from it. Run with b.sh, prints PART lines.
"""
import bpy, bmesh, sys, os, math, time, importlib
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); t0 = time.time(); sys.path[:0] = [HERE, ROOT]
import kits  # noqa: E402  (palette and shares of the whole faction)
def log(*a): print("PART", round(time.time() - t0), *a, flush=True)
ARG = sys.argv[sys.argv.index("--") + 1:]; NAME = ARG[0]; FAST = "--fast" in ARG
C = importlib.import_module(NAME).C; TEX = 512 if FAST else 2048; SC = C["sc"]; ORG = np.array(C["origin"], float)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
Z = kits.PALETTE; lin = lambda c: np.where(np.asarray(c) / 255 <= .04045, np.asarray(c) / 255 / 12.92, ((np.asarray(c) / 255 + .055) / 1.055) ** 2.4)


def shells(me):
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); lab = np.arange(n)
    while True:
        l2 = lab.copy(); np.minimum.at(l2, e[:, 0], lab[e[:, 1]]); np.minimum.at(l2, e[:, 1], lab[e[:, 0]]); l2 = l2[l2]; l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    u, inv, c = np.unique(lab, return_inverse=True, return_counts=True); rank = np.empty(len(u), int); rank[np.argsort(-c, kind="stable")] = np.arange(len(u)); return rank[inv.ravel()]
def coords(me): a = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def drop(me, gone):
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(gone)[0]], context="VERTS"); bm.to_mesh(me); bm.free()
def decimate(o, faces):
    if len(o.data.loops) - 2 * len(o.data.polygons) <= faces: return
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; m = o.modifiers.new("d", "DECIMATE"); m.ratio = faces / (len(o.data.loops) - 2 * len(o.data.polygons)); m.use_collapse_triangulate = True; bpy.ops.object.modifier_apply(modifier="d")


# ---------- parts: place, colour; the colours are decided on the kit's own coordinates
hi, low, P = {}, {}, {}
for n, part in C["parts"].items():
    bpy.ops.wm.stl_import(filepath=f"{ROOT}/kits/{part['file']}"); o = bpy.context.object; o.name = "hi_" + n; o.matrix_world = Matrix.Identity(4); me = o.data; a = coords(me); r = shells(me)
    if "keep" in part: k = part["keep"](a, r); drop(me, ~k); a, r = a[k], r[k]
    # large flat CAD faces have corners only: colours held by points would run across them
    bm = bmesh.new(); bm.from_mesh(me); LE = C.get("edge", 1.)
    for _ in range(7):
        e_ = [e for e in bm.edges if e.calc_length() > LE]
        if not e_ or len(bm.faces) > 900000: break
        bmesh.ops.subdivide_edges(bm, edges=e_, cuts=1, use_grid_fill=False); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(me); bm.free(); a = coords(me); r2 = shells(me); mp = np.zeros(r2.max() + 1, int); mp[r2[:len(r)]] = r; r = mp[r2]      # pieces keep their numbers
    names, z = part["zone"](a, r); m = np.array(part.get("at", np.eye(4))); q = (part["warp"](a) if "warp" in part else a) @ m[:3, :3].T + m[:3, 3]
    det = np.linalg.det(np.array(part.get("at", np.eye(4)))[:3, :3]); me.vertices.foreach_set("co", ((q - ORG) * SC).ravel())
    if det < 0: me.flip_normals()
    val = lambda f: np.array([f(k) for k in names], np.float32)[z]
    for nm, v in (("cd", val(lambda k: lin(Z[k][0]))), ("cl", val(lambda k: lin(Z[k][1]))), ("sh", val(lambda k: kits.SHARE[k]))): me.attributes.new(nm, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([v, np.ones((len(v), 1), np.float32)], 1).ravel().astype(np.float32))
    for nm, i in (("metal", 2), ("st", 3), ("rough", 4)): me.attributes.new(nm, "FLOAT", "POINT").data.foreach_set("value", val(lambda k: Z[k][i]).astype(np.float32))
    # low mesh: small pieces (rivets) live on in the normal map only
    c = o.copy(); c.data = me.copy(); c.name = "low_" + n; sc.collection.objects.link(c); size = np.zeros(r.max() + 1); lo_ = np.full((r.max() + 1, 3), 1e9); hi_ = -lo_; np.minimum.at(lo_, r, a); np.maximum.at(hi_, r, a); size = np.linalg.norm(hi_ - lo_, axis=1); gone = size[r] < part.get("small", C.get("small", 2.))
    if gone.any(): drop(c.data, gone)
    if not part.get("noremesh"):       # one closed skin round all pieces: hidden insides go, and collapsing works (long CAD slivers tear)
        bpy.ops.object.select_all(action="DESELECT"); c.select_set(True); bpy.context.view_layer.objects.active = c; m = c.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = part.get("voxel", C.get("voxel", .2)) * SC; bpy.ops.object.modifier_apply(modifier="r")
    for k in ("cd", "cl", "sh", "metal", "st", "rough"):
        if k in c.data.attributes: c.data.attributes.remove(c.data.attributes[k])
    decimate(o, C.get("cap", 900000)); me.shade_smooth(); hi[n] = o; low[n] = c
box = np.concatenate([coords(o.data)[::9] for o in hi.values()]); log("kit loaded", sum(len(o.data.polygons) for o in hi.values()), "faces; box m", box.min(0).round(2).tolist(), box.max(0).round(2).tolist())
area = {n: sum(p.area for p in o.data.polygons) ** .75 * C["parts"][n].get("tris", 1) for n, o in low.items()}; tot = sum(area.values())
for n, c in low.items(): decimate(c, int(C.get("budget", 25000) * area[n] / tot)); c.data.materials.clear(); g = c.vertex_groups.new(name=C["parts"][n]["bone"]); g.add(range(len(c.data.vertices)), 1., "REPLACE")
log("low", sum(len(c.data.polygons) for c in low.values()), {n: len(c.data.polygons) for n, c in low.items()})


# ---------- uv, bake
def mat(kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.clear(); out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); L.new(em.outputs[0], out.inputs[0])
    def At(nm): a = N.new("ShaderNodeAttribute"); a.attribute_name = nm; return a
    if kind == "share": L.new(At("sh").outputs["Color"], em.inputs[0]); return m
    if kind == "mr": c = N.new("ShaderNodeCombineColor"); L.new(At("metal").outputs["Fac"], c.inputs[0]); L.new(At("rough").outputs["Fac"], c.inputs[1]); L.new(c.outputs[0], em.inputs[0]); return m
    g = N.new("ShaderNodeNewGeometry"); s = N.new("ShaderNodeMath"); s.operation = "SUBTRACT"; L.new(g.outputs["Pointiness"], s.inputs[0]); L.new(At("st").outputs["Fac"], s.inputs[1])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -.07; mr.inputs["From Max"].default_value = .07; L.new(s.outputs[0], mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs[0], mx.inputs[0]); L.new(At("cd").outputs["Color"], mx.inputs[6]); L.new(At("cl").outputs["Color"], mx.inputs[7])
    v = N.new("ShaderNodeMix"); v.data_type = "RGBA"; v.blend_type = "MULTIPLY"; v.inputs[0].default_value = .3; nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 5; nz.inputs["Detail"].default_value = 5; r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value = .3; r.inputs["From Max"].default_value = .7; r.inputs["To Min"].default_value = .55
    L.new(g.outputs["Position"], nz.inputs["Vector"]); L.new(nz.outputs[0], r.inputs["Value"]); L.new(mx.outputs[2], v.inputs[6]); L.new(r.outputs[0], v.inputs[7]); L.new(v.outputs[2], em.inputs[0]); return m


MAT = {k: mat(k) for k in ("base", "mr", "share")}; L_ = list(low.values()); bpy.ops.object.select_all(action="DESELECT")
for o in hi.values(): o.data.materials.clear(); o.data.materials.append(MAT["base"])
for c in L_: c.select_set(True); c.data.shade_smooth()
bpy.context.view_layer.objects.active = L_[0]; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(60)); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, margin_method="ADD"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0015, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT")
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ.get("THREADS", "5")); M = bpy.data.materials.new(NAME); M.use_nodes = True; nt = M.node_tree
SZ = {"base": TEX, "normal": TEX, "mr": TEX // 2, "ao": TEX // 2, "share": TEX // 2}; img = {k: bpy.data.images.new(k, SZ[k], SZ[k], alpha=False) for k in SZ}
for k in ("normal", "ao", "mr", "share"): img[k].colorspace_settings.name = "Non-Color"
node = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = node; b = sc.render.bake; b.use_selected_to_active = True; b.margin = max(3, TEX // 300); b.use_clear = False; w = bpy.data.worlds.new("w"); sc.world = w
for c in L_: c.data.materials.append(M)
for k, typ, smp in (("base", "EMIT", 4), ("mr", "EMIT", 1), ("share", "EMIT", 1), ("normal", "NORMAL", 4), ("ao", "AO", 24)):
    node.image = img[k]; sc.cycles.samples = smp
    for o in hi.values(): o.data.materials[0] = MAT.get(k, MAT["base"])
    for n, c in low.items():
        for x in L_: x.hide_render = x is not c
        near = C["parts"][n].get("free"); [setattr(h, "hide_render", (k != "ao" or near or C["parts"][m].get("free", False)) and m != n) for m, h in hi.items()]
        bpy.ops.object.select_all(action="DESELECT"); hi[n].select_set(True); c.select_set(True); bpy.context.view_layer.objects.active = c; b.cage_extrusion = .7 * SC; b.max_ray_distance = 1.8 * SC; bpy.ops.object.bake(type=typ)
    log("baked", k)
def px(i): a = np.array(i.pixels[:], dtype=np.float32).reshape(i.size[1], i.size[0], 4); k = TEX // i.size[0]; return a if k == 1 else a.repeat(k, 0).repeat(k, 1)
ao = px(img["ao"])[..., 0]; base = px(img["base"]); base[..., :3] *= (.4 + .6 * ao)[..., None]; img["base"].pixels = base.ravel(); mr = px(img["mr"])
orm = np.ones((TEX, TEX, 4), np.float32); orm[..., 0] = ao; orm[..., 1] = np.clip(mr[..., 1], .1, 1); orm[..., 2] = mr[..., 0]; io = bpy.data.images.new("orm", TEX, TEX, alpha=False); io.colorspace_settings.name = "Non-Color"; io.pixels = orm.ravel()
cov = base[..., :3].max(2) > .0005; log("colour 5/50/95", np.percentile(base[..., :3].mean(2)[cov] * 255, (5, 50, 95)).round().tolist(), "uv used", round(float(cov.mean()), 2))
os.makedirs(f"{HERE}/out", exist_ok=True); os.makedirs(f"{HERE}/work", exist_ok=True); np.save(f"{HERE}/out/{NAME}.share.npy", (np.clip(px(img["share"])[::-1, :, :3], 0, 1) * 255 + .5).astype(np.uint8))
N, L = nt.nodes, nt.links; bs = [x for x in N if x.type == "BSDF_PRINCIPLED"][0]
def tex(i): t = N.new("ShaderNodeTexImage"); t.image = i; i.pack(); return t
L.new(tex(img["base"]).outputs[0], bs.inputs["Base Color"]); nm = N.new("ShaderNodeNormalMap"); L.new(tex(img["normal"]).outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], bs.inputs["Normal"]); s = N.new("ShaderNodeSeparateColor"); L.new(tex(io).outputs[0], s.inputs[0]); L.new(s.outputs[1], bs.inputs["Roughness"]); L.new(s.outputs[2], bs.inputs["Metallic"])
g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree"); g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat"); gn = N.new("ShaderNodeGroup"); gn.node_tree = g; L.new(s.outputs[0], gn.inputs[0]); N.remove(node)
for h in list(hi.values()): m_ = h.data; bpy.data.objects.remove(h); bpy.data.meshes.remove(m_)

# ---------- skeleton: heads at the kit's joints
arm = bpy.data.objects.new("rig", bpy.data.armatures.new("rig")); sc.collection.objects.link(arm); bpy.ops.object.select_all(action="DESELECT"); bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode="EDIT")
for n, (par, head, tail) in C["bones"].items():
    e = arm.data.edit_bones.new(n); e.head, e.tail = Vector((np.array(head, float) - ORG) * SC), Vector((np.array(tail, float) - ORG) * SC)
    if par: e.parent = arm.data.edit_bones[par]
bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.select_all(action="DESELECT")
for c in L_: c.select_set(True); c.hide_render = False
bpy.context.view_layer.objects.active = L_[0]; bpy.ops.object.join(); body = bpy.context.object; body.name = NAME; body.parent = arm; body.modifiers.new("a", "ARMATURE").object = arm
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=f"{HERE}/work/{NAME}.blend", compress=True); log("done", len(body.data.polygons), "tris")
