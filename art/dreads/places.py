"""places.py -- <assembly.blend>: the Telemon standing straight. Reads work/pose.json (posefit.py, icp.py, icp2.py: every part of the
exploded assembly laid onto the kit's posed figure), solves the joints from its two differently bent sides and writes
telemon_places.json: file -> 4x4 from the STL's own numbers to the straight figure, and the joints."""
import bpy, sys, json, math, os
import numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); pose = {k: [np.array(m) for m in v] for k, v in json.load(open("work/pose.json")).items()}; OB = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
def loc(o): n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get("co", v); return v.reshape(-1, 3)
P = {n: loc(o) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3] for n, o in OB.items()}
def M(R=np.eye(3), t=(0, 0, 0)): m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t; return m
def turn(a, ax, about): R = np.array(Matrix.Rotation(math.radians(a), 3, ax)); c = np.array(about, float); return M(R, c - R @ c)
def ap(m, p): return np.asarray(p, float) @ m[:3, :3].T + m[:3, 3]
def meet(T1, U1, T2, U2, ij):
    """Point a (part T) and b (part U), in the plane ij, that coincide in both poses."""
    i = list(ij); F = np.zeros((4, 4)); h = np.zeros(4)
    for k, (T, U) in enumerate(((T1, U1), (T2, U2))): F[2 * k:2 * k + 2, :2] = T[np.ix_(i, i)]; F[2 * k:2 * k + 2, 2:] = -U[np.ix_(i, i)]; h[2 * k:2 * k + 2] = U[i, 3] - T[i, 3]
    s, *_ = np.linalg.lstsq(F, h, rcond=None); return s[:2], s[2:]
g = lambda n, k=0: pose[n][k]; f1 = lambda v: np.round(np.asarray(v, float), 2).tolist()
W = g("Waist"); mid = (P["Waist"][:, 0].min() + P["Waist"][:, 0].max()) / 2 + W[0, 3]; yc = -.7 + W[1, 3]
out, J = {}, {}; box = lambda q: (f1(q.min(0)), f1(q.max(0))); cx = lambda n: (P[n][:, 0].min() + P[n][:, 0].max()) / 2
K = {"Leg Upper": "Leg_Upper.stl", "Iliator Particle Lance": "Iliator_Particle_Lance.stl"}
def stl(n):
    """The STL's own numbers -> the exploded assembly (its objects had their origins moved)."""
    f = f"../kits/tel/{n.replace('.001', '').replace(' ', '_')}.stl"; before = set(bpy.data.objects); bpy.ops.wm.stl_import(filepath=f); o = (set(bpy.data.objects) - before).pop(); a, b = loc(o), loc(OB[n]); bpy.data.objects.remove(o); d = b.min(0) - a.min(0); e = np.abs(np.ptp(a, axis=0) - np.ptp(b, axis=0)).max(); assert e < .02, (n, e); return np.array(OB[n].matrix_world) @ M(t=d)
def put(k, n, m): out[k] = [n.replace(".001", "").replace(" ", "_") + ".stl", (m @ stl(n)).tolist()]; print("PART", k, *box(ap(m, P[n])))
put("waist", "Waist", W)
# right leg (x < 0): ball and knee disc read off the part itself (t_ul.png), the hip seat from both posed legs, the shin's knee and ankle too
ball, disc = np.array((-.15, 29.85)), np.array((-.15, 10.94)); at2 = lambda n, p: ap(g(n), (0, *p))[1:]; inv2 = lambda n, p: ap(np.linalg.inv(g(n)), (0, *p))[1:]
hips = [at2("Leg Upper", ball), at2("Leg Upper.001", ball)]; hip = np.mean(hips, 0); kl = np.mean([inv2("Leg Lower", at2("Leg Upper", disc)), inv2("Leg Lower.001", at2("Leg Upper.001", disc))], 0)
fb = lambda n: ap(g(n), (cx(n), 2.1, -37.6))[1:]; an = [inv2("Leg Lower", fb("Foot")), inv2("Leg Lower.001", fb("Foot.001"))]; al = np.mean(an, 0); print("PART hips", [f1(h) for h in hips], "knee in shin", f1(kl), "ankles in shin", [f1(a) for a in an])
up = M(t=(g("Leg Upper")[0, 3], *(hip - ball))); knee = hip - ball + disc; lo = M(t=(g("Leg Upper")[0, 3], *(knee - kl))); ank = knee - kl + al; lx = cx("Leg Upper") + up[0, 3]
put("thigh", "Leg Upper", up); put("shin", "Leg Lower", lo); fs = .926; put("foot", "Foot", M(np.eye(3) * fs, np.array((cx("Leg Lower") + lo[0, 3], *ank)) - fs * np.array((cx("Foot"), 2.1, -37.6))))
def shield(k, n, boss, x, to, a): m = M(np.array(Matrix.Rotation(math.radians(a), 3, "X"))); m[:3, 3] = np.array((x, *to)) - m[:3, :3] @ np.array(boss); out[k] = [n + ".stl", m.tolist()]
shield("knee", "Shield_Leg", (16.1, -23.2, 4.4), .98, knee, -80)
# hull: yaw undone about its own axis, axis on the waist's
T0 = g("Torso"); ax = ap(T0, (cx("Torso"), -1.2, 0)); U = M(t=(mid - ax[0], yc - ax[1], 0)) @ turn(8.46, "Z", ax)
for k, n in (("torso", "Torso"), ("head", "Head"), ("pod", "Missile Pod"), ("mount", "Missile Pod Mount"), ("shoulder", "Shoulder"), ("ball", "Shoulder Ball Joint"), ("pad", "Pauldron")): put(k, n, U @ (g(n) if n != "Shoulder Ball Joint" else min(pose[n], key=lambda m: ap(m, P[n].mean(0))[0])))
fc = (P["Face Guard"].min(0) + P["Face Guard"].max(0)) / 2; put("face", "Face Guard", M(np.eye(3) * 1.18, np.array((mid, 70.6, 82.8)) - 1.18 * fc))      # the posed one is larger and did not fit by points: by eye
q = ap(U @ g("Shoulder"), P["Shoulder"]); sh = (q.min(0) + q.max(0)) / 2; print("PART shoulder drum", f1(sh))
# fist arm: stays splayed 15 degrees as posed; gun arm: turned in from 26.7 to 15 about the drum
FX = np.diag([-1, 1, 1, 1.]); FX[0, 3] = 2 * mid; shl = ap(FX, sh); G = turn(11.7, "Y", shl); aU = sorted((U @ m for m in pose["Arm Joint Upper"]), key=lambda m: ap(m, P["Arm Joint Upper"].mean(0))[0])
put("uarm_r", "Arm Joint Upper", aU[0]); put("elbow_r", "Arm Joint Lower", U @ min(pose["Arm Joint Lower"], key=lambda m: ap(m, P["Arm Joint Lower"].mean(0))[0])); put("farm_r", "Caestus Upper", U @ g("Caestus Upper")); put("fist", "Caestus", U @ g("Caestus")); put("eguard_r", "Caestus Elbow Armour", U @ g("Caestus Elbow Armour"))
put("uarm_l", "Arm Joint Upper", G @ aU[1]); put("elbow_l", "Arm Joint Lower Gun", G @ U @ g("Arm Joint Lower Gun")); put("gun", "Iliator Particle Lance", G @ U @ g("Iliator Particle Lance"))
of = lambda k, p: ap(np.array(out[k][1]), p); er = of("elbow_r", (20.45, 38.04, 7.4)); wr = of("fist", (12.5, 11.5, 1.)); el = of("elbow_l", (14.95, 11.4, 5.6)); ex = of("elbow_r", (13., 38.04, 7.4)), of("elbow_r", (27.9, 38.04, 7.4)); outer = min(ex, key=lambda p: p[0]); print("PART elbow r", f1(er), "outer end", f1(outer), "wrist", f1(wr), "elbow l", f1(el))
T15 = turn(15, "Y", er); shield("eshield", "Shield_Arms", (-6.1, 31.2, 3.9), er[0] - 7.4, er[1:], -75); out["eshield"][1] = (T15 @ np.array(out["eshield"][1])).tolist()
J = dict(mid=mid, yc=yc, hip=[lx, *hip], knee=[lx, *knee], ankle=[lx, *ank], shoulder=f1(sh), elbow_r=f1(er), wrist_r=f1(wr), elbow_l=f1(el)); J = {k: f1(v) if np.ndim(v) else round(float(v), 2) for k, v in J.items()}; print("PART", J)
json.dump({"J": J, "parts": out}, open("telemon_places.json", "w"), indent=0)
