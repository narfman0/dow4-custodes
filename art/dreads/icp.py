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
RZ = lambda a: np.array(Matrix.Rotation(math.radians(a), 3, "Z")); RX = lambda a: np.array(Matrix.Rotation(math.radians(a), 3, "X"))
# part: yaw, pitches to try, where its middle lies in the pose (read off the grid picture)
START = {"Torso": (-8.4, (0,), (15, 82, 78)), "Waist": (0, (0,), (18, 86, 50)), "Leg Lower": (0, (-16, -8, 0, 8), (5, 72, 27)), "Leg Lower.001": (0, (0, 10, 20, 30), (30, 85, 24)), "Leg Upper": (0, (-20, -10, 0, 10, 20), (3, 80, 45)), "Leg Upper.001": (0, (-20, -10, 0, 10, 20), (32, 82, 45)), "Foot": (0, (0,), (6, 72, 9)), "Foot.001": (0, (0,), (30, 90, 9)),
    "Shield Leg": (0, (-45, -30, -15, 0, 15, 30), (-4, 80, 32)), "Shield Leg.001": (0, (-45, -30, -15, 0, 15, 30), (39, 94, 32)), "Pauldron": (-8.4, (0,), (-8, 80, 93)), "Pauldron.001": (-8.4, (0,), (41, 80, 93)), "Face Guard": (-8.4, (0,), (15, 64, 82)), "Missile Pod": (-8.4, (0,), (15, 80, 103)), "Missile Pod Mount": (-8.4, (0,), (16, 86, 98)), "Caestus Upper": (-8.4, (0,), (-12, 80, 58))}
pose = json.load(open("work/pose.json"))
for n, (yaw, pit, mid) in START.items():
    a = P[n]; c = (a.min(0) + a.max(0)) / 2; s = a[rng.permutation(len(a))[:250]]; res = []
    for px, dx, dy, dz in itertools.product(pit, (-4, 0, 4), (-9, -3, 3, 9), (-5, 0, 5)): R = RZ(yaw) @ RX(px); res.append(icp(s, R, np.array(mid) + (dx, dy, dz) - R @ c, 14))
    res.sort(key=lambda r: r[0]); s = a[rng.permutation(len(a))[:700]]; res = sorted((icp(s, r[1], r[2], 90) for r in res[:14]), key=lambda r: r[0]); s = a[rng.permutation(len(a))[:3000]]; best = min((icp(s, r[1], r[2], 60) for r in res[:2]), key=lambda r: r[0]); e, R, t = best; q = a @ R.T + t; m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; pose[n] = [m.tolist()]
    print("PART", n, "err %.3f" % e, "turn", [round(x * 57.3, 1) for x in Matrix(R.tolist()).to_euler()], "shift", t.round(2).tolist(), "box", q.min(0).round(1).tolist(), q.max(0).round(1).tolist(), flush=True)
json.dump(pose, open("work/pose.json", "w"))
