"""Telemon heavy dreadnought: fist with twin plasma on the right, particle lance on the left, missile pod. Places of the parts:
telemon_places.json (places.py). Kit units of the posed figure (mm), it faces -Y, its left is +X; its right leg and fist arm are the
kit's own, the left leg, shoulder and shoulder guard are mirrored. Colours are decided on the straight figure's own numbers.
"""
import json, os
import numpy as np
from kits import Zo
D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "telemon_places.json"))); K = D["J"]; MID, YC = K["mid"], K["yc"]; FLOOR = K["ankle"][2] - 12.2 * .926
MIR = np.array([[-1, 0, 0, 2 * MID], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def hem(p):
    """The greave's hem a little higher than sculpted, so that a bent knee does not push it into the ground."""
    q = p.copy(); z = p[:, 2]; q[:, 2] = np.where(z < 16, 16 - (16 - z) * .82, z); return q
def warped(k, f): m = np.array(D["parts"][k][1]); i = np.linalg.inv(m); return lambda a: f(a @ m[:3, :3].T + m[:3, 3]) @ i[:3, :3].T + i[:3, 3]
def part(k, bone, zone, mir=False, **kw):
    f, m = D["parts"][k]; m = np.array(m); return dict(file="tel/" + f, bone=bone, at=MIR @ m if mir else m, zone=lambda p, r: zone(p @ m[:3, :3].T + m[:3, 3], r), **kw)
hyp = np.hypot; one = lambda k: lambda p, r: Zo(p, k).out()
def torso(p, r):
    x, y, z = p.T; x = np.abs(x - MID); y = y - YC; q = Zo(p, "gold"); q.on((z < 68.1) & (y > -12.3) & (y < 14.2), "black")          # hoses, ring
    q.on((x < 6.8) & (z > 79.5) & (z < 91.8) & (y > -10.9) & (y < 0), "black"); q.on((hyp(x - 7.8, z - 87.8) < 1.) & (y < -7.8), "glow")      # recess, lamps
    q.on((x > 6.5) & (x < 16) & (z > 78.5) & (z < 88) & (y > 11) & (hyp(x - 11.3, (z - 81) * .75) < 4.3), "black"); q.on((x > 1.2) & (x < 4.4) & (z > 79.8) & (z < 89) & (y > 11.6), "steel"); q.on((x < 2.1) & (z > 66.8) & (z < 81) & (y > 14.9), "red")
    q.on((y < -17.2) & (x < 14.8) & (z > 61.6) & (z < 75.8), "gold2"); q.on((z > 66.8) & (z < 76.2) & (y > 3.1) & (y < 14.2) & (x > 13.8), "steel"); return q.out()
def waist(p, r): x, y, z = p.T; x = np.abs(x - MID); y = y - YC; return Zo(p, "gold").on((hyp(x, z - 56.2) < 6.2) & (y < -10.8), "gold2").on(z > 60.4, "black").on((hyp(y, z - 51) < 4.6) & (x > 4.5) & (x < 10.4), "black").out()
def thigh(p, r): x, y, z = p.T; d = hyp(y - K["knee"][1], z - K["knee"][2]); h = hyp(y - K["hip"][1], z - K["hip"][2]); return Zo(p, "gold").on(z > 57, "gold2").on(d < 5.75, "black").on((d < 2.6) & (np.abs(x - K["hip"][0]) > 4.6), "steel").on((h < 6) & (x > 5.6), "black").on((x > 7.8) & (np.abs(y - K["hip"][1]) < 1.4) & (z > 37) & (z < 45), "steel").out()
def shin(p, r): x, y, z = p.T; x = np.abs(x - 5.2); return Zo(p, "gold").on((x < 6) & (y > 76.4) & (y < 91) & (z > 26), "black").on((y > 91.5) & (x < 5) & (z > 17) & (z < 27), "red").out()
def foot(p, r): return Zo(p, "gold").on(np.isin(r, (2, 5, 6)), "black").on((p[:, 2] < FLOOR + 1.7), "black").on(r == 4, "gold2").on((r > 6) & (p[:, 2] > FLOOR + 1.7), "gold2").on(np.isin(r, (11, 12, 13, 10, 9, 8, 7)) & (p[:, 2] > FLOOR + 1.7), "gold").out()
def shield(c):
    def f(p, r): d = hyp(p[:, 1] - c[1], p[:, 2] - c[2]); return Zo(p, "red").on(d < 3.9, "gold").on(d > 14.6, "gold2").out()
    return f
def pad(p, r): x, y, z = p.T; return Zo(p, "gold").on(np.isin(r, (2, 3)), "red").on(r == 1, "steel").on(r > 3, "gold2").out()
def shoulder(p, r): return Zo(p, "black").on(r == 0, "gold2").on(r == 2, "steel").on((r > 2) & (p[:, 0] > K["shoulder"][0] - 6) & (np.abs(p[:, 1] - K["shoulder"][1]) > 5), "gold").out()
def fist(p, r): x, y, z = p.T; q = Zo(p, "black").on(r == 0, "gold").on(np.isin(r, (1, 2)), "steel").on(np.isin(r, (3, 4)), "glow").on(np.isin(r, (12, 13, 14, 15)), "gold2"); return q.out()
def farm(p, r): x, y, z = p.T; return Zo(p, "gold").on((y < 75.2) & (z > 57), "gold2").out()
def gun(p, r):
    x, y, z = p.T; q = Zo(p, "black").on(y > 78, "gold").on((y > 78) & (z > 60.5), "black").on((y < 80) & (y > 58), "gold").on((y < 58) & (y > 40.5), "steel").on(y < 28.5, "gold2").on((y < 16.5), "steel"); q.on((y > 100) & (z > 58), "steel"); q.on((y > 78) & (z + (x - 50.5) * .27 < 55.5), "red"); return q.out()
def pod(p, r): x, y, z = p.T; return Zo(p, "gold").on((r == 0) & (y < 77.2) & (z > 99.6) & (z < 106.4) & (np.abs(x - MID) < 9), "black").on((r == 0) & (y < 75.7), "steel").on(np.isin(r, (1, 2, 3)), "black").on((r == 0) & (y > 93.2) & (z > 100) & (z < 106.4), "steel").out()
def mount(p, r): return Zo(p, "steel").on(p[:, 2] < 96.5, "gold").on(r == 1, "black").out()
def head(p, r): return Zo(p, "gold").on(r == 1, "gold2").on(r == 2, "glow").on(r == 6, "red").on(np.isin(r, (3, 4, 5)), "gold2").out()
def face(p, r): return Zo(p, "gold").on(p[:, 2] < 80.6, "gold2").out()

parts = {"torso": part("torso", "dn_chest", torso, tris=1.2), "waist": part("waist", "dn_pelvis", waist), "head": part("head", "dn_head", head, tris=1.4, small=1.2), "face": part("face", "dn_chest", face), "pod": part("pod", "dn_pod", pod, tris=1.1, small=1.8), "mount": part("mount", "dn_chest", mount, tris=.7),
    "uarm_r": part("uarm_r", "dn_arm_r", one("gold2"), tris=.8), "elbow_r": part("elbow_r", "dn_arm_r", one("black")), "farm_r": part("farm_r", "dn_farm_r", farm), "fist": part("fist", "dn_hand_r", fist, tris=1.2), "eguard_r": part("eguard_r", "dn_farm_r", one("red")), "eshield_r": part("eshield", "dn_elbow_r", shield(K["elbow_r"]), tris=.8),
    "uarm_l": part("uarm_l", "dn_arm_l", one("gold2"), tris=.8), "elbow_l": part("elbow_l", "dn_arm_l", one("black")), "gun": part("gun", "dn_farm_l", gun, tris=1.25), "eshield_l": part("eshield", "dn_elbow_l", shield(K["elbow_r"]), True, tris=.8)}
for s, m in (("r", False), ("l", True)):
    parts.update({"thigh_" + s: part("thigh", "dn_thigh_" + s, thigh, m), "shin_" + s: part("shin", "dn_shin_" + s, shin, m, tris=1.1, warp=warped("shin", hem)), "foot_" + s: part("foot", "dn_foot_" + s, foot, m), "knee_" + s: part("knee", "dn_knee_" + s, shield(K["knee"]), m, tris=.8), "ball_" + s: part("ball", "dn_chest", one("black"), m, tris=.5), "shoulder_" + s: part("shoulder", "dn_arm_" + s, shoulder, m, tris=.8), "pad_" + s: part("pad", "dn_pad_" + s, pad, m, tris=1.1)})

X = lambda s, p: tuple(p) if s == "r" else (2 * MID - p[0], p[1], p[2]); off = lambda p, x, y, z: (p[0] + x, p[1] + y, p[2] + z)
J = {"pelvis": (MID, YC, K["hip"][2]), "chest": (MID, YC, 61.5), "head": (MID, 76.5, 82.6), "pod": (MID, 86.4, 98.4), "elbowr": tuple(K["elbow_r"]), "wristr": tuple(K["wrist_r"]), "elbowl": tuple(K["elbow_l"]), "wristl": off(K["elbow_l"], 0, -10, 0)}
for s in "lr": J.update({"hip" + s: X(s, K["hip"]), "knee" + s: X(s, K["knee"]), "ankle" + s: X(s, K["ankle"]), "arm" + s: X(s, K["shoulder"]), "pad" + s: X(s, K["shoulder"])})
bones = {"dn_root": (None, (MID, YC, FLOOR), (MID, YC, FLOOR + 6)), "dn_pelvis": ("dn_root", J["pelvis"], off(J["pelvis"], 0, 0, 8)), "dn_chest": ("dn_pelvis", J["chest"], off(J["chest"], 0, 0, 20)), "dn_head": ("dn_chest", J["head"], off(J["head"], 0, 0, 7)), "dn_pod": ("dn_chest", J["pod"], off(J["pod"], 0, -8, 0))}
for s in "lr":
    j = lambda k: J[k + s]
    bones.update({"dn_thigh_" + s: ("dn_pelvis", j("hip"), j("knee")), "dn_shin_" + s: ("dn_thigh_" + s, j("knee"), j("ankle")), "dn_foot_" + s: ("dn_shin_" + s, j("ankle"), off(j("ankle"), 0, -12, -9)), "dn_knee_" + s: ("dn_thigh_" + s, j("knee"), off(j("knee"), 0, 9, 1)),
        "dn_pad_" + s: ("dn_chest", j("pad"), off(j("pad"), 0, 0, 12)), "dn_arm_" + s: ("dn_pad_" + s, j("arm"), j("elbow")), "dn_farm_" + s: ("dn_arm_" + s, j("elbow"), j("wrist")), "dn_elbow_" + s: ("dn_arm_" + s, j("elbow"), off(j("elbow"), 0, 8, 2))})
bones["dn_hand_r"] = ("dn_farm_r", J["wristr"], off(J["wristr"], -2, 0, -9)); GX = D["parts"]["gun"]
bones["marker_gun_muzzle"] = ("dn_farm_l", (50.8, 13., 60.), (50.8, 9., 60.)); bones["marker_plasma_r"] = ("dn_hand_r", (-26.8, 83.2, 40.5), (-27.6, 83.2, 37.5)); bones["marker_missiles"] = ("dn_pod", (MID, 74, 103), (MID, 70, 103))
def extra(M, P, H): M["dn_pod"] = (M["dn_chest"][0] @ H["E"](*P["pd"]), H["at"]("dn_chest", H["J"]["pod"]))
C = dict(sc=6. / (108.3 - FLOOR), origin=(MID, YC, FLOOR), budget=28000, small=2.6, voxel=.26, parts=parts, bones=bones, J=J, guns="l", weapon="dn_farm_l", padfollow=.22, base={"pd": (0, 0, 0)}, extra=extra, height=6.)
