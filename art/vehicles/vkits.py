"""Print kits -> hovering vehicles: which files, how they go together, what moves, what is painted how. Used by vehicle.py.

Coordinates are the kit's own (mm) after `ops`; the vehicle faces -Y, its left is +X.
"""
import math
import numpy as np
from paint import PALETTE, SHARE  # noqa: F401  the infantry's paints
class Zo:
    """Zones of a part: start with one, then set others where a test holds."""
    def __init__(s, p, base): s.n = [base]; s.z = np.zeros(len(p), int)
    def on(s, q, k):
        if k not in s.n: s.n.append(k)
        s.z[q] = s.n.index(k); return s
    def out(s): return s.n, s.z
def one(k): return lambda p, n, s: Zo(p, k).out()
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def rotm(ax, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return np.array({"X": ((1, 0, 0), (0, c, -s), (0, s, c)), "Y": ((c, 0, s), (0, 1, 0), (-s, 0, c)), "Z": ((c, -s, 0), (s, c, 0), (0, 0, 1))}[ax])
def back(p, ops):
    """placed points in the coordinates of the part's own file"""
    for o in reversed(ops):
        if o[0] == "t": p = p - np.array(o[1], float)
        elif o[0] == "s": p = p / o[1]
        elif o[0] == "m": k = np.ones(3); k["XYZ".index(o[1])] = -1; p = p * k
        elif o[0] == "r": c = np.array(o[3] if len(o) > 3 else (0, 0, 0), float); p = (p - c) @ rotm(o[1], o[2]) + c
    return p
S = lambda t, n=1, ph=0.: math.sin(2 * math.pi * (n * t + ph))
def key(t, *ks):
    """smooth curve through (moment, value) pairs"""
    if t <= ks[0][0]: return ks[0][1]
    for (a, x), (b, y) in zip(ks, ks[1:]):
        if t <= b: return x + (y - x) * float(ss(t, a, b))
    return ks[-1][1]


# ---------- Dawneagle jetbike: loose bike + loose rider (both of the jetbike kit, which has no head and no right arm), helmet of a
# Custodian Guard kit, right arm with the interceptor lance of the lion rider kit (same maker, its shoulder disc fits)
def along(peg, length, at):
    """turn a winglet about its peg until its length runs with the hull"""
    r = np.array(peg, float) / np.linalg.norm(peg); u = np.array(length, float); u -= (u @ r) * r; u /= np.linalg.norm(u); w = np.array((0, 1., 0)); w -= (w @ r) * r; w /= np.linalg.norm(w); u = u if u @ w > 0 else -u
    return ("ra", tuple(r), math.degrees(math.atan2(np.cross(u, w) @ r, u @ w)), at)
X0 = -.8
RI = ("t", (0, 0, -34.192))                            # the loose rider onto the bike (seat.py: median distance .03)
ARM = [("t", (31.3, -6.6, -41.5)), ("r", "Z", 16, (-6.6, -7.6, 1)), RI]
HED = [("t", (-2.6, -4, -27.5)), RI, ("r", "Z", -34, (-.7, -8.6, 0))]
def z_bike(p, n, s):
    x, y, z = p.T; a = np.abs(x - X0); nx, ny, nz = n.T; q = Zo(p, "gold")
    q.on((a > 6.6) & (z > -52.5) & (z < -35.6) & (y < -24) & (y > -57), "gold2"); q.on((a < 2.7) & (y < -52) & (z > -58.5), "gold2")
    q.on((a < 5.4) & (z > -45.5) & (z < -38.3) & (y > -55.5) & (y < -22) & (ny < -.3), "black")
    q.on((a > 2.4) & (a < 8.4) & (y < -50.5) & (z < -50.2) & (z > -58.8) & (ny < .3), "black")
    q.on((z < -57.3) & (a < 11) & (y > -33), "black"); q.on((nz < -.5) & (z < -49) & (a < 9), "black")
    q.on((a > 5.4) & (z > -42.5) & (y > -28) & (y < -17.5), "black"); q.on((a < 4.7) & (y > -14.5) & (y < 3) & (z > -47) & (nz > -.2), "leather"); q.on((a < 6) & (y > -15) & (y < -2) & (z < -46.2) & (z > -50.6), "black")
    q.on((a > 5.4) & (y > -9.6) & (y < 14) & (z > -50.6), "black"); q.on((a < 1.8) & (y > 2.4) & (z > -33.4), "red"); q.on((ny > .6) & (y > 9) & (a < 7.5) & (z > -52), "black"); q.on((y > 14.6) & (z < -35.6) & (z > -51), "black")
    r1, r2 = np.hypot(x - X0, z + 39.8), np.hypot(x - X0, z + 47); q.on((y > 9) & (ny > .4) & ((r1 < 2.6) | (r2 < 2.1)), "glow"); return q.out()
def z_rider(p, n, s):
    x, y, z = p.T; z = z + 34.192; a = np.abs(x + .8); q = Zo(p, "gold"); c = np.stack([x + 1.3, y + 7.4], 1); r = np.linalg.norm(c, axis=1); q.on((z > 2.6) & (r < 5.4) & ((c * n[:, :2]).sum(1) < 0), "black")
    q.on((z < -4.4) & (z > -13.5) & (y > -16.5) & (y < -3) & (a < 10) & (n[:, 0] * np.sign(x + .8) < .55), "black"); q.on((z < -3.9) & (z > -6.4) & (a < 2.2) & (y < -9), "gold2"); q.on((y < -20.3) & (z > -7), "black"); q.on((y > -4.2) & (z < -3.2), "cloth")
    q.on((x > 5) & (z > -1.5) & (y > -13.5) & (y < 0) & (n[:, 0] > .8) & (z < 6), "gold2"); return q.out()
def z_head(p, n, s):
    q = Zo(p, "gold"); q.on((s > 0) & (s != 3), "plume"); x, y, z = p.T; q.on((s == 3), "black"); q.on((s == 0) & (np.abs(x + .55) > .6) & (np.abs(x + .55) < 2.1) & (y < -10.8) & (z < -27) & (z > -27.75), "glow"); q.on((s == 0) & (z < -29.9), "black"); return q.out()
def z_lance(p, n, s):
    x, y, z = back(p, ARM).T; q = Zo(p, "gold"); q.on((y < -7.5) & (z < 37), "black"); q.on(y < -45.2, "steel")
    for k in (-14, -24.6, -35.2): q.on(np.abs(y - k) < .8, "gold2")
    q.on((z < 37.6) & (z > 32) & (y > -3.5) & (y < 4.5) & (x > -47), "black"); q.on((y > 7) & (z < 37), "gold2"); return q.out()
def w_rider(p):
    x, y, z = p.T; z = z + 34.192; r = ss(z, -7.5, -2.5) * ss(y, -21, -11); c = ss(y, -3.6, 4) * ss(z, -2.8, -4); r = r * (1 - c); return {"rider": r, "cape": c, "hull": 1 - r - c}
def w_bike(p):
    x, y, z = p.T; a = np.abs(x - X0); u = (a - 8.8) * .786 - (z + 56.3) * .62; v = (a - 8.8) * .62 + (z + 56.3) * .786; k = ss(u, 0, 1.4) * (np.abs(v) < 4) * (y > -50) * (y < -31.5); return {"finL": k * (x > X0), "finR": k * (x < X0), "hull": 1 - k}
def bike_idle(t, C): return {"hull": ((.02 * S(t, 1, .2), 0, .055 * S(t)), (1. * S(t, 1, .1), 1.8 * S(t, 1, .3), .8 * S(t, 1, .55))), "rider": ((0, 0, 0), (1.5 * S(t, 1, .45), -1.2 * S(t, 1, .3), 0)), "head": ((0, 0, 0), (1.5 * S(t, 1, .6), 0, 9 * S(t, 1, .8) - 2 * S(t, 2))), "lance": ((0, 0, 0), (2 * S(t, 1, .35), 0, 1.5 * S(t, 1, .1))), "cape": ((0, 0, 0), (-3 * S(t, 2, .1), 0, 2 * S(t, 1, .4)))}
def bike_move(t, C): return {"hull": ((.015 * S(t), 0, .03 * S(t, 2)), (6 + .8 * S(t, 2, .2), 2 * S(t), .6 * S(t, 1, .25))), "rider": ((0, 0, 0), (5 + 1.2 * S(t, 2, .4), -1.5 * S(t), 0)), "head": ((0, 0, 0), (-8 + 1.2 * S(t, 2, .6), 0, 0)), "lance": ((0, 0, 0), (-5 + 1.5 * S(t, 2, .45), 0, 1 * S(t))), "cape": ((0, 0, 0), (-16 - 5 * S(t, 3), 0, 4 * S(t, 2, .3)))}
def bike_sweep(t, C):
    y = key(t, (0, 0), (.3, -9), (.6, 16), (1, 0)); r = key(t, (0, 0), (.28, 9), (.58, -15), (1, 0)); l = key(t, (0, 0), (.32, -68), (.6, -9), (.72, -9), (1, 0)); p = key(t, (0, 0), (.3, -14), (.55, -4), (1, 0))
    return {"hull": ((key(t, (0, 0), (.3, -.12), (.6, .15), (1, 0)), key(t, (0, 0), (.25, .12), (.55, -.3), (1, 0)), key(t, (0, 0), (.3, .06), (.6, -.03), (1, 0))), (key(t, (0, 0), (.3, -3), (.6, 4), (1, 0)), r, y)), "rider": ((0, 0, 0), (key(t, (0, 0), (.3, -3), (.58, 9), (1, 0)), -r * .3, key(t, (0, 0), (.3, -14), (.58, 8), (1, 0)))), "head": ((0, 0, 0), (0, 0, key(t, (0, 0), (.3, -10), (.6, -4), (1, 0)))), "lance": ((0, 0, 0), (p, 0, l)), "cape": ((0, 0, 0), (key(t, (0, 0), (.5, -14), (1, 0)), 0, -y))}
def bike_thrust(t, C):
    f = key(t, (0, 0), (.3, .22), (.5, -.55), (.66, -.5), (1, 0)); return {"hull": ((0, f, key(t, (0, 0), (.3, .12), (.5, -.04), (1, 0))), (key(t, (0, 0), (.3, -7), (.5, 6), (1, 0)), key(t, (0, 0), (.3, -8), (.5, 8), (1, 0)), key(t, (0, 0), (.3, 6), (.5, -5), (1, 0)))), "rider": ((0, 0, 0), (key(t, (0, 0), (.3, -8), (.5, 13), (1, 0)), 0, key(t, (0, 0), (.3, -10), (.5, 7), (1, 0)))), "head": ((0, 0, 0), (key(t, (0, 0), (.3, 5), (.5, -9), (1, 0)), 0, 0)),
        "lance": ((0, key(t, (0, 0), (.3, .1), (.48, -.1), (.66, -.1), (1, 0)), 0), (key(t, (0, 0), (.3, -9), (.5, -6), (1, 0)), 0, key(t, (0, 0), (.3, -5), (.5, 1), (1, 0)))), "cape": ((0, 0, 0), (key(t, (0, 0), (.5, -20), (1, 0)), 0, 0))}
def bike_fire(t, C):
    k = max(0., 1 - ((t * 4) % 1) * 1.9) if t < .999 else 0; e = float(ss(t, 0, .06) * ss(t, 1, .85)); return {"hull": ((0, .035 * k * e, .008 * k * e), (-1.1 * k * e, 0, .5 * S(t, 2) * e)), "rider": ((0, 0, 0), (2 * e + 1.5 * k * e, 0, 0)), "lance": ((0, 0, 0), (1.5 * k * e, 0, 0))}
def bike_die(t, C):
    """drops on its belly, the front winglets fold up under it, the rider falls over the bars, the lance sinks to the ground"""
    f = float(ss(t, 0, .5)); g = float(ss(t, .42, .8)); w = float(ss(t, .36, .56)); b = max(0., math.sin(math.pi * min(1, max(0, (t - .56) / .16)))); return {"hull": ((.15 * f, -.45 * float(ss(t, 0, .75)), -3 * t * t if t < .56 else -3 + 2.05 * 1 + .05 * b), (15 * math.sin(math.pi * min(1, t / .56)) + 3 * g, 24 * math.sin(math.pi * .5 * f) - 11 * g, 9 * f)), "rider": ((0, 0, 0), (30 * g - 7 * f, -6 * f + 11 * g, 9 * g)), "head": ((0, 0, 0), (24 * g, 6 * g, 10 * g)),
        "lance": ((0, 0, 0), (key(t, (0, 0), (.35, -26), (.8, -18)), key(t, (.4, 0), (.8, 6)), key(t, (0, 0), (.4, -32), (.8, -26)))), "cape": ((0, 0, 0), (key(t, (0, 0), (.35, 18), (.8, 4)), 0, 0)), "finL": ((0, 0, 0), (0, -50 * w, 0)), "finR": ((0, 0, 0), (0, 44 * w, 0))}


# ---------- Caladius: printed standing on the joints. Front halves: nose up, roof +y -> turned +90 about x; rear halves: tail up, roof -y -> -90.
# Seats: rail and groove of the side pods (58.3 long on both), turret spigot 25.5 in ring 26.6, gun tongues in the turret's side slots.
UF, UR = ("r", "X", 90), ("r", "X", -90)
TT = ("t", (1.15, 173.7, -276.7)); CA = "cal/TankBuild-"
def cal(name, ops, bone="hull", **k): return dict(file=CA + name + ".stl", ops=ops, bone=bone, zones=k.pop("zones", one("gold")), **k)
FIN = lambda k: [("t", (-31.37, -23.35, -25.96)), ("r", "Y", 135 * k), ("t", (1.9 + 24.05 * k, 28.6, -86.2))]
CX, PX = 1.95, 34.65                                   # middle of the hull; the pods' middles lie this far out
def z_cfuse(p, n, s):
    x, y, z = p.T; a = np.abs(x - CX); nx, ny, nz = n.T; q = Zo(p, "gold"); r = np.hypot(x - CX, y - 29.5)
    q.on((nz < -.55) & (z < -78), "black"); q.on((z < -82.6) & (y > 20) & (a < 15), "black"); q.on((r < 21.4) & (r > 13) & (z > -60.5) & (y > 5), "gold2"); q.on((r < 13.3) & (z > -64), "black"); q.on((r > 18.4) & (r < 20.8) & (z > -62.5) & (y > 5), "black")
    q.on((a > 15.2) & (y < -38) & (z < -74.2) & (ny < -.1) & (z > -82.5), "black"); q.on((a < 8.8) & (y < -46) & (z < -74.3) & (z > -83) & (ny < -.2), "black"); q.on((a < 8.4) & (y < -29.5) & (y > -53.8) & (z > -73) & (nz > .1) & (a < 8), "red")
    q.on((np.hypot(a - 17.05, z + 76.25) < 1.6) & (y < -40), "glow"); q.on((np.hypot(a - 22.7, z + 75.8) < .75) & (y < -40), "glow"); q.on((np.hypot(a - 24.8, z + 75.8) < .75) & (y < -40), "glow"); q.on((a < 3.7) & (np.abs(z + 65) < .75) & (y < -30) & (y > -50), "glow")
    q.on((y > 60.5) & (z > -84) & (ny > .4) & (a > 9), "black"); q.on((y > 60) & (a < 1.8 + 2) & (z > -62), "black"); q.on((y > 55) & (y < 64) & (a < 3) & (z > -59.4), "steel"); return q.out()
def z_cpod(p, n, s):
    x, y, z = p.T; b = np.abs(np.abs(x - CX) - PX); nx, ny, nz = n.T; q = Zo(p, "gold")
    q.on((nz < -.45) & (z < -86), "black"); q.on((ny < -.35) & (nz < -.3) & (y < -84), "black"); q.on((nz < -.8) & (z < -102) & (b < 3.3), "glow"); q.on((y > 1) & (y < 44) & (z > -70.3) & (b < 6.4), "black"); q.on((y > 14) & (z < -76.8) & (b < 5.6), "black"); q.on((y > 43.4), "black")
    q.on((y > 45) & (ny > .5) & ((np.hypot(b, z + 69.4) < 3.7) | (np.hypot(b, z + 81.9) < 3.7)), "glow"); q.on((b < 1.1) & (nz > .3) & (y < -8), "gold2"); return q.out()
def z_cturret(p, n, s):
    x, y, z = p.T; a = np.abs(x - CX); nx, ny, nz = n.T; q = Zo(p, "gold"); q.on((z < -56.8), "black"); q.on((ny < -.6) & (x > -6.5) & (x < 10.4) & (z < -47.2) & (y < 14), "black"); q.on((np.hypot(x + 1.1, z + 51.6) < 1.9) & (y < 14), "glow")
    for k in (3.35, 4.8, 6.35): q.on((np.hypot(x - k, z + 49.7) < .72) & (y < 14), "glow")
    q.on((a < 4.6) & (nz > .5) & (y > 29) & (y < 52), "red"); q.on((ny > .6) & (y > 40) & (z < -45), "black"); return q.out()
def z_cgun(p, n, s):
    x, y, z = p.T; a = np.abs(x - CX); q = Zo(p, "gold"); q.on((a > 27) & (z < -53) | (a > 25) & (z < -53.6) & (n[:, 2] < .5), "black"); q.on((n[:, 1] > .8) & (y > 46), "black"); return q.out()
def z_cbar(p, n, s):
    y = p[:, 1]; q = Zo(p, "black"); q.on(y > 14, "gold")
    for k in (6.4, -5.2, -16.3): q.on(np.abs(y - k) < 1., "gold2")
    q.on(y < -33, "steel"); q.on(y < -43.5, "gold"); return q.out()
def z_ctank(p, n, s): q = Zo(p, "black"); q.on((p[:, 1] > 55.5) & (p[:, 2] < -51), "steel"); q.on((p[:, 1] < 56.5) & (p[:, 2] > -47), "gold2"); return q.out()
def z_cmuz(p, n, s): return Zo(p, "black").on((s < 9) & (np.hypot(np.abs(p[:, 0] - CX) - 21.55, p[:, 2] + 48.3) < 1.1), "glow").out()
Z_ = dict(fuse=z_cfuse, pod=z_cpod, turr=z_cturret, gun=z_cgun, bar=z_cbar, tank=z_ctank, muz=z_cmuz, fin=one("red"), arm=one("red"), nose=lambda p, n, s: Zo(p, "black").on(p[:, 1] < -62.7, "steel").out())
CAL = {
    "fuseF": cal("FuselageF", [UF, ("t", (0, 0, -40.68))]), "fuseR": cal("FuselageR", [UR]),
    "podLF": cal("SponsonLeftF", [UF, ("t", (-24.4, -1.68, -25.0))]), "podLR": cal("SponsonLeftR", [UR, ("t", (-24.4, -35.82, 1.6))], tris=1.6),
    "podRF": cal("SponsonRightF", [UF, ("t", (24.4, -1.68, -25.0))]), "podRR": cal("SponsonRightR", [UR, ("t", (24.4, -35.82, 1.6))], tris=1.6),
    "finL": cal("WingLeft", FIN(1)), "finR": cal("WingLeft", FIN(-1)),
    "nose": cal("NoseGun", [UF, ("t", (1.95, -29.5, -99.8))]),
    "turret": cal("TurretMainArmor", [UF, TT], "turret"),
    "gunL": cal("TurretGunBaseLeft", [UR, ("t", (-11.5, -279.73, 466.2)), TT], "gun"), "gunR": cal("TurretGunBaseRight", [UR, ("t", (10.15, -279.73, 466.2)), TT], "gun"),
    "barL": cal("TurretBarrelLeft", [UF, ("t", (-11.5, -10.93, 35.3)), TT], "gun"), "barR": cal("TurretBarrelRight", [UF, ("t", (10.15, -10.93, 35.3)), TT], "gun"),
    "muzL": cal("FlowerPower", [("t", (64.73, 0, -2.1)), UF, ("t", (-11.5, -10.93, 35.3)), TT], "gun"), "muzR": cal("FlowerPower", [("t", (0, 0, -2.1)), UF, ("t", (10.15, -10.93, 35.3)), TT], "gun"),
    "tankL": cal("TurretGunTanksLeft", [UR, ("t", (0, -264.22, 508.6)), TT], "gun"), "tankR": cal("TurretGunTanksRight", [UR, ("t", (0, -264.22, 508.6)), TT], "gun"),
    "armL": cal("TurretArmorLeft", [UR, ("t", (-32.45, -280.9, 465.7)), TT], "gun"), "armR": cal("TurretArmorRight", [UR, ("t", (25.45, -280.9, 465.7)), TT], "gun"),
}
for k_, v_ in CAL.items(): v_["zones"] = next(f for n_, f in Z_.items() if k_.startswith(n_))


def tank_idle(t, C): return {"hull": ((.03 * S(t, 1, .2), 0, .07 * S(t)), (.5 * S(t, 1, .1), .7 * S(t, 1, .3), .3 * S(t, 1, .55))), "turret": ((0, 0, 0), (0, 0, 2.5 * S(t, 1, .4))), "gun": ((0, 0, 0), (.7 * S(t, 1, .7), 0, 0))}
def tank_move(t, C): return {"hull": ((.02 * S(t), 0, .04 * S(t, 2)), (2.6 + .35 * S(t, 2, .2), .8 * S(t), .3 * S(t, 1, .25))), "gun": ((0, 0, 0), (-2.2 + .4 * S(t, 2, .5), 0, 0))}
def tank_fire(t, C):
    k = key(t, (0, 0), (.07, 1), (.16, .85), (.8, 0)); h = key(t, (0, 0), (.14, 1), (.42, -.3), (.8, 0)); q = C.get("kick", .35); return {"hull": ((0, .07 * h, .02 * h), (-1.3 * h, 0, 0)), "gun": ((0, q * k, 0), (-1.2 * k, 0, 0))}
def tank_die(t, C):
    f = float(ss(t, 0, .5)); g = float(ss(t, .45, .85)); b = max(0., math.sin(math.pi * min(1, max(0, (t - .52) / .2)))); return {"hull": ((.12 * f, -.35 * float(ss(t, 0, .7)), (-4 * t * t if t < .52 else -9) if b == 0 else -9), (7 * math.sin(math.pi * min(1, t / .56)) + C.get("lie", (2.5, 7, 5))[0] * g + .8 * b, C.get("lie", (2.5, 7, 5))[1] * (.35 * f + .65 * g) - 1.5 * b, 5 * f)), "turret": ((0, 0, 0), (3 * g, 4 * g, -16 * g)), "gun": ((0, 0, 0), (C.get("droop", 5) * g, 0, 0))}
TANK = {"idle_1": (4, tank_idle, ""), "move_1": (1.5, tank_move, ""), "fire_1": (1., tank_fire, ""), "die_1": (1.6, tank_die, "fall")}


# ---------- Pallas: the kit's second set (whole body, whole pods). Rails of the pods in the grooves of the body (both 35 long, both leaning),
# the two blaze cannons in the channels beside the keel (bevel on slope, slanted back on the channel's end wall), winglet pegs in the belly's sockets
PO = 31.25                                             # pod middle from the body's middle (x 150)
def z_pbody(p, n, s):
    x, y, z = p.T; a = np.abs(x - 150); nx, ny, nz = n.T; q = Zo(p, "gold")
    q.on((nz < -.6) & (z < 13), "black"); q.on((ny < -.7) & (z < 18) & (y > 126) & (y < 134), "black"); q.on((nz < -.6) & (y < 132) & (z < 19), "black"); q.on((a < 9.8) & (y < 140) & (z > 20.6) & (y > 111) & (nz > .05), "red")
    q.on((y < 118) & (ny < -.4) & (z < 17.4) & (z > 8.6) & (a < 9.3), "black")
    for cx, cz, r in ((146.4, 14.2, 1.45), (151.5, 10.9, 1.15), (143.6, 13.2, .7), (143.6, 14.9, .7), (147.9, 11.2, .65), (149.2, 11.2, .65)): q.on((np.hypot(x - cx, z - cz) < r) & (y < 121) & (ny < 0), "glow")
    q.on((np.abs(x - 155) < 2.6) & (np.abs(z - 14.1) < .8) & (y < 118) & (ny < -.3), "glow"); q.on((a < 2.8) & (np.abs(z - 6.8) < .8) & (y < 121) & (ny < -.3), "glow")
    q.on((a < 4.6) & (y > 171) & (z > 34.5), "gold2"); q.on((a < 1.6) & (z > 37.6) & (y > 170), "steel"); q.on((y > 169) & (y < 176) & (a > 11.5) & (a < 16.2) & (z > 30), "black"); q.on((ny > .5) & (y > 180) & (a > 6.8) & (z > 17), "black"); q.on((ny > .5) & (y > 180) & (np.hypot(a - 11.2, z - 26) < 1.7), "glow")
    q.on((a > 16.6) & (z < 21) & (z > 14.8) & (y > 119) & (y < 157.6), "gold2"); q.on((a < 5) & (z < 11.5) & (y > 160), "black"); return q.out()
def z_ppod(p, n, s):
    x, y, z = p.T; b = np.abs(np.abs(x - 150) - PO); nx, ny, nz = n.T; q = Zo(p, "gold"); q.on((z < 8.6) & (nz < -.3), "black"); q.on((nz < -.8) & (z < 3) & (b < 4), "glow"); q.on((ny < -.45) & (nz < -.15) & (y < 78), "black"); q.on((b < .9) & (nz > .4) & (y < 129), "gold2")
    q.on((y > 129.3) & (z > 15.8) & (b < 9.4), "black"); q.on((y > 157.5) & (z > 11), "black"); q.on((y > 152.3) & (y < 155) & (z > 12), "gold2"); q.on((y > 168) & (y < 181) & (z > 12), "gold"); q.on((np.hypot(b, z - 19.8) < 4.6) & (y > 186) & (ny > .4), "glow")
    q.on((np.abs(x - 150) > PO + 10.6) & (y > 114) & (y < 130) & (z > 15.4) & (z < 20), "black"); return q.out()
def z_pgun(p, n, s):
    x, y, z = p.T; y = y - 80.2; q = Zo(p, "black"); q.on(y > 36, "gold"); q.on((y > 9.4) & (y < 12.3), "gold2"); q.on((y > 24) & (y < 26.2) | (y > 31.5) & (y < 33), "gold2"); q.on(y < 8.9, "steel"); q.on((z < 1.3) & (y > 8.6), "gold2"); q.on((z > 10.7) & (y > 26) & (y < 36), "steel"); return q.out()
GL, GR = ("t", (150.75, 80.2, 0)), ("t", (129.65, 80.2, 0))
PAL = {
    "body": dict(file="pal/Body.stl", zones=z_pbody), "podL": dict(file="pal/Pod_L.stl", ops=[("t", (30.2, -22.7, 0))], zones=z_ppod), "podR": dict(file="pal/Pod_R.stl", ops=[("t", (71.5, 2., 0))], zones=z_ppod),
    "gunL": dict(file="pal/Arachnus_Blaze_Cannon_L.stl", ops=[GL], zones=z_pgun, bone="gun", tris=1.2), "gunR": dict(file="pal/Arachnus_Blaze_Cannon_R.stl", ops=[GR], zones=z_pgun, bone="gun", tris=1.2),
    "finL": dict(file="pal/Wing_L.stl", ops=[along((-.72, -.13, .69), (-.3, .94, -.13), (147.36, 149.69, 9.96)), ("t", (17.8, 14.96, -6.36))], zones=one("red")), "finR": dict(file="pal/Wing_R.stl", ops=[along((.72, -.13, .69), (.3, .94, -.13), (152.63, 149.69, 9.97)), ("t", (-17.8, 14.96, -6.36))], zones=one("red")),
}


# ---------- Coronus: whole body lies along x (nose -x), whole pods along y; rails 87.1 long in grooves 87.2; turret disc on the ring's floor; bolters on the nose ports
BO = [("r", "Z", 90), ("t", (34.02, 0, 0))]; QO = 48.9
def z_obody(p, n, s):
    x, y, z = p.T; a = np.abs(x); nx, ny, nz = n.T; r = np.hypot(x, y - 55); q = Zo(p, "gold"); q.on((nz < -.4) & (z < 24), "black")
    q.on((a < 9) & (y < -3.4) & (y > -36.5) & (z > 41.5) & (nz > .05), "red"); q.on((a < 10) & (z > 18.8) & (z < 30.4) & (y < -26), "black"); q.on((a < 8.8) & (z > 30.9) & (z < 35.4) & (y < -37) & (ny < -.3), "black")
    q.on((np.hypot(x + 4.4, z - 33) < 1.4) & (y < -37), "glow"); q.on((x > 1.6) & (x < 7.4) & (np.abs(z - 33.2) < 1.) & (y < -37), "glow")
    for cx, cz, rr in ((17.3, 32.5, 2.4), (18.8, 27, 1.9), (27.2, 33.2, 2.1), (12.3, 37.6, 1.2), (14.7, 36.3, 1.2)): q.on((np.hypot(a - cx, z - cz) < rr) & (y < -18), "glow")
    q.on((r < 22) & (z > 58.2), "gold2"); q.on((r < 15.6) & (z < 58.6) & (z > 55), "black"); q.on((r > 15.6) & (r < 19) & (z < 59.2) & (z > 55), "black"); q.on((a < 13.6) & (y > 86) & (y < 155) & (z > 55), "black")
    q.on((a > 13) & (y > 80) & (y < 90) & (z > 57) & (ny < -.35), "black"); q.on((a > 16.4) & (a < 24.6) & (y > 95) & (y < 143) & (nz > .5) & (z > 60), "red"); q.on((ny > .3) & (nz < .55) & (y > 134) & (s != 2), "black"); q.on((s == 2) & (z > 36) & (y > 158), "gold2")
    q.on((a < 1.6) & (z > 61.8) & (y > 80), "steel"); q.on((y > 94) & (y < 136) & (a > 24) & (z < 12.5) & (nz < -.2) & (nx * np.sign(x) > .4), "gold2"); return q.out()
def z_opod(p, n, s):
    x, y, z = p.T; b = np.abs(np.abs(x) - QO); nx, ny, nz = n.T; q = Zo(p, "gold"); q.on((nz < -.45) & (z < 21), "black"); q.on((ny < -.35) & (nz < -.3) & (y < -28), "black"); q.on((nz < -.8) & (z < .8) & (b < 4.6), "glow"); q.on((b < 1.3) & (nz > .4) & (y < 30), "gold2")
    q.on((z > 42.3) & (b < 11) & (y > 69.5 + 1.1 * (54 - z)) & (y < 125.5), "black"); q.on((np.abs(y - 99.6) < 1.7) & (z > 43), "gold2"); q.on((y > 92) & (z < 26.8) & (b < 8.2), "black"); q.on((y > 136) & (z > 12), "black"); q.on((np.abs(y - 118.5) < 1.5) & (z < 26.8) & (b < 8.2), "gold2")
    for c in (46.4, 33., 20.): q.on((ny > .5) & (y > 130) & (np.hypot(b, z - c) < 3.4), "glow")
    return q.out()
def z_otur(p, n, s):
    x, y, z = p.T; a = np.abs(x); q = Zo(p, "gold"); q.on(z < 60.6, "black"); q.on((n[:, 2] > .5) & (a < 3.4) & (z > 66), "red"); q.on((np.hypot(x + 1.2, z - 63.9) < 1.75) & (y < 47), "glow"); q.on((n[:, 1] > .7) & (y > 66) & (z > 61), "black"); return q.out()
def z_ogun(p, n, s):
    x, y, z = p.T; a = np.abs(x); k = y + 108.67 - 114.9; q = Zo(p, "gold"); q.on(k < 33.4, "black"); q.on((k > 9) & (k < 11.6) | (k > 21.7) & (k < 23.6) | (k > 28.4) & (k < 30.6), "gold2"); q.on(k < 8.6, "steel"); q.on((z < 61.9) & (k > 7.5) & (k < 34), "gold2"); q.on((a > 15.6) & (k > 41), "black"); q.on((n[:, 1] > .7) & (k > 60), "black"); return q.out()
COR = {
    "body": dict(file="cor/Body.stl", ops=BO, zones=z_obody), "podL": dict(file="cor/Pod_L.stl", ops=[("t", (-12.12, 11.8, -.25))], zones=z_opod), "podR": dict(file="cor/Pod_R.stl", ops=[("t", (-108.84, 11.8, -.25))], zones=z_opod),
    "turret": dict(file="cor/Turret.stl", ops=[("t", (-149.98, -108.67, 57.6))], zones=z_otur, bone="turret", cut=lambda p, s: s == 2), "guns": dict(file="cor/Turret.stl", ops=[("t", (-149.98, -108.67, 57.6))], zones=z_ogun, bone="gun", cut=lambda p, s: s != 2, tris=1.35),
    "bolL": dict(file="cor/Heavy_Bolter_L.stl", ops=[("t", (-55.9, -76.3, 20.8))], zones=lambda p, n, s: Zo(p, "black").on(p[:, 1] < -45.2, "steel").out()), "bolR": dict(file="cor/Heavy_Bolter_R.stl", ops=[("t", (-65.1, -76.3, 20.8))], zones=lambda p, n, s: Zo(p, "black").on(p[:, 1] < -45.2, "steel").out()),
    "finL": dict(file="cor/Wing_L.stl", ops=[along((-.68, 0, .74), (.185, -.97, .17), (54.61, 33.65, 17.01)), ("t", (-24.4, 81.35, -10.8))], zones=one("red")), "finR": dict(file="cor/Wing_R.stl", ops=[along((.68, 0, .74), (-.185, -.97, .17), (66.34, 33.65, 17.03)), ("t", (-96.56, 81.35, -10.83))], zones=one("red")),
}


KITS = {
    "coronus": dict(sc=.0496, hover=.7, mid=(0, 52), budget=29500, parts=COR, bones={"root": (None, None), "hull": ("root", (0, 60, 28)), "turret": ("hull", (0, 55, 58)), "gun": ("turret", (0, 58, 66))}, clips=TANK, fine=1.1, small=1.4, noise=2.2, cage=.6, sink=.08, lie=(-2, 5, 4), kick=.3, droop=4),
    "pallas": dict(sc=.0538, hover=.6, mid=(150, 128), budget=26000, parts=PAL, bones={"root": (None, None), "hull": ("root", (150, 135, 14)), "turret": ("hull", (150, 128, 6.5)), "gun": ("turret", (150, 128, 6.5))}, clips=TANK, fine=.8, small=1.2, noise=2.5, cage=.5, sink=.08, lie=(2, 6, 5), kick=.22, droop=0),
    "caladius": dict(sc=.0517, hover=.6, mid=(1.95, -15), budget=29500, parts=CAL, bones={"root": (None, None), "hull": ("root", (1.95, -10, -75)), "turret": ("hull", (1.95, 29.5, -60)), "gun": ("turret", (1.95, 34.9, -48.3))}, clips=TANK, fine=1., small=1.2, noise=2.5, cage=.5, sink=.08, lie=(-3, 5, 5)),
    "praetor": dict(sc=.0545, hover=.45, mid=(X0, -20), budget=28500, sink=.08, fine=.6, cage=.35, noise=4,
        parts={"bike": dict(tris=1.1, file="jet/Jetbike.stl", ops=[("s", .98), ("t", (10.52, -56.98, -67.3))], zones=z_bike, weights=w_bike),
               "rider": dict(file="jet/Jetbike_Rider.stl", ops=[RI], zones=z_rider, weights=w_rider, tris=1.3),
               "head": dict(file="g2/cus2_head.STL", ops=HED, zones=z_head, bone="head", tris=1.3),
               "lance": dict(file="lion/R_Arm_Lance.stl", ops=ARM, zones=z_lance, bone="lance", tris=1.2)},
        bones={"root": (None, None), "hull": ("root", (X0, -15, -48)), "rider": ("hull", (X0, -4, -40)), "head": ("rider", (X0, -7.6, -30.5)), "lance": ("rider", (-7.5, -7.6, -33.2)), "cape": ("hull", (X0, -3.6, -38.4)), "finL": ("hull", (X0 + 8.8, -40, -56.3)), "finR": ("hull", (X0 - 8.8, -40, -56.3))},
        clips={"idle_1": (4, bike_idle, ""), "move_1": (1.5, bike_move, ""), "melee_1": (1.1, bike_sweep, ""), "melee_2": (1., bike_thrust, ""), "fire_1": (.8, bike_fire, ""), "die_1": (1.6, bike_die, "fall")}),
}
