#!/usr/bin/python3
"""swap_arm.py <body.glb> <arm.glb> <out.glb> [--weapon-only] [--scale S] [--turn DEG] [--shift x,y,z]
           [--paint <body.paint> <arm.paint> <out.paint>]

A finished figure gets the right arm and the weapon of another finished figure; no print kits needed. Both must stand on rigs with the
same bones (the Allarus among themselves, the spear guards and the wardens among themselves); where their joints rest elsewhere the arm goes along. The two texture sets go side by side into
one twice as wide, the Army Painter areas (--paint) the same way.

--weapon-only: for figures on DIFFERENT rigs. Only the weapon with the fist on it moves; it is turned and shifted from one fist to the
other (spear axis onto spear axis, blade down), and made --scale times as large. --turn rolls it about its shaft.
"""
import argparse, gzip, io, json, os, struct, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.environ.get("TOOLS", os.path.expanduser("~/workspace/dow4-factions/tools")))
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
WEAPON = ("gk_hallebarde", "grey_knight_hallebarde")
ARM = WEAPON + ("bip01 r forearm", "bip01 r upperarm", "bip01 r hand", "bone_elbow_r")


class Figure:
    def __init__(s, path):
        b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]
        s.j, s.b = json.loads(b[20:20 + n]), b[28 + n:]
        p = s.j["meshes"][0]["primitives"]
        if len(s.j["meshes"]) != 1 or len(p) != 1: sys.exit(path + ": one mesh with one material expected")
        a = p[0]["attributes"]; s.prim = p[0]
        s.P, s.N, s.T, s.W, s.J = (s.acc(a[k]).copy() for k in ("POSITION", "NORMAL", "TEXCOORD_0", "WEIGHTS_0", "JOINTS_0"))
        s.F = s.acc(p[0]["indices"]).reshape(-1, 3).astype(np.int64)
        s.bones = [s.j["nodes"][i]["name"] for i in s.j["skins"][0]["joints"]]
        s.ibm = s.acc(s.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        top = np.array(s.bones)[s.J[np.arange(len(s.J)), s.W.argmax(1)]]
        s.top = lambda names: np.isin(top, names)
        m = s.j["materials"][0]; r = m["pbrMetallicRoughness"]
        s.img = [s.j["textures"][i]["source"] for i in (r["baseColorTexture"]["index"], r["metallicRoughnessTexture"]["index"], m["normalTexture"]["index"])]

    def acc(s, i):
        a = s.j["accessors"][i]; v = s.j["bufferViews"][a["bufferView"]]; n, t = NC[a["type"]], CT[a["componentType"]]
        return np.frombuffer(s.b, t, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)

    def picture(s, i):
        v = s.j["bufferViews"][s.j["images"][i]["bufferView"]]; o = v.get("byteOffset", 0)
        return Image.open(io.BytesIO(s.b[o:o + v["byteLength"]])).convert("RGB")

    def at(s, bone): return np.linalg.inv(s.ibm[s.bones.index(bone)])[:3, 3]


def frame(f, turn=0.0):
    """Where the weapon is: shaft direction (towards the blade), its side, the point in the fist."""
    q = f.P[f.top(WEAPON)]; hand = f.at("bip01 r hand"); c = q.mean(0)
    ax = np.linalg.svd(q - c, full_matrices=False)[2][0]
    ax = ax if ax[2] > 0 else -ax                       # both spears point forward (+z)
    t = (q - c) @ ax; lo, hi = np.percentile(t, (1, 99)); mid = q[(t > lo) & (t < lo + .35 * (hi - lo))].mean(0)   # the thin half gives the line
    grip = mid + ax * ((hand - mid) @ ax)
    down = np.array((0., -1., 0.)); e = down - ax * (down @ ax); e /= np.linalg.norm(e); s = np.cross(ax, e); a = np.radians(turn)
    e = e * np.cos(a) + s * np.sin(a)
    return np.stack([ax, e, np.cross(ax, e)], 1), grip


def beside(a, b):
    h = max(a.height, b.height); a, b = (i if i.size == (h, h) else i.resize((h, h), Image.LANCZOS) for i in (a, b))
    o = Image.new("RGB", (2 * h, h)); o.paste(a, (0, 0)); o.paste(b, (h, 0)); return o


def share(path):
    d = gzip.open(path).read()
    if d[:4] != b"PNT2": sys.exit(path + ": not a PNT2 file")
    return Image.open(io.BytesIO(d[8:])).convert("RGB").transpose(Image.Transpose.FLIP_TOP_BOTTOM)   # stored upside down, write() turns it again


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("body"); ap.add_argument("arm"); ap.add_argument("out"); ap.add_argument("--weapon-only", action="store_true")
    ap.add_argument("--scale", type=float, default=1.0); ap.add_argument("--turn", type=float, default=0.0); ap.add_argument("--shift", default="0,0,0")
    ap.add_argument("--paint", nargs=3)
    o = ap.parse_args(); A, B = Figure(o.body), Figure(o.arm); names = WEAPON if o.weapon_only else ARM
    out_ = A.top(names)[A.F].sum(1) >= 2; in_ = B.top(names)[B.F].sum(1) >= 2
    FA, FB = A.F[~out_], B.F[in_]; ua, ia = np.unique(FA, return_inverse=True); ub, ib = np.unique(FB, return_inverse=True)
    P, N, W = B.P[ub], B.N[ub], B.W[ub].copy()
    if o.weapon_only:
        (Ra, ga), (Rb, gb) = frame(A), frame(B, o.turn); R = Ra @ Rb.T
        P = (P - gb) @ R.T * o.scale + ga + np.array([float(x) for x in o.shift.split(",")]); N = N @ R.T
        J = np.zeros_like(A.J[:1]).repeat(len(ub), 0); J[:, 0] = A.bones.index(next(b for b in WEAPON if b in A.bones)); W[:] = 0; W[:, 0] = 1
    else:
        if A.bones != B.bones: sys.exit("not the same rig: only --weapon-only")
        J = B.J[ub]; M = np.linalg.inv(A.ibm.astype(float)) @ B.ibm; M = (M[J] * W[..., None, None]).sum(1)   # joints rest elsewhere: go with the bones
        P = np.einsum("nij,nj->ni", M[:, :3, :3], P) + M[:, :3, 3] + np.array([float(x) for x in o.shift.split(",")]); N = np.einsum("nij,nj->ni", M[:, :3, :3], N); N /= np.linalg.norm(N, axis=1, keepdims=True).clip(1e-9)
    T = lambda t, side: np.stack([t[:, 0] / 2 + side / 2, t[:, 1]], 1)
    for f, u in ((A, ua), (B, ub)):
        if f.T[u].min() < -1e-3 or f.T[u].max() > 1.001: sys.exit("texture coordinates outside the picture")
    cat = lambda a, b, t: np.concatenate([a, b]).astype(t)
    arrays = {"POSITION": cat(A.P[ua], P, np.float32), "NORMAL": cat(A.N[ua], N, np.float32), "TEXCOORD_0": cat(T(A.T[ua], 0), T(B.T[ub], 1), np.float32),
              "JOINTS_0": cat(A.J[ua], J, A.J.dtype), "WEIGHTS_0": cat(A.W[ua], W, A.W.dtype)}
    idx = np.concatenate([ia.reshape(-1), ib.reshape(-1) + len(ua)]).astype(np.uint32)
    j, blob = A.j, bytearray(A.b)

    def view(raw):
        blob.extend(b"\0" * (-len(blob) % 4)); j["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw)}); blob.extend(raw)
        return len(j["bufferViews"]) - 1
    for k, a in arrays.items():
        q = j["accessors"][A.prim["attributes"][k]]; q.update(bufferView=view(a.tobytes()), count=len(a)); q.pop("byteOffset", None)
        if k == "POSITION": q.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    q = j["accessors"][A.prim["indices"]]; q.update(bufferView=view(idx.tobytes()), count=len(idx), componentType=5125); q.pop("byteOffset", None); q.pop("min", None); q.pop("max", None)
    for a, b in zip(A.img, B.img):
        s = io.BytesIO(); beside(A.picture(a), B.picture(b)).save(s, "PNG", compress_level=6); j["images"][a].update(bufferView=view(s.getvalue()), mimeType="image/png")
    used = sorted({a["bufferView"] for a in j["accessors"] if "bufferView" in a} | {i["bufferView"] for i in j["images"]})   # leave the old data out
    new, views = bytearray(), []
    for i in used:
        v = dict(j["bufferViews"][i]); s = v.get("byteOffset", 0); new.extend(b"\0" * (-len(new) % 4)); r = blob[s:s + v["byteLength"]]; v["byteOffset"] = len(new); new.extend(r); views.append(v)
    for x in j["accessors"] + j["images"]:
        if "bufferView" in x: x["bufferView"] = used.index(x["bufferView"])
    new.extend(b"\0" * (-len(new) % 4)); j["bufferViews"] = views; j["buffers"] = [{"byteLength": len(new)}]
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" " * (-len(t) % 4)
    with open(o.out, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(new)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(new), b"BIN\0") + new)
    a = arrays["POSITION"]; print(os.path.basename(o.out), len(idx) // 3, "triangles;", int(out_.sum()), "out,", int(in_.sum()), "in; box", a.min(0).round(2).tolist(), a.max(0).round(2).tolist(),
                                  "was", A.P.min(0).round(2).tolist(), A.P.max(0).round(2).tolist())
    if o.paint:
        import pack_paint
        pack_paint.write(o.paint[2], np.asarray(beside(share(o.paint[0]), share(o.paint[1])), np.float32) / 255)


if __name__ == "__main__":
    main()
