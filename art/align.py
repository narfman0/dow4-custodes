"""align.py -- <part> <reference part> <x0,x1,y0,y1,z0,z1>: shift that lays the box of one part over another version of it (nearest points)"""
import bpy, sys, os
import numpy as np
from mathutils.kdtree import KDTree
D = os.environ.get("KITS", os.path.expanduser("~/.cache/custodes")) + "/kits/"; a = sys.argv[sys.argv.index("--") + 1:]; bx = [float(v) for v in a[2].split(",")]
def L(f): bpy.ops.wm.stl_import(filepath=D + f); o = bpy.context.object; p = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", p); return p.reshape(-1, 3)
A, B = L(a[0]), L(a[1]); A = A[(A[:, 0] > bx[0]) & (A[:, 0] < bx[1]) & (A[:, 1] > bx[2]) & (A[:, 1] < bx[3]) & (A[:, 2] > bx[4]) & (A[:, 2] < bx[5])]; rng = np.random.default_rng(1); S = A[rng.choice(len(A), min(1500, len(A)), False)]; B = B[rng.choice(len(B), min(60000, len(B)), False)]
kd = KDTree(len(B)); [kd.insert(v, i) for i, v in enumerate(B)]; kd.balance(); best = (9, None)
for dx in (-4, 0, 4):
    for dy in (-4, 0, 4):
        for dz in (-4, 0, 4):
            t = np.array([dx, dy, dz], float)
            for _ in range(25):
                f = [kd.find(v) for v in S + t]; d = np.array([x[2] for x in f]); q = d <= np.percentile(d, 65); s = (np.array([x[0] for x in f]) - S - t)[q].mean(0); t += s
                if np.linalg.norm(s) < 1e-3: break
            e = d[q].mean()
            if e < best[0]: best = (e, t)
print("PART shift", best[1].round(2).tolist(), "rest", round(float(best[0]), 3), "mm", len(A), "points")
