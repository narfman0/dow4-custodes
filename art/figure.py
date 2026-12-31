#!/usr/bin/python3
"""figure.py: repairs on a finished figure (.glb), without the kits and without Blender.

    figure.py mirror <in.glb> <out.glb>
        The whole figure as in a mirror: mesh, skeleton and clips, "l" and "r" in the joint names change places. For the kits built with
        mirror=True (kits.py): their skeletons hold the weapon in the left hand, the donors of the game in the right one, and the plugin
        turns the donor's paired moves onto our figure limb by limb, so the shield cut and the sword parried. Pictures and Army
        Painter areas stay as they are (they lie in UV space); a second run would turn it back, so asset.extras notes the first.

    figure.py legs <in.glb> <clip> <donor.glb> <clip of the donor> <out.glb> [down] [stride]
        The clip gets the legs of another figure's clip on the same skeleton (hips' height and turn included); trunk, arms and weapon go
        on as they were, in step with the new legs. down .07 = the soles that much lower (model units); stride 1.1 = every leg swings 10 % further. Prints the ground speed before and after.

    figure.py clip <in.glb> <clip,clip...> <other.glb> <out.glb>
        Takes these clips from another file of the same figure (a changed clip table, dreads/anim.py); all else stays byte for byte.

    figure.py grip <in.glb> <out.glb>
        Figures on the Grey Knight's skeleton: in his strikes the hand takes the halberd 0.77 m further along the shaft. Fist and spear of
        the kits are one piece and go with the halberd's bone, so the forearm was drawn out into a band. The spear is put back into the
        hand it was modelled in, in every clip; its turning and the arms stay as they are.

    figure.py wrist <in.glb> <clip> <other clip> <out.glb>
        For the Sagittarum, whose strike was made for a small weapon: the long gun hung from a bent wrist and went 0.6 m into the ground.
        In this clip the right hand keeps the bend of the other clip's first frame, and the barrel is raised where it would touch the ground.

    figure.py seat <in.glb> <distance> <out.glb>
        What hangs on the right hand (fist and gun) that much nearer to the elbow, in model units: the kit's fist stood off the cuff.
"""
import json, re, struct, sys
import numpy as np
TY = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
FPS = 30


class Glb:
    def __init__(s, path):
        d = open(path, "rb").read(); n = struct.unpack_from("<I", d, 12)[0]; s.j = json.loads(d[20:20 + n]); s.b = bytearray(d[28 + n:]); s.names = [x.get("name", "") for x in s.j["nodes"]]
        s.par = {c: i for i, x in enumerate(s.j["nodes"]) for c in x.get("children", [])}; s.ix = {n: i for i, n in enumerate(s.names)}; s.joints = s.j["skins"][0]["joints"]
        s.order = []; seen = set()
        def add(i):
            if i in seen: return
            if i in s.par: add(s.par[i])
            seen.add(i); s.order.append(i)
        for i in range(len(s.names)): add(i)
        ib = s.acc(s.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1); s.bind = {k: np.linalg.inv(m) for k, m in zip(s.joints, ib)}

    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; k = NC[a["type"]]; assert v.get("byteStride", 0) in (0, k * np.dtype(TY[a["componentType"]]).itemsize)
        return np.frombuffer(bytes(s.b), TY[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    def put(s, x, typ, comp=5126, target=None):
        x = np.asarray(x).astype(TY[comp]); s.b.extend(b"\0" * (-len(s.b) % 4)); v = dict(buffer=0, byteOffset=len(s.b), byteLength=x.nbytes)
        if target: v["target"] = target
        s.j["bufferViews"].append(v); s.b.extend(x.tobytes()); x = x.reshape(-1, NC[typ])
        s.j["accessors"].append(dict(bufferView=len(s.j["bufferViews"]) - 1, componentType=comp, count=len(x), type=typ, min=[float(q) for q in x.min(0)], max=[float(q) for q in x.max(0)])); return len(s.j["accessors"]) - 1

    def save(s, path):
        """Only what is still named goes into the file: the replaced clips and vertices do not stay as ballast."""
        use = set()
        for m in s.j["meshes"]:
            for p in m["primitives"]: use |= set(p["attributes"].values()) | {p["indices"]}
        for a in s.j.get("animations", []):
            for q in a["samplers"]: use |= {q["input"], q["output"]}
        for k in s.j["skins"]: use.add(k["inverseBindMatrices"])
        keep = sorted(use); re_ = {a: i for i, a in enumerate(keep)}; A = [s.j["accessors"][a] for a in keep]
        for m in s.j["meshes"]:
            for p in m["primitives"]: p["attributes"] = {k: re_[v] for k, v in p["attributes"].items()}; p["indices"] = re_[p["indices"]]
        for a in s.j.get("animations", []):
            for q in a["samplers"]: q["input"], q["output"] = re_[q["input"]], re_[q["output"]]
        for k in s.j["skins"]: k["inverseBindMatrices"] = re_[k["inverseBindMatrices"]]
        vs = sorted({a["bufferView"] for a in A} | {i["bufferView"] for i in s.j.get("images", [])}); rv, V, b = {}, [], bytearray()
        for v in vs:
            o = dict(s.j["bufferViews"][v]); b.extend(b"\0" * (-len(b) % 4)); at = o.get("byteOffset", 0); d = s.b[at:at + o["byteLength"]]; o["byteOffset"] = len(b); b.extend(d); rv[v] = len(V); V.append(o)
        for a in A: a["bufferView"] = rv[a["bufferView"]]
        for i in s.j.get("images", []): i["bufferView"] = rv[i["bufferView"]]
        s.j["accessors"], s.j["bufferViews"] = A, V; b.extend(b"\0" * (-len(b) % 4)); s.j["buffers"] = [dict(byteLength=len(b))]
        t = json.dumps(s.j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
        open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(t) + len(b)) + struct.pack("<II", len(t), 0x4E4F534A) + t + struct.pack("<II", len(b), 0x004E4942) + b)

    def clip(s, name):
        """frames x nodes: rotation, translation, scale, local, at 30 a second."""
        a = next(x for x in s.j["animations"] if x["name"] == name); L = max(float(s.acc(q["input"]).max()) for q in a["samplers"]); n = int(round(L * FPS)) + 1; T = np.arange(n) / FPS
        R, P, S = np.zeros((n, len(s.names), 4)), np.zeros((n, len(s.names), 3)), np.ones((n, len(s.names), 3))
        for i, x in enumerate(s.j["nodes"]): assert "matrix" not in x; R[:, i] = x.get("rotation", (0, 0, 0, 1)); P[:, i] = x.get("translation", (0, 0, 0)); S[:, i] = x.get("scale", (1, 1, 1))
        for c in a["channels"]:
            q = a["samplers"][c["sampler"]]; t, v = s.acc(q["input"])[:, 0].astype(float), s.acc(q["output"]).astype(float); i = c["target"]["node"]; assert q.get("interpolation", "LINEAR") != "CUBICSPLINE"
            if c["target"]["path"] == "rotation":
                for k in range(1, len(v)):
                    if v[k] @ v[k - 1] < 0: v[k] = -v[k]
            y = np.stack([np.interp(T, t, v[:, k]) for k in range(v.shape[1])], 1); {"rotation": R, "translation": P, "scale": S}[c["target"]["path"]][:, i] = y / np.linalg.norm(y, axis=1, keepdims=True) if v.shape[1] == 4 else y
        return R, P, S

    def setclip(s, name, R, P, S=None):
        a = next(x for x in s.j["animations"] if x["name"] == name); T = s.put(np.arange(len(R)) / FPS, "SCALAR"); a["samplers"], a["channels"] = [], []
        for i in s.joints:
            for path, v, typ in (("rotation", R[:, i], "VEC4"), ("translation", P[:, i], "VEC3")):
                a["samplers"].append(dict(input=T, output=s.put(v, typ), interpolation="LINEAR")); a["channels"].append(dict(sampler=len(a["samplers"]) - 1, target=dict(node=i, path=path)))

    def world(s, R, P):
        n = len(R); G, H = np.zeros_like(R), np.zeros_like(P)
        for i in s.order:
            if i in s.par: p = s.par[i]; G[:, i] = mul(G[:, p], R[:, i]); H[:, i] = H[:, p] + rot(G[:, p], P[:, i])
            else: G[:, i], H[:, i] = R[:, i], P[:, i]
        return G, H


def mul(a, b):
    a, b = np.broadcast_arrays(a, b); ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def inv(q): return q * np.array((-1, -1, -1, 1.))
def rot(q, v): v = np.broadcast_to(v, q.shape[:-1] + (3,)); u = q[..., :3]; t = 2 * np.cross(u, v); return v + q[..., 3:] * t + np.cross(u, t)
def quat(m):
    w = np.linalg.eigh(np.array([[m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0], [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0], [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0], [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], np.trace(m)]]) / 3, UPLO="L"); return w[1][:, -1]
def between(a, b): a, b = a / np.linalg.norm(a, axis=-1, keepdims=True), b / np.linalg.norm(b, axis=-1, keepdims=True); q = np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1); return q / np.linalg.norm(q, axis=-1, keepdims=True)


def other(n):
    """The joint's name on the other side."""
    sw = {"l": "r", "r": "l", "L": "R", "R": "L"}; return re.sub(r"(?<![A-Za-z])([lrLR])(?![A-Za-z])", lambda m: sw[m[1]], n)


def mirror(src, dst):
    g = Glb(src); e = g.j["asset"].setdefault("extras", {})
    if e.get("mirrored"): sys.exit("this figure has been mirrored already")
    X3, X4 = np.array((-1, 1, 1.)), np.array((1, -1, -1, 1.)); done = {}
    for x in g.j["nodes"]:
        if "translation" in x: x["translation"] = [float(v) for v in np.array(x["translation"]) * X3]
        if "rotation" in x: x["rotation"] = [float(v) for v in np.array(x["rotation"]) * X4]
    for i in g.joints: g.j["nodes"][i]["name"] = other(g.names[i])
    for m in g.j["meshes"]:
        for p in m["primitives"]:
            A = p["attributes"]; assert "TANGENT" not in A and "targets" not in p and p.get("mode", 4) == 4
            for k in ("POSITION", "NORMAL"): A[k] = g.put(g.acc(A[k]) * X3, "VEC3", target=34962)
            a = g.j["accessors"][p["indices"]]; p["indices"] = g.put(g.acc(p["indices"]).reshape(-1, 3)[:, ::-1], "SCALAR", a["componentType"], 34963)
    k = g.j["skins"][0]; D = np.diag((-1, 1, 1, 1.)); k["inverseBindMatrices"] = g.put((D @ g.acc(k["inverseBindMatrices"]).reshape(-1, 4, 4) @ D).reshape(-1, 16), "MAT4")
    for a in g.j["animations"]:
        for c in a["channels"]:
            q = a["samplers"][c["sampler"]]; f = {"rotation": (X4, "VEC4"), "translation": (X3, "VEC3")}.get(c["target"]["path"])
            if f and c["sampler"] not in done.setdefault(a["name"], set()): done[a["name"]].add(c["sampler"]); q["output"] = g.put(g.acc(q["output"]) * f[0], f[1])
    e["mirrored"] = 1; g.save(dst); print("mirrored:", dst)


def speed(g, name, R=None, P=None):
    """Ground speed of the planted foot in model units a second: the median over the frames in which a foot is low."""
    if R is None: R, P, _ = g.clip(name)
    H = g.world(R, P)[1]; out = []
    for s in "lr":
        f = H[:, g.ix[f"bip01 {s} toe0"]]; v = np.diff(f[:, 2]) * FPS; y = f[:-1, 1]; low = y < y.min() + .12 * np.ptp(y) + .01; out.append(abs(float(np.median(v[low]))))
    return round(float(np.mean(out)), 2)


def legs(src, name, donor, dname, dst, down=0., stride=1.):
    g, d = Glb(src), Glb(donor); R, P, S = g.clip(name); Rd, Pd, _ = d.clip(dname); before = speed(g, name)
    def phase(k, R, P): H = k.world(R, P)[1]; z = H[:, k.ix["bip01 l foot"], 2] - H[:, k.ix["bip01 r foot"], 2]; return np.angle(np.fft.fft(z[:-1])[1])
    # own clip at the donor's moments: same length, legs in the same phase
    n = len(Rd); m = len(R) - 1; off = (phase(d, Rd, Pd) - phase(g, R, P)) / (2 * np.pi); at = ((np.arange(n) / (n - 1) + off) % 1) * m; i0 = np.floor(at).astype(int) % m; f = (at - np.floor(at))[:, None, None]
    a, b = R[i0], R[(i0 + 1) % m]; b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b); R = a * (1 - f) + b * f; R /= np.linalg.norm(R, axis=-1, keepdims=True); P = P[i0] * (1 - f) + P[(i0 + 1) % m] * f
    G, H = g.world(R, P); Gd, Hd = d.world(Rd, Pd); J = lambda k, x: k.ix[f"bip01 {x}"]; pel, pd = J(g, "pelvis"), J(d, "pelvis"); new = {}
    B = lambda k, i: quat(k.bind[i][:3, :3]); at0 = lambda k, i: k.bind[i][:3, 3]
    turn = lambda x, al=None: mul(mul(Gd[:, d.ix[x]], inv(B(d, d.ix[x]))), B(g, g.ix[x]) if al is None else mul(al, B(g, g.ix[x])))
    new[pel] = turn("bip01 pelvis")
    LEN = lambda k, s: sum(np.linalg.norm(at0(k, J(k, f"{s} {a}")) - at0(k, J(k, f"{s} {b}"))) for a, b in (("thigh", "calf"), ("calf", "foot"))); ratio = LEN(g, "l") / LEN(d, "l")
    for s in "lr":
        for x, nx in (("thigh", "calf"), ("calf", "foot"), ("foot", None), ("toe0", None)):
            q = f"bip01 {s} {x}"
            if q not in g.ix or q not in d.ix: continue
            al = None if nx is None else between(at0(g, g.ix[q]) - at0(g, J(g, f"{s} {nx}")), at0(d, d.ix[q]) - at0(d, J(d, f"{s} {nx}")))   # the two rest poses' limb directions
            w = turn(q, al)
            if stride != 1 and x == "thigh":             # the swing about the hips' cross axis, further out both ways
                v = rot(Gd[:, d.ix[q]], rot(inv(Rd[0, J(d, f"{s} calf")] * 0 + np.array((0, 0, 0, 1.))), Pd[:, J(d, f"{s} calf")])); an = np.arctan2(v[:, 2], -v[:, 1]); e = (an - an.mean()) * (stride - 1) / 2; w = mul(np.stack([-np.sin(e), 0 * e, 0 * e, np.cos(e)], -1), w); extra = e
            elif stride != 1: w = mul(np.stack([-np.sin(extra), 0 * extra, 0 * extra, np.cos(extra)], -1), w) if x == "calf" else w
            new[g.ix[q]] = w
    # hips: the donor's way about its rest height, in our leg length; what hangs above keeps its own turn in the world
    hip = P[:, pel].copy(); Hp = Hd[:, pd] * ratio; top = {c for c in g.j["nodes"][pel].get("children", []) if "spine" in g.names[c]}
    for i in g.order:
        if i in top: new[i] = G[:, i]
        if i not in new: continue
    for i in g.order:
        p = g.par.get(i); Gp = G2[:, p] if i != g.order[0] and p is not None else np.tile((0, 0, 0, 1.), (n, 1))
        if i == g.order[0]: G2, H2 = np.zeros_like(G), np.zeros_like(H)
        if i in new: R[:, i] = mul(inv(Gp), new[i])
        if i == pel: P[:, i] = rot(inv(Gp), Hp - (H2[:, p] if p is not None else 0))
        G2[:, i] = mul(Gp, R[:, i]) if p is not None else R[:, i]; H2[:, i] = (H2[:, p] + rot(Gp, P[:, i])) if p is not None else P[:, i]
    # soles on the floor: the lowest toe or foot joint as deep as in the figure's own clip
    F = [g.ix[f"bip01 {s} {x}"] for s in "lr" for x in ("toe0", "foot") if f"bip01 {s} {x}" in g.ix]; dy = H[:, F, 1].min() - H2[:, F, 1].min() - down; Gp = G2[:, g.par[pel]]; P[:, pel] += rot(inv(Gp), np.tile((0, dy, 0), (n, 1)))
    g.setclip(name, R, P); after = speed(g, name, R, P); g.save(dst); print(f"{name}: {n - 1} frames, ground speed {before} -> {after} (model units a second), leg ratio {ratio:.2f}, hips moved {dy:+.3f}")


def clips(src, names, other_, dst):
    g, d = Glb(src), Glb(other_); B = lambda k, i: quat(k.bind[i][:3, :3])
    for n in names.split(","):
        R, P, S = d.clip(n); Gd, Hd = d.world(R, P); f = len(R); N, T = np.tile((0, 0, 0, 1.), (f, len(g.names), 1)), np.zeros((f, len(g.names), 3)); Go, Ho = N.copy(), T.copy(); R0, P0, _ = g.clip(g.j["animations"][0]["name"])
        for i in g.order:
            p = g.par.get(i); Gp, Hp = (Go[:, p], Ho[:, p]) if p is not None else (N[:, i] * 0 + np.array((0, 0, 0, 1.)), T[:, i] * 0)
            if i in g.bind and g.names[i] in d.ix: k = d.ix[g.names[i]]; Go[:, i] = mul(mul(Gd[:, k], inv(B(d, k))), B(g, i)); Ho[:, i] = Hd[:, k]; N[:, i] = mul(inv(Gp), Go[:, i]); T[:, i] = rot(inv(Gp), Ho[:, i] - Hp)
            else: N[:, i], T[:, i] = R0[0, i], P0[0, i]; Go[:, i] = mul(Gp, N[:, i]); Ho[:, i] = Hp + rot(Gp, T[:, i])
        g.setclip(n, N, T); print(n, f - 1, "frames")
    g.save(dst)


def grip(src, dst, weapon="grey_knight_hallebarde", hand="bip01 r hand"):
    g = Glb(src); w, h = g.ix[weapon], g.ix[hand]; off = (np.linalg.inv(g.bind[w]) @ np.r_[g.bind[h][:3, 3], 1])[:3]
    for a in g.j["animations"]:
        R, P, S = g.clip(a["name"]); G, H = g.world(R, P); at = H[:, h] - rot(G[:, w], off); d = float(np.linalg.norm(at - H[:, w], axis=1).max())
        if d < .01: continue
        p = g.par[w]; P[:, w] = rot(inv(G[:, p]), at - H[:, p]); g.setclip(a["name"], R, P); print(f"{a['name']}: spear moved by {d:.2f} back into the hand")
    g.save(dst)


def held(g, h):
    """Vertices that hang on one joint, in its own space."""
    out = []
    for m in g.j["meshes"]:
        for p in m["primitives"]: A = p["attributes"]; w = g.acc(A["WEIGHTS_0"]).astype(float); own = np.array(g.joints)[g.acc(A["JOINTS_0"])[np.arange(len(w)), w.argmax(1)]] == h; out.append((A, own))
    return out


def wrist(src, name, other_, dst, hand="bip01 r hand"):
    g = Glb(src); h = g.ix[hand]; R, P, S = g.clip(name); R[:, h] = g.clip(other_)[0][0, h]; G, H = g.world(R, P); M = np.linalg.inv(g.bind[h])
    v = np.concatenate([g.acc(A["POSITION"])[own] for A, own in held(g, h)]).astype(float) @ M[:3, :3].T + M[:3, 3]; v = v[::7]; far = v[np.linalg.norm(v, axis=1).argmax()]; up = np.zeros(len(R))
    turn = lambda f, x: np.r_[ax[f] * np.sin(x / 2), np.cos(x / 2)]; d = rot(G[:, h], far); d[:, 1] = 0; ax = np.cross(d, (0, 1, 0)); ax /= np.linalg.norm(ax, axis=1, keepdims=True)
    for f in range(len(R)):
        while up[f] < 1.6 and (rot(np.tile(mul(turn(f, up[f]), G[f, h]), (len(v), 1)), v)[:, 1] + H[f, h, 1]).min() < .03: up[f] += .02
    k = np.exp(-(np.arange(-6, 7) / 3.) ** 2); most = np.max([np.roll(np.pad(up, 4, mode="edge"), i) for i in range(-3, 4)], 0)[4:-4]; up = np.convolve(np.pad(most, 6, mode="edge"), k / k.sum(), "valid")
    for f in range(len(R)): R[f, h] = mul(inv(G[f, g.par[h]]), mul(turn(f, up[f]), G[f, h]))
    for f in range(1, len(R)):
        if R[f, h] @ R[f - 1, h] < 0: R[f, h] *= -1
    print(f"{name}: barrel raised by up to {np.degrees(up.max()):.0f} degrees"); g.setclip(name, R, P); g.save(dst)


def seat(src, by, dst, hand="bip01 r hand"):
    g = Glb(src); h = g.ix[hand]; d = g.bind[g.par[h]][:3, 3] - g.bind[h][:3, 3]; n = 0
    for A, own in held(g, h): q = g.acc(A["POSITION"]).copy(); q[own] += d / np.linalg.norm(d) * by; A["POSITION"] = g.put(q, "VEC3", target=34962); n += own.sum()
    print(f"{n} vertices moved by {by} towards the elbow"); g.save(dst)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["mirror"] and len(a) == 3: mirror(*a[1:])
    elif a[:1] == ["legs"] and len(a) in (6, 7, 8): legs(*a[1:6], *(float(v) for v in a[6:]))
    elif a[:1] == ["clip"] and len(a) == 5: clips(*a[1:])
    elif a[:1] == ["grip"] and len(a) == 3: grip(*a[1:])
    elif a[:1] == ["wrist"] and len(a) == 5: wrist(*a[1:])
    elif a[:1] == ["seat"] and len(a) == 4: seat(a[1], float(a[2]), a[3])
    else: sys.exit(__doc__)
