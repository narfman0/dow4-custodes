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
Y = RZ(-8.46)
START = {"Pauldron": ([Y @ RY(a) for a in (-8, 0, 8)], (-8, 80, 93)), "Pauldron.001": ([Y @ RY(a) for a in (-8, 0, 8)], (41, 80, 93)), "Face Guard": ([Y @ RX(a) for a in (-10, 0, 10)], (15, 67, 84)), "Missile Pod Mount": ([Y], (17, 84, 97)), "Foot": ([RZ(a) for a in (-10, 0)], (6, 71, 11)), "Foot.001": ([RZ(a) for a in (0, 10)], (30, 91, 11)),
    "Iliator Particle Lance": ([Y @ RY(r) @ RX(90) for r in range(0, 360, 30)], (52, 55, 62)), "Arm Joint Lower Gun": ([Y @ RY(r) for r in (-30, 0, 30, 60, 90)] + [Y @ RY(r) @ RX(180) for r in (-30, 0, 30, 60, 90)], (48, 80, 72)), "Shield Arms": ([Y @ RY(15) @ RX(a) for a in range(-90, 91, 30)], (-20, 84, 70)), "Shield Arms.001": ([Y @ RY(-26.7) @ RX(a) for a in range(-90, 91, 30)], (60, 84, 72)), "Caestus Upper": ([Y @ RY(15) @ RZ(a) for a in (0, 90, 180, 270)], (-15, 84, 59))}
pose = json.load(open("work/pose.json"))
for n, (Rs, mid) in START.items():
    a = P[n]; c = (a.min(0) + a.max(0)) / 2; s = a[rng.permutation(len(a))[:250]]; res = []
    for R, dx, dy, dz in itertools.product(Rs, (-4, 0, 4), (-6, 0, 6), (-4, 0, 4)): res.append(slide(s, R, np.array(mid) + (dx, dy, dz) - R @ c, 14))
    res.sort(key=lambda r: r[0]); s = a[rng.permutation(len(a))[:700]]; res = sorted((icp(s, *slide(s, r[1], r[2], 40)[1:], 90) for r in res[:16]), key=lambda r: r[0]); s = a[rng.permutation(len(a))[:3000]]; best = min((icp(s, r[1], r[2], 60) for r in res[:2]), key=lambda r: r[0]); e, R, t = best; q = a @ R.T + t; m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; pose[n] = [m.tolist()]
    print("PART", n, "err %.3f" % e, "turn", [round(x * 57.3, 1) for x in Matrix(R.tolist()).to_euler()], "shift", t.round(2).tolist(), "box", q.min(0).round(1).tolist(), q.max(0).round(1).tolist(), flush=True)
json.dump(pose, open("work/pose.json", "w"))
