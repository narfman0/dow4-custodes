"""posefit.py -- <assembly.blend> <Pose.stl>: where the kit's posed, assembled figure has every part of the exploded assembly.

Equal pieces are found by their number of faces, the turn and shift by a least-squares fit over the faces in file order.
Writes work/pose.json: part -> 4x4 from assembly place to posed place."""
import bpy, sys, os, json
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0])
def soup(me, mw):
    n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ np.array(mw)[:3, :3].T + np.array(mw)[:3, 3]; t = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", t); t = t.reshape(-1, 3)
    e = np.concatenate([t[:, :2], t[:, 1:]]); lab = np.arange(n)
    while True:
        l2 = lab.copy(); np.minimum.at(l2, e[:, 0], lab[e[:, 1]]); np.minimum.at(l2, e[:, 1], lab[e[:, 0]]); l2 = l2[l2]; l2 = l2[l2]
        if (l2 == lab).all(): break
        lab = l2
    f = lab[t[:, 0]]; u, c = np.unique(f, return_counts=True); o = np.argsort(-c)[:400]; return [(int(c[i]), v[t[f == u[i]]].mean(1)) for i in o]
P = {}
for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name != "Cube"]: P[o.name] = soup(o.data, o.matrix_world)
bpy.ops.wm.stl_import(filepath=A[1]); pose = soup(bpy.context.object.data, np.eye(4)); print("PART pose pieces", len(pose), [c for c, _ in pose[:40]])
def fit(a, b):
    ca, cb = a.mean(0), b.mean(0); U, S, Vt = np.linalg.svd((a - ca).T @ (b - cb)); d = np.sign(np.linalg.det(Vt.T @ U.T)); R = Vt.T @ np.diag([1, 1, d]) @ U.T; return R, cb - R @ ca, float(np.sqrt((((a - ca) @ R.T - (b - cb)) ** 2).sum(1).mean()))
out = {}
for n, sh in sorted(P.items()):
    best = []
    for c, a in sh[:3]:
        for k, (c2, b) in enumerate(pose):
            if abs(c - c2) <= 0 and c > 60: R, t, e = fit(a, b); best.append((e, k, c, R, t))
    best.sort(key=lambda x: x[0])
    for e, k, c, R, t in best[:2]:
        if e < .05:
            from mathutils import Matrix
            m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; out.setdefault(n, []).append(m.tolist()); print("PART", n, "faces", c, "piece", k, "err %.4f" % e, "turn", [round(x * 57.3, 1) for x in Matrix(R.tolist()).to_euler()], "shift", t.round(2).tolist())
    if n not in out: print("PART", n, "NOT in the pose; pieces", [c for c, _ in sh[:3]], "best", best[0][:3] if best else None)
json.dump(out, open("work/pose.json", "w"))
