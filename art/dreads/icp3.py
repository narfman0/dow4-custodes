"""icp.py -- <assembly.blend> <Pose.stl>: parts posefit.py could not match by faces: laid onto the posed figure by closest points (many starts, the best
70 % of the points count). A sharp seat reads under 0.1. Adds to work/pose.json."""
import bpy, sys, json, math, itertools
import numpy as np
from mathutils import Matrix
from mathutils.kdtree import KDTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); rng = np.random.default_rng(1)
P = {}
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); P[o.name] = v.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]
bpy.ops.wm.stl_import(filepath=A[1]); me = bpy.context.object.data; n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); v = v[rng.permutation(n)[:400000]]
kd = KDTree(len(v)); [kd.insert(p, i) for i, p in enumerate(v)]; kd.balance()
def near(q): return np.array([kd.find(p)[0] for p in q])
def rigid(a, b): ca, cb = a.mean(0), b.mean(0); U, S, Vt = np.linalg.svd((a - ca).T @ (b - cb)); d = np.sign(np.linalg.det(Vt.T @ U.T)); R = Vt.T @ np.diag([1, 1, d]) @ U.T; return R, cb - R @ ca
def icp(a, R, t, it, keep=.7):
    for _ in range(it):
        q = a @ R.T + t; m = near(q); d = np.linalg.norm(q - m, axis=1); k = d <= np.quantile(d, keep); R, t = rigid(a[k], m[k])
    q = a @ R.T + t; d = np.linalg.norm(q - near(q), axis=1); return float(np.sqrt((np.sort(d)[:int(len(d) * keep)] ** 2).mean())), R, t
RZ = lambda a: np.array(Matrix.Rotation(math.radians(a), 3, "Z")); RX = lambda a: np.array(Matrix.Rotation(math.radians(a), 3, "X")); RY = lambda a: np.array(Matrix.Rotation(math.radians(a), 3, "Y"))
def slide(a, R, t, it, keep=.7):            # shift only
    for _ in range(it): q = a @ R.T + t; m = near(q) - q; d = np.linalg.norm(m, axis=1); k = d <= np.quantile(d, keep); t = t + m[k].mean(0) * 1.4
    q = a @ R.T + t; d = np.linalg.norm(q - near(q), axis=1); return float(np.sqrt((np.sort(d)[:int(len(d) * keep)] ** 2).mean())), R, t
def simil(a, b): ca, cb = a.mean(0), b.mean(0); R, _ = rigid(a, b); k = ((b - cb) * ((a - ca) @ R.T)).sum() / ((a - ca) ** 2).sum(); return R * k, cb - R @ ca * k
def icps(a, R, t, it, keep=.7):             # turn, shift and SIZE: some parts of the posed figure are larger than the ones to print
    for _ in range(it): q = a @ R.T + t; m = near(q); d = np.linalg.norm(q - m, axis=1); k = d <= np.quantile(d, keep); R, t = simil(a[k], m[k])
    q = a @ R.T + t; d = np.linalg.norm(q - near(q), axis=1); return float(np.sqrt((np.sort(d)[:int(len(d) * keep)] ** 2).mean())), R, t
Y = RZ(-8.46)
START = {k: k for k in A[2].split(",")} if len(A) > 2 else {k: k for k in ("Pauldron", "Pauldron.001", "Foot", "Foot.001", "Face Guard", "Missile Pod Mount")}      # sizes and shifts to start from
pose = json.load(open("work/pose.json"))
for n in START:
    a = P[n]; m0 = np.array(pose[n][0]); c = (a.min(0) + a.max(0)) / 2; q0 = c @ m0[:3, :3].T + m0[:3, 3]; res = []; R0 = m0[:3, :3] if n[:3] in ("Leg", "Tor") else (Y if n[:4] != "Foot" else np.eye(3)); s = a[rng.permutation(len(a))[:700]]
    for k in (.93, 1., 1.05, 1.1, 1.15, 1.2, 1.28):
        for d in ((0, -1, 0), (0, 1, 0), (0, 0, 2), (0, 0, -2), (0, -4, 0), (0, 4, 0)): R = R0 * k; res.append(icps(s, R, q0 + d - R @ c, 90, .75))
    res.sort(key=lambda r: r[0]); s = a[rng.permutation(len(a))[:3000]]; e, R, t = icps(s, res[0][1], res[0][2], 80, .8); k = np.linalg.det(R) ** (1 / 3); q = a @ R.T + t; m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; pose[n] = [m.tolist()]
    print("PART", n, "err %.3f" % e, "size %.3f" % k, "turn", [round(x * 57.3, 1) for x in Matrix((R / k).tolist()).to_euler()], "shift", t.round(2).tolist(), "box", q.min(0).round(1).tolist(), q.max(0).round(1).tolist(), flush=True)
json.dump(pose, open("work/pose.json", "w"))
