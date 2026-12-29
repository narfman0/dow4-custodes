"""Contemptor-Achillus with dreadspear: kit parts, joints, colours. Kit units (mm), it faces -Y, its left is +X.

The kit stands straight with the arms hanging and the spear level in the right fist: that is the rest pose. The right leg and
the left arm are the kit's other side mirrored about MID. The left hand is the gripping one of the two-handed spear file.
"""
import numpy as np
from kits import Zo
MID = -.55; K = "ach/"
MIR = np.array([[-1, 0, 0, 2 * MID], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])
def T(x, y, z): m = np.eye(4); m[:3, 3] = x, y, z; return m
AX = -19.0                                   # middle of the kit's (right) arm
BR = np.array((-20.6, -1.4, 39.6)); BL = np.array((-18.9, 31.25, 39.9))      # wrist balls on the two-handed spear
WR = np.array((AX, 0, 39.6)); WL = np.array((2 * MID - AX, 0, 39.6)); ONSHAFT = BL - BR    # left wrist seen from the right one, on the shaft
SPEAR = "Achillies_Dreadspear_2_Hands.stl"; HANDL = lambda p, r: np.isin(r, (4, 6, 7, 18, 19)) & (p[:, 1] > 20); HANDR = lambda p, r: np.isin(r, (6, 7, 18, 19)) & (p[:, 1] < 20)      # equal pieces: told apart by place, not by number

def hem(p):
    """The greave ends a finger above the floor: raised a little, so a bent knee does not push its hem into the ground."""
    q = p.copy(); z = p[:, 2]; q[:, 2] = np.where(z < 11, 11 - (11 - z) * .8, z); return q
one = lambda k: lambda p, r: Zo(p, k).out()
def torso(p, r):
    x, y, z = p.T; x = np.abs(x - MID); q = Zo(p, "gold").on(np.isin(r, (1, 2)), "red").on((r > 2), "gold2")
    a = r == 0; q.on(a & (z < 53) & (y > -9.5) & (y < 11), "black")                                  # hoses and the ring under the hull
    q.on(a & (x < 5) & (z > 61.5) & (z < 71.3) & (y > -8.4) & (y < 0), "black")                        # recess behind the head
    q.on(a & (np.hypot(x - 6.05, z - 68.2) < .75) & (y < -6), "glow")                                 # two lamps
    q.on(a & (x > 5) & (x < 12.4) & (z > 61) & (z < 68.5) & (y > 8.5) & (np.hypot(x - 8.7, (z - 63) * .75) < 3.3), "black")    # exhaust grilles
    q.on(a & (x > .9) & (x < 3.4) & (z > 62) & (z < 69) & (y > 9), "steel")                          # coils
    q.on(a & (x < 1.6) & (z > 52) & (z < 63) & (y > 11.5), "red")
    q.on(a & (y < -13.1) & (x < 11.2) & (z > 48) & (z < 58.8), "gold2"); q.on(a & (z > 52) & (z < 59.2) & (y > 2.4) & (y < 11) & (x > 10.7), "steel"); return q.out()
def waist(p, r):
    x, y, z = p.T; x = np.abs(x - MID); q = Zo(p, "gold").on((np.hypot(x, z - 43.3) < 4.8) & (y < -8.35), "gold2"); q.on(z > 46.5, "black"); q.on((np.hypot(y, z - 38.7) < 3.3) & (x < 8) & (x > 4), "black"); return q.out()
def thigh(p, r): q = Zo(p, "gold").on(np.isin(r, (1, 2, 3)), "gold2").on(r == 5, "black").on(np.isin(r, (7, 8)), "steel"); q.on((r == 0) & (p[:, 2] < 29.8), "black"); q.on((r == 0) & (np.hypot(p[:, 1] + .2, p[:, 2] - 25.2) < 2.6) & (np.abs(p[:, 0] - 12.8) > 4.2), "steel"); return q.out()
def shin(p, r): x, y, z = p.T; return Zo(p, "gold").on((y > 5.4) & (z > 14.5) & (z < 21) & (np.abs(x - 12.7) < 4.4), "red").on((np.abs(x - 12.7) < 4.2) & (y > -6.6) & (z > 21), "black").out()
def disc(c):
    """Round guard on a joint: red field, bright rim and boss."""
    def f(p, r):
        d = np.hypot(p[:, 1] - c[0], p[:, 2] - c[1]); q = Zo(p, "red"); q.on(d < 2.5, "gold"); q.on(d > 11.2, "gold2"); return q.out()
    return f
def foot(p, r): return Zo(p, "gold").on(np.isin(r, (2, 5, 6)), "black").on((r == 1) & (p[:, 2] < 1.15), "black").on(r == 4, "gold2").on(r > 6, "gold2").out()
def pad(p, r): return Zo(p, "gold2").on(r == 2, "gold").on(np.isin(r, (0, 1, 3)), "black").on(r == 5, "gold").on(r == 6, "red").out()
def farm(p, r): return Zo(p, "gold").on(np.isin(r, (1, 3)), "gold2").on(r == 4, "black").out()
def bolter(p, r): return Zo(p, "black").on(r == 0, "steel").on(r == 2, "gold").on((r == 1) & (p[:, 0] < -28.6), "gold2").out()
def head(p, r): return Zo(p, "gold").on(np.isin(r, (1,)), "gold2").on(r == 2, "glow").on(r == 6, "red").on(np.isin(r, (3, 4, 5)), "gold2").on((r == 0) & (p[:, 1] < -6.5) & (p[:, 2] < 66.6), "black").out()
def spear(p, r):
    x, y, z = p.T; q = Zo(p, "gold").on(r == 2, "steel").on(np.isin(r, (0, 3, 9, 15)), "gold2").on(np.isin(r, (12, 17, 8, 21, 22)), "steel").on(np.isin(r, (5, 14)), "black").on(r == 11, "red")
    q.on((r == 1) & (y > -10) & (y < 3.5) & (z > 32) & ((x > -17.7) | (x < -22.6) | (z > 38) | (z < 33)), "black"); q.on((r == 1) & (y > 3.5) & (z < 33.4), "red"); q.on((r == 5) & (y < -34), "steel"); return q.out()

S = T(*(WR - BR)); parts = {
    "torso": dict(file=K + "Torso.stl", bone="dn_chest", zone=torso, tris=1.25), "waist": dict(file=K + "Waist.stl", bone="dn_pelvis", zone=waist),
    "head": dict(file=K + "Head.stl", bone="dn_head", zone=head, tris=1.6, small=.9), "face": dict(file=K + "Face_Guard.stl", bone="dn_chest", zone=lambda p, r: Zo(p, "gold").on(r > 1, "gold").on(r < 2, "gold2").out()),
    "spear": dict(file=K + SPEAR, bone="dn_weapon", at=S, keep=lambda p, r: ~HANDL(p, r) & ~HANDR(p, r), zone=spear, tris=1.1, free=True), "ballhr": dict(file=K + SPEAR, bone="dn_hand_r", at=S, keep=HANDR, zone=lambda p, r: Zo(p, "black").on(r > 17, "gold").out(), free=True),
    "handl": dict(file=K + SPEAR, bone="dn_hand_l", at=T(*(WL - BL)), keep=HANDL, zone=lambda p, r: Zo(p, "black").on(r > 17, "gold").out(), free=True, tris=1.3)}
for s, leg, armx in (("l", np.eye(4), MIR), ("r", MIR, np.eye(4))):
    parts.update({"thigh_" + s: dict(file=K + "Upper_Leg.stl", at=leg, bone="dn_thigh_" + s, zone=thigh), "shin_" + s: dict(file=K + "Lower_Leg.stl", at=leg, bone="dn_shin_" + s, zone=shin, warp=hem, tris=1.1), "foot_" + s: dict(file=K + "Foot.stl", at=leg, bone="dn_foot_" + s, zone=foot),
        "knee_" + s: dict(file=K + "Knee_Armor.stl", at=leg, bone="dn_knee_" + s, zone=disc((-.2, 25.2)), tris=.8), "pad_" + s: dict(file=K + "Shoulder.stl", at=armx, bone="dn_pad_" + s, zone=pad), "ball_" + s: dict(file=K + "Shoulder_Ball_Joint.stl", at=armx, bone="dn_chest", zone=one("black"), tris=.6),
        "uarm_" + s: dict(file=K + "Upper_Arm.stl", at=armx, bone="dn_arm_" + s, zone=lambda p, r: Zo(p, "gold2").on(r == 1, "black").out(), tris=.7), "elbow_" + s: dict(file=K + "Elbow.stl", at=armx, bone="dn_arm_" + s, zone=lambda p, r: Zo(p, "black").on(r == 1, "gold2").out(), tris=.8), "eguard_" + s: dict(file=K + "Elbow_Armor.stl", at=armx, bone="dn_elbow_" + s, zone=disc((-.15, 50.9)), tris=.8),
        "farm_" + s: dict(file=K + "Forearm.stl", at=armx, bone="dn_farm_" + s, zone=farm), "bolter_" + s: dict(file=K + "Lastrum_Storm_Bolter.stl", at=armx, bone="dn_farm_" + s, zone=bolter)})

X = lambda s, x: x if s == "l" else 2 * MID - x      # joints given for its left
J = {"pelvis": (MID, 0, 38.75), "chest": (MID, 0, 47.), "head": (MID, -5.5, 63.5)}
for s in "lr": J.update({"hip" + s: (X(s, 12.7), -.1, 38.75), "knee" + s: (X(s, 12.7), -.2, 25.2), "ankle" + s: (X(s, 12.6), 0, 8.4), "pad" + s: (X(s, 13.1), -.2, 65.2), "arm" + s: (X(s, 17.9), -.2, 64.5), "elbow" + s: (X(s, 17.9), -.15, 50.9), "wrist" + s: (X(s, 17.9), 0, 39.6)})
up = lambda p, z: (p[0], p[1], p[2] + z)
bones = {"dn_root": (None, (MID, 0, 0), (MID, 0, 6)), "dn_pelvis": ("dn_root", J["pelvis"], up(J["pelvis"], 7)), "dn_chest": ("dn_pelvis", J["chest"], up(J["chest"], 15)), "dn_head": ("dn_chest", J["head"], up(J["head"], 6))}
for s in "lr":
    j = lambda k: J[k + s]
    bones.update({"dn_thigh_" + s: ("dn_pelvis", j("hip"), j("knee")), "dn_shin_" + s: ("dn_thigh_" + s, j("knee"), j("ankle")), "dn_foot_" + s: ("dn_shin_" + s, j("ankle"), (j("ankle")[0], -10, 1)), "dn_knee_" + s: ("dn_thigh_" + s, j("knee"), (j("knee")[0], 9, 25)),
        "dn_pad_" + s: ("dn_chest", j("pad"), up(j("pad"), 6)), "dn_arm_" + s: ("dn_pad_" + s, j("arm"), j("elbow")), "dn_farm_" + s: ("dn_arm_" + s, j("elbow"), j("wrist")), "dn_elbow_" + s: ("dn_arm_" + s, j("elbow"), (j("elbow")[0], 8, 51)), "dn_hand_" + s: ("dn_farm_" + s, j("wrist"), up(j("wrist"), -6)),
        "marker_bolter_" + s: ("dn_farm_" + s, (X(s, 25.6), -.3, 30), (X(s, 25.6), -.3, 27))})
bones["dn_weapon"] = ("dn_hand_r", tuple(WR), (WR[0], -20, WR[2])); bones["marker_spear_muzzle"] = ("dn_weapon", (-18.5, -46, 36), (-18.5, -50, 36))
C = dict(sc=4.6 / 73.4, origin=(MID, 0, .15), budget=26500, parts=parts, bones=bones, J=J, onshaft=ONSHAFT, height=4.6)
