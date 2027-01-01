"""Print kits -> units: which files, where the joints are in the sculpted pose, what is painted how. Used by fit_human.py.

Coordinates are the kit's own (mm, figure faces -Y, its left is +X), read off grid pictures (grid.py) and cuts (slices.py).
"""
import numpy as np
# zone: dark, light (sRGB), metal, where the light one starts (pointiness), roughness
PALETTE = {
    "gold": ((98, 58, 18), (244, 190, 92), .62, .50, .44), "gold2": ((122, 80, 34), (252, 220, 140), .62, .49, .40), "red": ((44, 4, 7), (150, 22, 26), 0., .50, .62), "plume": ((40, 3, 6), (168, 26, 28), 0., .50, .70),
    "steel": ((60, 64, 72), (206, 210, 216), .9, .50, .28), "black": ((12, 11, 13), (66, 62, 64), .3, .51, .50), "leather": ((40, 16, 12), (118, 54, 34), 0., .50, .66), "cloth": ((40, 5, 8), (132, 20, 24), 0., .50, .78),
    "skin": ((96, 52, 36), (220, 166, 132), 0., .49, .60), "hair": ((24, 12, 8), (96, 56, 34), 0., .50, .70), "fur": ((52, 40, 30), (178, 152, 120), 0., .50, .85), "white": ((110, 100, 84), (232, 224, 206), 0., .50, .60), "glow": ((40, 120, 160), (170, 236, 255), 0., .48, .4)}
# share of the three army colours (primary gold, secondary crimson, trim) in a zone: what the Army Painter moves
SHARE = {"gold": (1, 0, 0), "gold2": (0, 0, 1), "red": (0, 1, 0), "plume": (0, 1, 0), "cloth": (0, 1, 0), "steel": (0, 0, 0), "black": (0, 0, 0), "leather": (0, 0, 0), "skin": (0, 0, 0), "hair": (0, 0, 0), "fur": (0, 0, 0), "white": (0, 0, 0), "glow": (0, 0, 0)}
def Zs(p, base): return [base], np.zeros(len(p), int)
class Zo:
    """Zones of a part: start with one, then set others where a test holds."""
    def __init__(s, p, base): s.n = [base]; s.z = np.zeros(len(p), int)
    def on(s, q, k):
        if k not in s.n: s.n.append(k)
        s.z[q] = s.n.index(k); return s
    def out(s): return s.n, s.z
unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
GK_PAD = {"L": "grey_knight_shoulder_pad_l", "R": "grey_knight_shoulder_pad_r1"}
HALBERD = dict(rtip=(.32, -1.99, 2.30), redge=(-.05, -.75, -.65), bone="grey_knight_hallebarde")
GK_CLIPS = ["idle_1", "idle_2", "idle_3", "run_stormbolter_1", "run_stormbolter_2", "melee_1_halberd", "melee_2_halberd", "melee_3_halberd", "die_1", "die_2", "die_3"]


def spear_guard(n, p, r, W, I):
    x, y, z = p.T
    if n == "head": return Zo(p, "gold").on((r > 0) & (r != 3), "plume").out()
    if n == "body":
        q = Zo(p, "gold"); q.on((np.abs(x - 1.2) < 3.4) & (z < 19.5) & (y < -5.2) & (W[:, I("thighL")] + W[:, I("thighR")] < .75) & (W[:, I("calfL")] + W[:, I("calfR")] < .3), "red"); q.on((np.abs(x - 1.9) < 1.7) & (z < 19.3) & (z > 9.3) & (y < -7.2), "gold2"); q.on((z < 1.2), "black"); return q.out()
    if n == "armR":
        a, b = np.array((-18, 23, 17.2)), np.array((-11.9, -30, 24.2)); t = (p - a) @ unit(b - a); d = np.linalg.norm(p - a - t[:, None] * unit(b - a), axis=1); h = W[:, I("handR")] > .5
        q = Zo(p, "gold"); q.on(h & (t < 25), "black"); q.on(h & (t > 43.5), "steel"); q.on(h & (t < 20) & (t > 3) & (d > 1.9), "gold"); q.on(h & (np.abs(t - 28.5) < 2.4), "gold"); return q.out()
    return Zo(p, "gold").out()


def sentinel(n, p, r, W, I):
    x, y, z = p.T
    if n == "head": return Zo(p, "gold").on((r != 0) & (r != 3), "plume").out()
    if n == "body":
        q = Zo(p, "gold"); lg = W[:, I("thighL")] + W[:, I("thighR")] + W[:, I("calfL")] + W[:, I("calfR")]
        q.on((np.abs(x - 3.9) < 4.2) & (z < 19) & (z > 5) & (y < -3.4) & (lg < .8), "red"); q.on((np.abs(x - 3.7) < 1.9) & (z < 18.4) & (z > 8.6) & (y < -5.4), "gold2"); q.on(z < 1.2, "black"); return q.out()
    if n == "armR":
        h = W[:, I("handR")] > .5; q = Zo(p, "gold"); q.on(h & (y > -4.4), "black"); q.on(h & (y > 1.6), "gold"); q.on(h & (y < -12.3), "steel"); return q.out()
    q = Zo(p, "gold"); h = W[:, I("handL")] > .5; d = p @ np.array((.55, -.83, 0)); q.on(h & (d < 15.4), "black"); u = p @ np.array((.83, .55, .13)); return q.out()


def warden(n, p, r, W, I):
    x, y, z = p.T
    if n == "head": return Zo(p, "gold").on((z > 43.8) | ((y > 2.2) & (z > 36)), "plume").out()
    if n == "body":
        q = Zo(p, "gold"); lg = W[:, I("thighL")] + W[:, I("thighR")] + W[:, I("calfL")] + W[:, I("calfR")] + W[:, I("footL")] + W[:, I("footR")]
        cl = (z < 25.5) & (z > 2.5) & ((x < -10.6) | ((y > 3.5) & (x < .6)) | ((y > 5.4) & (x < 2) & (z > 14)) | ((lg < .5) & (x < -5.2) & (z < 21))); q.on(cl, "red")
        q.on((np.abs(x - .8) < 3.6) & (z < 21) & (z > 7.6) & (y < -4.4) & (lg < .7), "red"); q.on((np.abs(x - .9) < 1.8) & (z < 21) & (z > 11) & (y < -6), "gold2"); q.on(z < 1.2, "black"); return q.out()
    if n == "armR":
        h = W[:, I("handR")] > .5; q = Zo(p, "gold"); q.on(h & (z < 31.5), "black"); q.on(h & (z > 43.6), "steel"); q.on(h & ((np.abs(z - 21.5) < 2.4) | (z < 3)), "gold"); return q.out()
    return Zo(p, "gold").out()



def sagit(n, p, r, W, I):
    x, y, z = p.T
    if n == "body":
        lg = W[:, I("thighL")] + W[:, I("thighR")] + W[:, I("calfL")] + W[:, I("calfR")]
        return Zo(p, "gold").on((np.abs(x) < 3.7) & (z < 19) & (z > 5.6) & (y < -2.8) & (lg < .8), "red").on((np.abs(x + .2) < 1.8) & (z < 18.8) & (z > 9.2) & (y < -4.4), "gold2").on(z < 1.2, "black").out()
    if n == "gun":
        g = p - np.array((-1.7, 18.2, -2.2)); u = g[:, 0] * .9 - (g[:, 1] + 30) * .43; zz = g[:, 2]
        return Zo(p, "black").on(zz > 27.4, "gold").on(u > 14.2, "steel").on((zz < 27.3) & (u < -2.2), "gold").on(zz < 20.6, "gold2").out()
    if n == "head": return Zo(p, "gold").on(z > 38.6, "gold2").out()
    return Zo(p, "gold").out()


def ven_lance(W, p, r, I, side, put):              # the left fist is modelled on the lance: its pieces go with the left hand
    q = np.linalg.norm(p - np.array((7, 11, 26.2)), axis=1); keep = np.zeros(len(p), bool)
    for k in range(min(int(r.max()) + 1, 60)):
        m = r == k
        if m.any() and np.linalg.norm(np.ptp(p[m], axis=0)) < 9 and q[m].mean() < 4.2: keep |= m
    put(keep, side("handL"))


def venat(n, p, r, W, I):
    x, y, z = p.T
    if n == "body":
        lg = W[:, I("thighL")] + W[:, I("thighR")] + W[:, I("calfL")] + W[:, I("calfR")] + W[:, I("footL")] + W[:, I("footR")]
        return Zo(p, "gold").on((z < 23) & (z > 6) & (y < 19.4) & (lg < .8) & (np.abs(x) < 8.4), "red").on(z < .8, "black").out()
    if n == "lance":
        t = (p - np.array((-8.8, 11, 38.5))) @ unit((-.71, .02, .7)); return Zo(p, "black").on(t > 21, "steel").on((t > 6.5) & (t <= 21), "gold").on((t < -14) & (t > -21), "gold").on(W[:, I("handL")] > .5, "gold").on(np.abs(t) < 2.6, "gold").out()
    if n[:4] == "wing": return Zo(p, "gold").on(z > 43.4, "gold2").out()
    return Zo(p, "gold").out()



def allarus(n, p, r, W, I):
    x, y, z = p.T
    if n == "body":
        lg = W[:, I("thighL")] + W[:, I("thighR")] + W[:, I("calfL")] + W[:, I("calfR")] + W[:, I("footL")] + W[:, I("footR")]
        q = Zo(p, "gold").on((y > -10.7) & (z > 10) & (z < 27), "red").on((lg < .72) & (z < 27) & (z > 5) & ((y > -10.8) | ((y > -12.6) & (z > 16)) | (x < 1.6) | (x > 23.6)), "red").on((y < -20.3) & (z < 24) & (z > 9) & (x > 8.4) & (x < 18.6) & (lg < .7), "red")
        return q.on((y < -20.8) & (z > 17.4) & (np.abs(x - 12.4) < 3.2), "gold2").on(z < 5.4, "black").out()
    if n == "torso": return Zo(p, "gold").on((z > 50.3) | ((y > -8.6) & (z > 43)), "plume").out()
    if n == "armR":
        h = W[:, I("handR")] > .5; u = (p - np.array((-3.4, -29.3, 47.5))) @ np.array((.24, .70, .67)); return Zo(p, "gold").on(h & (u < 5.5) & (np.abs(u) > 2.3), "black").on(h & (u > 17), "steel").on(h & (u < -26), "gold").out()
    return Zo(p, "gold").out()



def prosecutor(n, p, r, W, I):
    x, y, z = p.T; hd = W[:, I("head")]; q = Zo(p, "gold")
    if n == "leg": return q.on(z < 14.6, "gold").out()
    q.on((z < 28.4) & (z > 15) & (np.abs(x - .6) < 3.6) & (y < 22) & (W[:, I("thighL")] + W[:, I("thighR")] + W[:, I("calfR")] < .8), "red").on((y > 24.4) & (z < 36.6) & (z > 17) & (W[:, I("calfR")] + W[:, I("footR")] < .4), "red").on((z > 35) & (z < 39) & (y > 21) & (hd < .4) & (x < -1), "fur").on((z > 34.4) & (z < 38.6) & (x > 1.6) & (y < 26) & (W[:, I("uarmL")] < .5), "gold2")
    q.on((hd > .5) & (z > 40.4), "skin").on((hd > .5) & (z <= 40.4), "gold").on((hd > .5) & ((z > 42.6) | (y > 24.6)), "hair")
    return q.on((W[:, I("handR")] > .5) & (y < 14.6), "black").on((W[:, I("handL")] > .5) & (y < 18.6), "black").out()


def vigilator(n, p, r, W, I):
    x, y, z = p.T; hd = W[:, I("head")]; q = Zo(p, "gold"); lg = W[:, I("thighL")] + W[:, I("thighR")] + W[:, I("calfL")] + W[:, I("calfR")] + W[:, I("footL")] + W[:, I("footR")]
    q.on((y > -6.6) & (z < 38) & (hd < .4), "fur").on((y < -11.8) & (z < 25) & (lg < .8) & (np.abs(x + 1.4) < 6.4), "red").on((np.abs(x) > 6) & (z < 24) & (lg < .5) & (y < -5) & (y > -16), "red").on((z > 35) & (np.abs(x) > 2.4) & (hd < .4), "gold2")
    q.on((hd > .5), "skin").on((hd > .5) & (z < 41.6) & (y < -8.5), "gold").on((hd > .5) & ((z > 45.4) | (y > -7.2)), "hair")
    h = (W[:, I("handR")] > .5) & (y < -18.4); return q.on(h & (z < 31), "steel").on(h & (z > 33.4), "black").on(h & (z > 30.2) & (z < 32.6), "gold2").out()



ss = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))


def captain(n, p, r, W, I):
    x, y, z = p.T; hd = W[:, I("head")]; q = Zo(p, "gold"); lg = sum(W[:, I(k + s)] for k in ("thigh", "calf", "foot") for s in "LR"); h = W[:, I("handR")] > .5; l = W[:, I("handL")] > .5
    cl = (z < 26) & (z > 2.5) & ~h & ~l & ((x < -10.6) | ((y > 3.5) & (x < .6)) | ((y > 5.4) & (x < 2) & (z > 14)) | ((lg < .5) & (x < -5.2) & (z < 21))); q.on(cl, "red")
    q.on((np.abs(x - .8) < 3.6) & (z < 21) & (z > 7.6) & (y < -4.4) & (y > -9.5) & (lg < .7), "red").on((np.abs(x - .9) < 1.8) & (z < 21) & (z > 11) & (y < -6) & (y > -9.5), "gold2").on((hd > .5) & ((z > 47) | (y > 2.6)), "plume").on(z < 1.2, "black")
    q.on(h & (z < 36), "black").on(h & (np.abs(z - 32.6) < 2.6), "gold").on(h & (z > 36) & (y < -16.4), "steel").on(h & ((np.abs(z - 15.5) < 1) | (z < 7)), "gold"); return q.on(l & (y < -4.4), "steel").out()


def allarus_captain(n, p, r, W, I):
    x, y, z = p.T
    if n == "head": return Zo(p, "skin").on((z > 42.6) | (y > -17), "hair").on(z < 38, "gold").out()
    if n == "plume": return Zo(p, "plume").on((z < 50.4) & (y < -14), "gold2").out()
    if n == "armR":
        h = W[:, I("handR")] > .5; u = (p - np.array((-3.6, -30.8, 45.1))) @ AXT; return Zo(p, "gold").on(h & (u < 9) & (np.abs(u) > 2.3), "black").on(h & (u > 11) & (((p - np.array((-3.6, -30.8, 45.1))) @ AXE) > 4.4), "steel").out()
    if n == "body":
        q = allarus("body", p, r, W, I); k = q[0]; zz = q[1].copy()
        if "gold" in k: zz[z > 29] = k.index("gold")
        return k, zz
    return Zo(p, "gold").out()


def trajann(n, p, r, W, I):
    x, y, z = p.T
    if n == "head": return Zo(p, "skin").on((z > 41.2) | (y > 1.6), "hair").out()
    if n == "axe": return Zo(p, "black").on(np.abs(z - 38.7) < 2.4, "gold").on(z > 44, "gold").on((z > 45) & (x < -17.4), "steel").on(z < 8, "gold").out()
    lg = sum(W[:, I(k + s)] for k in ("thigh", "calf", "foot") for s in "LR"); ar = sum(W[:, I(k + s)] for k in ("uarm", "farm", "hand") for s in "LR"); q = Zo(p, "gold")
    q.on((ar < .5) & (z < 33) & ((y > 4.6) | (np.abs(x) > 13.4) | ((np.abs(x) > 10) & (z < 24) & (y > 0))), "red").on((z < 21) & (y < 4.6) & (np.abs(x) > 4.3) & (lg < .55), "red").on((z > 36) & (x < -6) & (y > 0) & (ar < .5), "fur").on((z > 36.5) & (x > -13) & (x < -3) & (y < 1.4) & (y > -5) & (z > 41), "plume")
    return q.on((np.abs(x) < 4.2) & (y < -3) & (z < 20) & (z > 5), "gold2").on((z > 42) & (np.abs(x) < 6), "gold2").on(z < 1, "black").out()


def centura(n, p, r, W, I):
    k, z = vigilator(n, p, r, W, I); return ["red" if a == "fur" else "steel" if a == "gold" else a for a in k], z



def axe_free(p):                                   # the axe's back spike leans on the plume, its gun on the shoulder: part them
    x, y, z = p.T; b = (x < -4.4) & (x > -13); return ~(b & (((z > 45) & (y > -9.6) & (y < -1)) | ((z > 34.4) & (z <= 45) & (y > -11.9) & (y < -8.6))))


AXT, AXE = np.array((.02, .46, .885)), np.array((0., -.885, .46))
KITS = {
    "custodian_guard": dict(
        size=1.369,
        rig="grey_knight", sc=.0545, budget=19000,
        parts={"body": dict(file="g2/cus2_body.STL", role="body"), "head": dict(file="g2/cus2_head.STL", role="head", tris=1.3), "armR": dict(file="g2/cus2_R_arm.STL", role="armR"), "armL": dict(file="g2/cus2_L_arm.STL", role="armL")},
        J=dict(pelvis=(1.4, -2.4, 20.5), spine=(1.4, -2.2, 22.5), spine1=(1.3, -2, 25), chest=(1.3, -1.8, 28), neck=(1.4, -2, 32.5), head=(1.8, -3, 34),
               thighL=(5, -2.4, 20.5), calfL=(8.3, -4.6, 13.8), footL=(9, -3.6, 4), heelL=(9.6, -.8, 0), toeL=(10.2, -10, 0), thighR=(-2.2, -2.4, 20.5), calfR=(-5.6, -3, 12.8), footR=(-8.2, 3.2, 5), heelR=(-8.4, 6.6, 3.6), toeR=(-8.6, -.8, 0),
               uarmL=(7.5, -1, 31.5), farmL=(11.5, -.4, 25.4), handL=(12, -7.2, 24.8), tipL=(12, -11, 24.6), uarmR=(-6.8, -1.4, 31.8), farmR=(-11.6, -2.4, 27.8), handR=(-15, -4.4, 23.6), tipR=(-15.4, -5, 20.6)),
        hold={"R": dict(HALBERD, tip=(6.1, -53, 7), edge=(-.55, 0, -.83), line=((-18, 23, 17.2), (-11.9, -30, 24.2)), grip=(-15.1, -5, 21), r=9, fist=2.3, core=1.5, keep=lambda p: (p[:, 2] < 23.4) | (p[:, 1] < -11))},
        padbone=GK_PAD, padr=3.2, legr=(4.6, 6.4, 6.0), footr=6, cloth=lambda q, s, J: (np.abs(q[:, 0] - 1.3) < 3.1) & (q[:, 2] > 6.4) & (q[:, 2] < 20) & (q[:, 1] < -3.6), zones=spear_guard, clips=GK_CLIPS + ["fire_spear"], aimclip=("fire_spear", "idle_1", 1.0, 8, True),
        butt={"R": ((-15.1, -5, 21), (-6.1, 53, -7), 6, .8)}, map={"fire": ["fire_spear"], "height": None}),
    "custodian_sentinel": dict(
        size=1.369,
        rig="purifier", mirror=True, sc=.0545, budget=20000,
        parts={"body": dict(file="g3/cus03_body.STL", role="body"), "head": dict(file="g3/cus03_head.STL", role="head", tris=1.3), "armR": dict(file="g3/cus03_sword.STL", role="armR", voxel=.006), "armL": dict(file="g3/cus03_shield.STL", role="armL", tris=1.2)},
        J=dict(pelvis=(3.7, -.8, 20.5), spine=(3.7, -.9, 22.5), spine1=(3.7, -1, 25), chest=(3.7, -1, 28), neck=(3.8, -1.6, 32.5), head=(3.8, -2.6, 34),
               thighL=(7.2, -.6, 20.5), calfL=(10.2, -.2, 13), footL=(11.5, 5.7, 4.2), heelL=(11.8, 8.6, 0), toeL=(12.8, .4, 0), thighR=(.2, -.8, 20.5), calfR=(-3.4, -3.6, 13.4), footR=(-4.1, -1.6, 4), heelR=(-4.6, .2, 0), toeR=(-5.5, -8.6, 0),
               uarmL=(9.8, -1, 29.8), farmL=(12.6, -3.4, 24.8), handL=(11.3, -9.3, 25.8), tipL=(10, -13, 26), uarmR=(-2.6, -.4, 29.4), farmR=(-7.4, 4.4, 23.4), handR=(-8.3, 1.4, 19.3), tipR=(-8.2, -2, 17.6)),
        hold={"R": dict(tip=(.14, -.92, .36), edge=(0, .36, .92), rtip=(-.24, -1.3, 1.8), redge=(0, .8, .58), line=((-9.5, 4, 16), (-4, -32, 28.6)), grip=(-8.3, -.5, 17.8), loose=1, r=7, fist=2.2, core=1.4, keep=lambda p: (p[:, 1] < -4) | (p[:, 2] < 20)),
              "L": dict(tip=(-.155, -.10, .98), edge=(.55, -.83, 0), rtip=(.38, .08, .95), redge=(-.92, 0, .37), line=((14.5, -12, 11), (11, -14.2, 33)), grip=(12.5, -13, 24), loose=1, r=40, fist=-1, core=2, keep=lambda p: p @ np.array((.55, -.83, 0)) > 13.4)},
        padbone={"L": "force_commander_shoulder_pad_l", "R": "force_commander_shoulder_pad_r"}, padr=3.2, legr=(4.6, 6.2, 5.8), footr=6, cloth=lambda q, s, J: (np.abs(q[:, 0] - 3.9) < 3.9) & (q[:, 2] > 5.4) & (q[:, 2] < 20) & (q[:, 1] < -3.4),
        zones=sentinel, clips=["idle_1", "idle_2", "idle_3", "move_run_1", "melee_attack_1", "melee_attack_2", "melee_attack_3", "idle_firing", "die_1", "die_2"], map={"height": None}),
    "custodian_warden": dict(
        size=1.369,
        rig="grey_knight", sc=.0515, budget=22000, swing=.3,
        parts={"body": dict(file="g1/cus_body.STL", role="body", tris=1.2, voxel=.006), "head": dict(file="g1/cus_head.STL", role="head", tris=1.2), "armR": dict(file="g1/cus_r_arm.STL", role="armR", voxel=.006, lowcut=lambda p: ~((p[:, 2] > 32.5) & (p[:, 2] < 43) & (p[:, 1] > -9.4) & (p[:, 1] < -6))), "armL": dict(file="g1/cus_left_arm.STL", role="armL", voxel=.006)},
        J=dict(pelvis=(.6, -.5, 23.6), spine=(.6, -.6, 25.5), spine1=(.6, -.6, 28.5), chest=(.6, -.6, 31), neck=(.6, -1.2, 35.6), head=(.6, -2, 37),
               thighL=(3.8, -.4, 23.6), calfL=(4.4, .8, 15), footL=(4.4, 4.4, 4.6), heelL=(4.4, 6.9, 0), toeL=(5.9, -1.4, 0), thighR=(-2.8, -.6, 23.6), calfR=(-5, -2.8, 15), footR=(-7, -.4, 4.6), heelR=(-6.9, 2.6, 0), toeR=(-8, -7.3, 0),
               uarmL=(7, -.8, 33.4), farmL=(10.2, .2, 28.6), handL=(11, 1, 22.6), tipL=(11.4, .4, 19), uarmR=(-5.6, -.6, 33.6), farmR=(-10.6, -3.6, 27.8), handR=(-10, -7.6, 27), tipR=(-9.4, -11, 27)),
        hold={"R": dict(HALBERD, tip=(3.5, -3, 44), edge=(0, -1, -.05), line=((-11.3, -8.2, 0), (-7, -11.9, 54)), grip=(-9.4, -10, 27), loose=1, r=8, fist=2.4, core=1.5, keep=lambda p: (p[:, 1] < -7.4) | (p[:, 2] < 24.6))},
        padbone=GK_PAD, padr=3.4, legr=(4.4, 6, 5.8), footr=6, cloth=lambda q, s, J: ((np.abs(q[:, 0] - .8) < 3.4) & (q[:, 2] > 7.6) & (q[:, 2] < 22) & (q[:, 1] < -4)) | (q[:, 0] < -11.5) | ((q[:, 1] > 5) & (q[:, 0] < 1.6) & (q[:, 2] > 5.5)) | ((q[:, 1] > 3.6) & (q[:, 0] < 0) & (q[:, 2] > 3)),
        zones=warden, clips=GK_CLIPS + ["fire_spear"], clipfrom=[("custodian_guard", "fire_spear")], butt={"R": ((-9.4, -10, 27), (-3.5, 3, -44), 6, .75)}, map={"fire": ["fire_spear"], "height": None}),
    # the kit figure stands at x 78.6, y -20; the helmet lies over the second body, 28.8 to the side; the gun with its fist lies apart
    "sagittarum": dict(
        size=1.369,
        rig="purgation", sc=.0545, budget=24000,
        parts={"body": dict(file="sag/Sagitarius_Body_fixed.stl", role="body", off=(-78.6, 20, 0), voxel=.006), "head": dict(file="sag/Sagittarum_Helm.stl", role="head", off=(-49.8, 20, 0), tris=1.8, voxel=.004), "armR": dict(file="sag/Sagitarius_R_Arm1_fixed.stl", role="armR", off=(-78.6, 20, 0), voxel=.005, tris=1.2),
               "armL": dict(file="sag/Sagitarius_L_Arm3_with_hand_fixed.stl", role="armL", off=(-78.6, 20, 0), voxel=.005, tris=1.2), "gun": dict(file="sag/Sagitarius_Bolter_1_fixed.stl", role="handR", off=(-1.7, 18.2, -2.2), tris=1.3, voxel=.004)},
        J=dict(pelvis=(0, .5, 20.5), spine=(0, .4, 22.5), spine1=(0, .3, 25), chest=(0, .3, 28), neck=(-.1, 0, 32.5), head=(-.1, -1, 34),
               thighL=(3.4, 0, 20.5), calfL=(5.8, .8, 13), footL=(6.9, 7.6, 5), heelL=(6.4, 12.4, 3.4), toeL=(7.6, 3.4, 0), thighR=(-3.4, 0, 20.5), calfR=(-5.9, -3.6, 13.8), footR=(-6.7, -3.2, 4), heelR=(-7.6, -.6, 0), toeR=(-8, -10, 0),
               uarmL=(5.6, 0, 29.3), farmL=(9.9, 4.4, 22), handL=(9.2, -2.8, 18.6), tipL=(9, -6.5, 17), uarmR=(-5, .1, 29), farmR=(-9.6, 1, 22), handR=(-9.6, -8, 22.8), tipR=(-9.6, -12, 23)),
        hold={"R": dict(tip=(.9, -.43, 0), edge=(0, 0, 1), rtip=(0, -.82, -.57), redge=(0, -.57, .82), line=((0, 0, 0), (0, 0, 1)), grip=(0, 0, 0), keep=lambda p: p[:, 0] > 999)},
        padbone={"L": "force_commander_shoulder_pad_l", "R": "force_commander_shoulder_pad_r"}, padr=99, legr=(4.6, 6.2, 5.8), footr=6, cloth=lambda q, s, J: (np.abs(q[:, 0]) < 3.6) & (q[:, 2] > 6) & (q[:, 2] < 20) & (q[:, 1] < -3),
        zones=sagit, clips=["idle_1_psycannon", "idle_2_psycannon", "run_1_psycannon", "melee_attack_2", "idle_firing_psycannon", "die_1", "die_2"], map={"height": None}),
    "venatari": dict(
        size=1.369,
        rig="grey_knight", sc=.0545, budget=24000, swing=.4,
        parts={"body": dict(file="ven/Venatari_Legs_1A.stl", role="body", tris=1.5, voxel=.006), "torso": dict(file="ven/Venatari_Torso.stl", role="chest"), "head": dict(file="ven/Venatari_Helmet.stl", role="head", voxel=.005), "wingL": dict(file="ven/Venatari_Wing_L.stl", role="chest"), "wingR": dict(file="ven/Venatari_Wing_R.stl", role="chest"),
               "padL": dict(file="ven/Venatari_Pauldron_L_V1.stl", role="padL"), "padR": dict(file="ven/Venatari_Pauldron_L_V1.stl", role="padR", mir=True, off=(.6, 0, 0)), "armL": dict(file="ven/Lance_Arm_V1_L.stl", role="armL"), "armR": dict(file="ven/Lance_Arm_V1_R.stl", role="armR"),
               "lance": dict(file="ven/Venatari_Lance_V1.stl", role="handR", tris=1.4, hard=True, weights=ven_lance, nocut=True)},
        J=dict(pelvis=(0, 21.5, 23.6), spine=(0, 21.5, 25.5), spine1=(.1, 21.5, 28), chest=(.2, 21.5, 31), neck=(.4, 21, 36), head=(.4, 20, 37.5),
               thighL=(3.4, 21.2, 23.4), calfL=(5.3, 20.6, 13.8), footL=(6.9, 24.6, 4.6), heelL=(6.9, 26, 0), toeL=(7.1, 19.8, 0), thighR=(-3.4, 21.2, 23.4), calfR=(-7, 21, 13.8), footR=(-5.4, 28, 8), heelR=(-5.6, 32, 8.5), toeR=(-6, 25.2, .3),
               uarmL=(7, 22, 34), farmL=(10.5, 21.6, 28), handL=(8.2, 13.4, 26.5), tipL=(7, 10.5, 26.2), uarmR=(-6.5, 22, 34.5), farmR=(-9.6, 19.5, 30), handR=(-9, 13.2, 36.8), tipR=(-8.8, 11, 39)),
        hold={"R": dict(HALBERD, tip=(-.71, .02, .7), edge=(0, -1, 0), line=((18.5, 9.5, 13), (-36, 11.5, 67)), grip=(-8.8, 11, 38.5), keep=lambda p: p[:, 0] > 999)},
        waist=(25.8, 27.5), padbone=GK_PAD, padr=9, legr=(4.6, 6, 6), footr=6, cloth=lambda q, s, J: (q[:, 1] < 19.2) & (q[:, 2] > 6) & (q[:, 2] < 22) & (np.abs(q[:, 0] + .4) < 4.6 + np.clip(17 - q[:, 2], 0, 4) * .7) & ~(np.abs(q[:, 0] - np.where(q[:, 0] > 0, 5, -7.3)) < 2.4),
        zones=venat, clips=GK_CLIPS + ["fire_spear"], clipfrom=[("custodian_guard", "fire_spear")], butt={"R": ((-8.8, 11, 38.5), (.71, -.02, -.70), 5, .5)}, map={"idle": ["idle_1", "idle_2", "idle_3"], "move": ["run_stormbolter_1", "run_stormbolter_2"], "melee": ["melee_1_halberd", "melee_2_halberd", "melee_3_halberd"], "fire": ["fire_spear"], "die": ["die_1", "die_2", "die_3"], "height": None}),
    # legs, torso and helmet stand in place (ground at z 4.6); arms and shoulder plates are moved onto the sockets
    "allarus": dict(
        size=1.54,
        rig="terminator", sc=.047, budget=25000, swing=.35, waist=(27.6, 29), bones={"chest": "bip01 spine1", "spine1": "-"},
        parts={"body": dict(file="al1/Legs1.stl", role="body", tris=1.2), "torso": dict(file="al1/AllarusTorso.stl", role="chest", tris=.8, voxel=.006), "head": dict(file="al1/AllarusHelmet.stl", role="head", off=(0, 2.4, 0)),
               "padR": dict(file="al1/RightShoulder.stl", role="padR", off=(0, 3.6, 0)), "padL": dict(file="al1/RightShoulder.stl", role="padL", mir=True, off=(24.6, 3.6, 0)),
               "armR": dict(file="al1/GuardianSpearArm.stl", role="armR", off=(6.5, -36.5, 20), tris=1.3), "armL": dict(file="al1/Ballistus.stl", role="armL", off=(-17, 3.5, -.5))},
        J=dict(pelvis=(12.3, -16.6, 25.5), spine=(12.3, -16.6, 28.5), chest=(12.3, -16.6, 33), neck=(12.3, -18, 41), head=(12.3, -19, 42),
               thighL=(15.8, -16.4, 25.5), calfL=(20.2, -16.2, 18.5), footL=(21.7, -11.8, 9), heelL=(21.6, -9.4, 4.6), toeL=(22.2, -20.6, 4.6), thighR=(8.8, -16.6, 25.5), calfR=(4.6, -20, 18.5), footR=(3.6, -17.4, 9), heelR=(4, -15.2, 4.6), toeR=(1.4, -26, 4.6),
               uarmR=(5.5, -16.5, 37.5), farmR=(-.5, -24, 36), handR=(-2.7, -27.7, 45.5), tipR=(-3.3, -29, 47.5), uarmL=(19, -16.5, 37.5), farmL=(24.5, -12, 33.5), handL=(30, -17.5, 29), tipL=(32.5, -20.5, 26.5)),
        hold={"R": dict(tip=(.24, .70, .67), edge=(0, -.69, .72), rtip=(0, -.97, -.25), redge=(0, .25, -.97), bone="gk_hallebarde", line=((-10, -51, 27.5), (4.5, -8.5, 68)), grip=(-3.4, -29.3, 47.5), loose=1, r=8, fist=2.4, core=1.4, keep=lambda p: (p @ np.array((.24, .70, .67)) > 14) | (p @ np.array((.24, .70, .67)) < 8.6))},
        padbone={"L": "bone_shoulderpad_l", "R": "bone_shoulderpad_r"}, padr=9, legr=(4.4, 5, 5), footr=5.6,
        cloth=lambda q, s, J: ((q[:, 1] > -10.4) & (q[:, 2] > 10)) | (q[:, 0] < -1.6) | (q[:, 0] > 26) | ((q[:, 1] < -20.4) & (q[:, 2] > 9) & (q[:, 0] > 8.4) & (q[:, 0] < 18.6)),
        zones=allarus, clips=["idle_01", "idle_02", "idle_04", "run_1", "run_2", "melee_006", "melee_007", "melee_008", "fire_stormbolter", "die_02", "die_1"], butt={"R": ((-3.4, -29.3, 47.5), (-.24, -.70, -.67), 6, .8)}, map={"height": None}),
    # one standing figure; the skull under her left foot goes, her right lower leg is mirrored into its place
    "prosecutor": dict(
        size=1.08,
        rig="prosecutor", sc=.0615, budget=17000, swing=.35,
        parts={"body": dict(file="sis/silent_sister_boltpistol.stl", role="fused", solid=.08, biggest=2, cut=lambda p, r: ~((p[:, 2] < 22.6) & (p[:, 0] > 3.2) & (p[:, 1] < 25.8))),
               "leg": dict(file="sis/silent_sister_boltpistol.stl", role="legL", mir=True, off=(2, -4.4, 1.2), solid=.08, biggest=1, cut=lambda p, r: (p[:, 2] < 24.2) & (p[:, 0] > 2.9) & (p[:, 1] < 21.4), tris=1.4)},
        J=dict(pelvis=(-.4, 22.8, 27.6), spine=(-.5, 22.8, 29.5), spine1=(-.7, 22.8, 31.5), chest=(-.9, 22.8, 34), neck=(-1.6, 22.6, 38), head=(-1.8, 22, 39.5),
               thighL=(1.6, 22.6, 27.2), calfL=(5.2, 18.6, 23.2), footL=(5.9, 19.6, 16.4), heelL=(5.6, 20.8, 13.8), toeL=(6.6, 16.8, 13.8), thighR=(-2.3, 22.8, 27.2), calfR=(-3.2, 23, 22), footR=(-3.9, 24, 15.2), heelR=(-3.6, 25.3, 12.6), toeR=(-4.6, 21.2, 12.6),
               uarmL=(4, 23.4, 35.4), farmL=(6.8, 24, 31.4), handL=(8, 19.6, 30.8), tipL=(8.6, 17, 30.6), uarmR=(-4.4, 23, 35.8), farmR=(-6.6, 20, 35.6), handR=(-8.4, 16.4, 35.8), tipR=(-9, 14, 36.2)),
        hold={"R": dict(tip=(-.54, -.84, 0), edge=(0, 0, 1), rtip=(0, -.93, -.37), redge=(0, -.37, .93), line=((-8, 16, 36.6), (-11.6, 10, 37.4)), grip=(-8.6, 15, 36), loose=1, r=6, fist=-1, core=1, keep=lambda p: p[:, 1] < 16.6),
              "L": dict(tip=(.4, -.9, 0), edge=(0, 0, 1), rtip=(0, -.95, -.3), redge=(0, -.3, .95), line=((8, 20, 30.8), (10.6, 13.6, 31.4)), grip=(8.4, 18.6, 30.6), loose=1, r=6, fist=-1, core=1, keep=lambda p: (p[:, 1] < 19.2) & (p[:, 0] > 5.6) & (p[:, 2] > 26))},
        waist=(28.6, 31.5), neckz=(37.6, 38.8), headzone=lambda p: (np.abs(p[:, 0] + 1.8) < 6) * 1., armr=(2.3, 1.9), padr=2.2, legr=(2.7, 2.5, 2.3), footr=2.4, hipb=2., cloth=lambda q, s, J: (q[:, 1] > 25.4),
        padbone={"L": "sb_pauldron_l", "R": "sb_pauldron_r"}, zones=prosecutor, clips=["idle_1", "idle_2", "idle_3", "move", "melee_1", "melee_2", "melee_3", "die_1", "die_2", "idle_aim_fire"], map={"height": None}),
    "vigilator": dict(
        size=1.0,
        rig="vigilator", mirror=True, sc=.0435, budget=18000, voxel=.005, swing=.4,
        parts={"body": dict(file="sos1/sister.stl", role="fused", cut=lambda p, r: r < 1)},
        J=dict(pelvis=(-1.5, -9, 24), spine=(-1.4, -9, 26.5), spine1=(-1.2, -9, 29.5), chest=(-1, -8.8, 33), neck=(-.6, -8.8, 38), head=(0, -10, 40.5),
               thighL=(1.6, -9, 23.4), calfL=(5.4, -10.4, 14.4), footL=(7.4, -9, 4.4), heelL=(8.1, -7.6, 0), toeL=(8.2, -14.6, 0), thighR=(-4.6, -9, 23.4), calfR=(-6, -8.8, 14.4), footR=(-7.2, -6.4, 5), heelR=(-7.4, -3.6, 2), toeR=(-7.5, -11.4, 0),
               uarmL=(4.2, -9, 35.6), farmL=(9.6, -12.6, 34), handL=(13.8, -18.4, 33.5), tipL=(15.6, -21, 33.6), uarmR=(-5.8, -9, 35.4), farmR=(-8.4, -12.6, 33), handR=(-11.4, -18, 32.4), tipR=(-13, -20.4, 32)),
        hold={"R": dict(tip=(.25, 0, -.97), edge=(.97, 0, .25), rtip=(-.05, -.61, .79), redge=(0, .79, .61), line=((-14.2, -20.4, 40), (-4.6, -20, 3.5)), grip=(-12, -20.4, 32), loose=1, r=5, fist=-1, core=1, keep=lambda p: (p[:, 1] < -18.7) | ((p[:, 1] < -18.2) & (np.abs(p[:, 2] - 32) > 3)))},
        waist=(25, 29), neckz=(38, 39.6), headzone=lambda p: ((np.abs(p[:, 0] + 1.6) < 5) & ((p[:, 2] > 40) | (np.abs(p[:, 0]) < 3.4))) * 1., armr=(2.6, 2.2), padr=2.3, legr=(3.2, 2.9, 2.6), footr=2.8, cloth=lambda q, s, J: (q[:, 1] > -6) & (q[:, 2] > 4) | (q[:, 1] < -12.2) & (np.abs(q[:, 0] + 1.4) < 5) & (q[:, 2] > 3),
        zones=vigilator, clips=["idle_1", "idle_2", "idle_3", "run", "melee_1", "melee_2", "melee_3", "idle_fire_boltpistol", "die_1", "die_2", "die_3"], map={"height": None}),
    "shield_captain": dict(
        size=1.463, rig="grey_knight", sc=.0515, budget=26000, swing=.3, voxel=.006,
        parts={"body": dict(file="cap2/Custodes_Captain_CastellanAxe_Misericordia.stl", role="fused", lowcut=axe_free)},
        J=dict(pelvis=(.6, -.5, 23.6), spine=(.6, -.6, 25.5), spine1=(.6, -.6, 28.5), chest=(.6, -.6, 31), neck=(.6, -1.2, 36.6), head=(.6, -2, 38.6),
               thighL=(3.8, -.4, 23.6), calfL=(4.4, .8, 15), footL=(4.4, 4.4, 4.6), heelL=(4.4, 6.9, 0), toeL=(5.9, -1.4, 0), thighR=(-2.8, -.6, 23.6), calfR=(-5, -2.8, 15), footR=(-7, -.4, 4.6), heelR=(-6.9, 2.6, 0), toeR=(-8, -7.3, 0),
               uarmL=(7, -.8, 33.4), farmL=(10.4, .6, 28.2), handL=(11.4, -.4, 22.8), tipL=(11.6, -2, 20), uarmR=(-5.8, -.6, 33.6), farmR=(-10.6, -4.2, 30), handR=(-8.4, -11, 32.4), tipR=(-7.7, -14.4, 32.8)),
        hold={"R": dict(HALBERD, tip=(0, .068, 1), edge=(0, -1, .068), line=((-7.6, -15.8, 0), (-7.6, -12.4, 50)), grip=(-7.6, -13.6, 32.6), loose=1, r=14, fist=2.6, core=1.6, keep=lambda p: (p[:, 0] > np.where(p[:, 2] > 34, -10.3, -11.6)) & (p[:, 0] < -4.6) & ((p[:, 1] < np.where(p[:, 2] > 33.6, -11.6, -9.8)) | ((p[:, 2] > 44) & (p[:, 1] < -3) & (p[:, 0] < -5)))),
              "L": dict(tip=(0, -1, .1), edge=(0, .1, 1), rtip=(0, -.8, -.6), redge=(0, -.6, .8), line=((11.4, -1, 21.4), (11, -16, 24)), grip=(11.4, -2, 21.5), loose=1, r=4, fist=1.4, core=.2, keep=lambda p: (p[:, 1] < -3.6) & (p[:, 0] > 8.4) & (p[:, 2] < 26) & (p[:, 2] > 18.5))},
        padbone=GK_PAD, padr=3.4, legr=(4.4, 6, 5.8), footr=6, armr=(6.8, 3.3), armin=-9., armzone=lambda p, s: ss(np.abs(p[:, 0] - .6), 5.4 - 2 * ss(p[:, 2], 34.5, 36), 6.4 - 2 * ss(p[:, 2], 34.5, 36)) * (np.abs(p[:, 1]) < 9 + 30 * (p[:, 2] < 35)),
        neckz=(31, 32), headzone=lambda p: (((p[:, 2] > 42.4) & (np.abs(p[:, 0] - .6) < 5.4)) | ((np.abs(p[:, 0] - .6) < 3.3) & (p[:, 1] < 2.6) & (p[:, 2] > 38)) | ((p[:, 1] > 6.8) & (np.abs(p[:, 0] - .8) < 4.6) & (p[:, 2] > 31.4))) * (p[:, 1] > -9.5) * 1.,
        cloth=lambda q, s, J: ((np.abs(q[:, 0] - .8) < 3.4) & (q[:, 2] > 7.6) & (q[:, 2] < 22) & (q[:, 1] < -4)) | (q[:, 0] < -11.5) | ((q[:, 1] > 5) & (q[:, 0] < 1.6) & (q[:, 2] > 5.5)) | ((q[:, 1] > 3.6) & (q[:, 0] < 0) & (q[:, 2] > 3)),
        zones=captain, clips=GK_CLIPS + ["fire_spear"], clipfrom=[("custodian_guard", "fire_spear")], butt={"R": ((-7.6, -13.6, 32.6), (0, -.068, -1), 6, .72)},
        map={"idle": ["idle_1", "idle_2", "idle_3"], "move": ["run_stormbolter_1", "run_stormbolter_2"], "melee": ["melee_1_halberd", "melee_2_halberd", "melee_3_halberd"], "fire": ["fire_spear"], "die": ["die_2", "die_3"], "height": None}),
    "trajann": dict(
        size=1.651, rig="grey_knight", sc=.047, budget=30000, swing=.2, voxel=.006, cap=700000,
        parts={"body": dict(file="traj/body_fix3.stl", role="fused"), "head": dict(file="traj/head_v3_fix.stl", role="head"), "axe": dict(file="traj/axe_fix.stl", role="handR")},
        J=dict(pelvis=(0, 1.4, 22), spine=(0, 1.2, 24.5), spine1=(0, 1, 27), chest=(0, 1, 30), neck=(.1, .6, 35), head=(.2, -.4, 38),
               thighL=(3.6, 1.2, 22), calfL=(8, -2.2, 13.4), footL=(8.8, -.4, 4.4), heelL=(8.8, 2.6, 0), toeL=(9.3, -6.2, 0), thighR=(-3.6, 1.6, 22), calfR=(-6, 1.4, 13.6), footR=(-7.2, 5, 4.4), heelR=(-7, 8, 0), toeR=(-8, -1, 0),
               uarmL=(7.4, .8, 34), farmL=(12.2, 1.4, 28), handL=(13, -2.4, 23.4), tipL=(13.8, -5.6, 16.6), uarmR=(-7.4, 1.4, 33.6), farmR=(-11.4, -.6, 32), handR=(-13, -5, 37), tipR=(-13.2, -7, 39)),
        hold={"R": dict(HALBERD, tip=(0, 0, 1), edge=(-1, 0, 0), line=((-13, -6.7, 0), (-13, -6.7, 60)), grip=(-13, -6.7, 38.7), keep=lambda p: p[:, 0] > 999)},
        padbone={}, padr=9, legr=(3.8, 4.4, 4.4), footr=5, armr=(3.4, 2.9), armin=-1., armzone=lambda p, s: ss(np.abs(p[:, 0]), 6.6, 7.8) * (p[:, 1] < 5) * ((p[:, 2] < 40.5) | (p[:, 1] < -2.5)),
        cloth=lambda q, s, J: (q[:, 1] > 6 + 3 * (q[:, 2] < 4)) | (np.abs(q[:, 0]) > 13) | ((np.abs(q[:, 0]) < 4) & (q[:, 1] < -2)),
        zones=trajann, clips=GK_CLIPS + ["fire_spear"], clipfrom=[("custodian_guard", "fire_spear")], butt={"R": ((-13, -6.7, 38.7), (0, 0, -1), 6, .66)},
        map={"idle": ["idle_1", "idle_2", "idle_3"], "move": ["run_stormbolter_1", "run_stormbolter_2"], "melee": ["melee_1_halberd", "melee_2_halberd", "melee_3_halberd"], "fire": ["fire_spear"], "die": ["die_2", "die_3"], "height": None}),
}
a = KITS["allarus"]
KITS["allarus_captain"] = dict(a, size=1.651, budget=27000, zones=allarus_captain, waist=(27.6, 29),
    parts={"body": dict(file="alcap/allarus_captain.stl", role="body", off=(12.4, -17.8, 4.6), tris=1.5, voxel=.007), "head": dict(file="al1/Head_NoHelmet.stl", role="head", off=(0, 1.4, 0), tris=1.5), "plume": dict(file="alcap/plume.stl", role="chest", rot=("Z", 90), about=(5.5, -4, 46), off=(6.7, -11.8, .8), voxel=.007),
           "padR": a["parts"]["padR"], "padL": a["parts"]["padL"], "armR": dict(file="al1/CastellanAxeArm.stl", role="armR", off=(14, -39, 20.3), tris=1.4), "armL": a["parts"]["armL"]})
KITS["allarus_captain"]["J"] = dict(a["J"], farmR=(1, -23, 36.3), handR=(-3, -30.5, 44.3), tipR=(-3.8, -32, 46))
KITS["allarus_captain"]["hold"] = {"R": dict(a["hold"]["R"], tip=tuple(AXT), edge=tuple(AXE), line=((-4.2, -47, 13.3), (-3, -23, 58.3)), grip=(-3.6, -30.8, 45.1), r=14, keep=lambda p: (((p - np.array((-3.6, -30.8, 45.1))) @ AXT) > 2) | (((p - np.array((-3.6, -30.8, 45.1))) @ AXT) < -2.8) & (p[:, 0] < .5))}
KITS["allarus_captain"]["butt"] = {"R": ((-3.6, -30.8, 45.1), tuple(-AXT), 6, .75)}
KITS["allarus_captain"]["map"] = {"idle": ["idle_01", "idle_02", "idle_04"], "move": ["run_1", "run_2"], "melee": ["melee_006", "melee_007", "melee_008"], "fire": ["fire_stormbolter"], "die": ["die_02", "die_1"], "height": None}
KITS["knight_centura"] = dict(KITS["vigilator"], size=1.12, zones=centura, map={"height": None, "die": ["die_1", "die_3"]})

# made by vehicles/ and dreads/ : what the pack's mapping says about them. "of": the model file of another entry
_t = lambda **a: dict({"idle": ["idle_1"], "move": ["move_1"], "fire": ["fire_1"], "die": ["die_1"], "melee": [], "aim": [{"yaw": "turret", "pitch": ["gun"]}], "lift": None, "_note": None}, **a)
_d = dict(idle=["idle_1", "idle_2", "idle_3"], move=["walk_1", "walk_2"], melee=["melee_1", "melee_2", "melee_3", "melee_4"], fire=["fire_1"], die=["die_1", "die_2"], aim=None)
OTHER = {
    "praetor": dict(size=1.287, map=_t(melee=["melee_1", "melee_2"], aim=None)), "dawneagle_captain": dict(of="praetor", size=1.521, map=_t(melee=["melee_1", "melee_2"], aim=None)),
    "caladius": dict(size=1.14, map=_t()), "pallas": dict(size=1.14, map=_t()), "coronus": dict(size=1.262, map=_t()), "achillus": dict(size=1.2, map=_d), "telemon": dict(size=1.3, map=_d)}

# "size": metres in the game = the kit's own rest height times it. Since 2026-12-31 1.17 times larger (Allarus and Trajann 1.1, Achillus 1.2, Telemon 1.3):
# they stood no taller than a Space Marine. After fit_human.py a figure with mirror=True goes through "figure.py mirror", and Sentinels, Vigilators and the
# Knight-Centura get the legs of a longer run ("figure.py legs"); README.md, step 3
# ground speed of the move clips, measured by footspeed.py (feet do not slide at it); goes over "map" in install.py
_g = lambda v: {"moveSpeed": v}
_w = lambda a, b: {"move": ["walk_1"], "moveSpeed": a, "run": ["walk_2"], "runSpeed": b}
MOVE = {"custodian_guard": _g(7.02), "custodian_warden": _g(7.02), "venatari": _g(7.02), "custodian_sentinel": _g(7.02), "sagittarum": _g(7.0), "prosecutor": _g(7.7), "vigilator": _g(7.2), "knight_centura": _g(8.1),
        "shield_captain": _g(7.61), "trajann": _g(8.58), "allarus": {"move": ["run_2"], "moveSpeed": 5.28}, "allarus_captain": {"move": ["run_2"], "moveSpeed": 5.61}, "achillus": _w(2.64, 5.04), "telemon": _w(3.08, 7.22),
        "pallas": {"aim": [{"yaw": "turret", "pitch": ["gun"], "arc": 8}]}}  # its cannons lie beside the keel

# squad leaders and the flame spear: the troopers' kits with other parts. Leaders wear white where the squad wears crimson
def pale(f, also=()):                               # the same zones, plume and cloth in white; "also": parts with a fixed zone
    def g(n, p, r, W, I):
        if n in dict(also): return dict(also)[n](n, p, r, W, I)
        k, z = f(n, p, r, W, I); return ["white" if a in ("plume",) else a for a in k], z
    return g
def bare(n, p, r, W, I): x, y, z = p.T; t = (z - z.min()) / np.ptp(z); b = (y - y.min()) / np.ptp(y); return Zo(p, "skin").on(t < .36, "gold").on((t > .86) | ((t > .62) & (b > .62)), "hair").out()
def vexilla(n, p, r, W, I):
    x, y, z = p.T
    if n != "armR": return warden(n, p, r, W, I)
    h = W[:, I("handR")] > .5; return Zo(p, "gold").on(h & (z < 50), "gold2").on(h & (np.abs(z - 21.5) < 4), "gold").on(h & (z > 32.4) & (z < 52.6) & (y < -14.1) & (np.abs(x + 8.6) < 4.2), "red").on(h & (z > 52.6), "gold").on(h & (np.abs(z - 28.6) < 2.6), "gold").out()
def pyrithite(n, p, r, W, I):
    if n != "armR": return spear_guard(n, p, r, W, I)
    x, y, z = p.T; h = W[:, I("handR")] > .5; return Zo(p, "gold").on(h & (y < -4), "black").on(h & (y > 2), "black").on(h & (y > 14), "gold").on(h & (y < -4) & (z < 18.6) & (y > -13), "gold2").on(h & (y < -12.6) & (z < 18.2), "steel").on(h & (y < -5) & (z < 13.8), "steel").out()
_v = lambda n, **k: dict(KITS[n], **k); _p = lambda n, **k: dict(KITS[n]["parts"], **k); _j = lambda n, **k: dict(KITS[n]["J"], **k)
KITS["guard_pyrithite"] = _v("custodian_guard", clips=GK_CLIPS + ["fire_spear"], zones=pyrithite, clipfrom=[("custodian_guard", "fire_spear")],
    parts=_p("custodian_guard", armR=dict(file="pyr/Pyrithite_Spear.stl", role="armR", off=(1.9, 1.3, -1.9), tris=1.3)), J=_j("custodian_guard", uarmR=(-6.7, -1.7, 32.1), farmR=(-9.4, -.4, 26.1), handR=(-10.1, -2.1, 21.4), tipR=(-10.1, -2.7, 18.8)),
    hold={"R": dict(HALBERD, tip=(0, -1, -.03), edge=(0, 0, -1), line=((-10.1, 27, 19.6), (-10.1, -30, 18.6)), grip=(-10.1, -2.6, 19.2), loose=1, r=12, fist=2.4, core=1.5, keep=lambda p: (p[:, 2] < 20.4) | (p[:, 1] < -7) & (p[:, 2] < 25) | (p[:, 1] > 6) & (p[:, 2] < 23))}, butt={"R": ((-10.1, -2.6, 19.2), (0, 1, .03), 6, .8)})
KITS["guard_pyrithite"].pop("aimclip")
KITS["guard_vexilla"] = _v("custodian_warden", zones=pale(vexilla), parts=_p("custodian_warden", armR=dict(file="vex/Banner_thingy_fixed.stl", role="armR", voxel=.006, tris=1.3)), J=_j("custodian_warden", farmR=(-10.6, -3.6, 28.4), handR=(-9.4, -9, 28.8), tipR=(-8.8, -12.6, 28.8)),
    hold={"R": dict(HALBERD, tip=(0, 0, 1), edge=(0, -1, 0), line=((-8.6, -12.9, 0), (-8.6, -12.9, 69)), grip=(-8.6, -12.9, 28.6), loose=1, r=20, fist=2.4, core=1.6, keep=lambda p: p[:, 1] < -10.4)}, butt={"R": ((-8.6, -12.9, 28.6), (0, 0, -1), 6, .72)})
KITS["warden_leader"] = _v("shield_captain", size=1.369, budget=22000, zones=pale(captain))
KITS["sentinel_leader"] = _v("custodian_sentinel", zones=pale(sentinel, dict(head=bare)), parts=_p("custodian_sentinel", head=dict(file="al1/Head_NoHelmet.stl", role="head", off=(-8.5, 16, -5.4), tris=1.5)))
KITS["sagittarum_leader"] = _v("sagittarum", zones=pale(sagit, dict(head=bare)), parts=_p("sagittarum", head=dict(file="ven/Venatari_Head_Hair.stl", role="head", off=(-.5, -21.3, -3.4), tris=1.8, voxel=.004)))
KITS["venatari_leader"] = _v("venatari", zones=pale(venat, dict(head=lambda n, p, r, W, I: Zo(p, "white").out())), parts=_p("venatari", head=dict(file="ven/Venatari_Helmet_Skull.stl", role="head", voxel=.005, tris=1.3), padL=dict(file="ven/Venatari_Pauldron_L_V3.stl", role="padL"), padR=dict(file="ven/Venatari_Pauldron_L_V3.stl", role="padR", mir=True, off=(.6, 0, 0))))
KITS["allarus_leader"] = _v("allarus", zones=pale(lambda n, p, r, W, I: allarus_captain(n, p, r, W, I) if n in ("armR",) else allarus(n, p, r, W, I), dict(head=bare)), J=KITS["allarus_captain"]["J"], hold=KITS["allarus_captain"]["hold"], butt=KITS["allarus_captain"]["butt"],
    parts=_p("allarus", head=dict(file="al1/Head_NoHelmet.stl", role="head", off=(0, 2.4, 0), tris=1.5), armR=KITS["allarus_captain"]["parts"]["armR"]))
KITS["venatari_leader"]["zones"] = pale(lambda n, p, r, W, I: (lambda k, z: (["white" if a == "gold2" and n[:4] == "wing" else a for a in k], z))(*venat(n, p, r, W, I)), dict(head=lambda n, p, r, W, I: Zo(p, "white").out()))
# Sisters: her own head goes, a plumed helmet of the other kit takes its place (helmc.stl, helma.stl: turn.py, see README)
HC, HA = np.array((-2.2, 47.4, 36.2)), np.array((2., -.8, 39.6))
def helm_c(n, p, r, W, I): x, y, z = (p - HC).T; return Zo(p, "skin").on((z < 4.9) & (y < -24.4), "steel").on((z > 7.3) | (y > -22.4), "white").out()
def helm_a(n, p, r, W, I): x, y, z = (p - HA).T; return Zo(p, "steel").on((z > 6.3) | (y > -5.6), "white").out()
_k = KITS["vigilator"]["parts"]["body"]["cut"]
KITS["prosecutor_leader"] = _v("prosecutor", zones=pale(prosecutor, dict(head=helm_c)), parts=_p("prosecutor", body=dict(KITS["prosecutor"]["parts"]["body"], cut=lambda p, r: ~(((p[:, 2] < 22.6) & (p[:, 0] > 3.2) & (p[:, 1] < 25.8)) | ((p[:, 2] > 39) & (np.abs(p[:, 0] + 1.9) < 4)))), head=dict(file="sis/helmc.stl", role="head", off=tuple(HC), tris=1.6)))
KITS["vigilator_leader"] = _v("vigilator", voxel=0, zones=pale(vigilator, dict(head=helm_a)), parts=_p("vigilator", body=dict(file="sos1/sister.stl", role="fused", solid=.07, biggest=1, cut=lambda p, r: _k(p, r) & ~(((p[:, 2] > 40.3) & (np.abs(p[:, 0] - .3) < 6)) | ((p[:, 1] > -3.2) & (p[:, 2] > 33.6)))), head=dict(file="sis/helma.stl", role="head", off=tuple(HA), tris=1.6)))
MOVE.update({k: MOVE[b] for k, b in (("guard_pyrithite", "custodian_guard"), ("guard_vexilla", "custodian_warden"), ("warden_leader", "custodian_warden"), ("sentinel_leader", "custodian_sentinel"), ("sagittarum_leader", "sagittarum"), ("venatari_leader", "venatari"), ("allarus_leader", "allarus"),
             ("prosecutor_leader", "prosecutor"), ("vigilator_leader", "vigilator"))})
