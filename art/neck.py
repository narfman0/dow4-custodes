#!/usr/bin/python3
"""neck.py <glb> <joint of the head> <x,z of its foot:x,z of its top> <radius> [bottom,top height] [joint:r,g,b]: gives a finished figure a neck.

Two squad leaders wear a helmet of another kit where the sister's own head was cut off (kits.py, "prosecutor_leader" and
"vigilator_leader"): the cut took the neck along, and the helmet floated above the collar. The Sagittarum Guard's print kit has a
helmet and a hollow collar with nothing between them. This adds a short closed column from inside the collar to inside the helmet,
bottom held by the chest, top by the head. Its colour is one even spot of the picture (the UVs of the column all point there, so
picture, Army Painter areas and maps stay as they are): the helmet's plain steel, or the spot of a joint's surface nearest to the
colour named last. Steel looks black in the Sagittarum's deep collar, so his neck is gold like the armour. Changes the GLB in place;
run it after fit_human.py and before install.py, once ("neck" in asset.extras stops a second go).

    neck.py out/glb/kit_vigilator_leader.glb "bip01 head" " -.065,.015:-.09,.055" .058
    neck.py out/glb/kit_prosecutor_leader.glb "bip01 head" " -.08,.02:-.095,.05" .058
    neck.py out/glb/kit_sagittarum.glb "bip01 head" "0,.12:.01,.15" .085 1.53,1.78 "bip01 spine2:180,135,60"
"""
import io, json, struct, sys
import numpy as np
from PIL import Image

path, head, at, rad = sys.argv[1], sys.argv[2], np.array([[float(v) for v in e.split(",")] for e in sys.argv[3].split(":")]), float(sys.argv[4])
lo, hi = [float(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else (1.58, 1.80)
d = open(path, "rb").read(); n = struct.unpack_from("<I", d, 12)[0]; j = json.loads(d[20:20 + n]); b = bytearray(d[28 + n:])
if j["asset"].get("extras", {}).get("neck"): sys.exit("this model has its neck already")
TY = {5126: "<f4", 5123: "<u2", 5121: "u1", 5125: "<u4"}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
def acc(i):
    a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; assert "byteStride" not in v
    return np.frombuffer(bytes(b), TY[a["componentType"]], a["count"] * NC[a["type"]], v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, NC[a["type"]])
prim = j["meshes"][0]["primitives"][0]; A = prim["attributes"]
P, N, UV, J, W, I = [acc(A[k]) for k in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0")] + [acc(prim["indices"])]
names = [j["nodes"][k]["name"] for k in j["skins"][0]["joints"]]; H, C = names.index(head), names.index("bip01 spine2")

# the even steel spot: a point of the head (or of the joint named last) whose surroundings in the picture are grey, all alike and neither bright nor black
m = j["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]; v = j["bufferViews"][j["images"][j["textures"][m]["source"]]["bufferView"]]; o = v.get("byteOffset", 0)
im = np.asarray(Image.open(io.BytesIO(bytes(b[o:o + v["byteLength"]]))).convert("RGB"), np.float32); S = im.shape[0]
best = None
dom = J[np.arange(len(J)), W.argmax(1)]; src, _, lum = (sys.argv[6] if len(sys.argv) > 6 else head).partition(":"); lum = np.array([float(v) for v in lum.split(",")]) if lum else None
for k in np.where(dom == names.index(src))[0]:
    x, y = int(UV[k, 0] * S), int(UV[k, 1] * S)
    if not (12 < x < S - 12 and 12 < y < S - 12): continue
    q = im[y - 8:y + 9, x - 8:x + 9].reshape(-1, 3); c = q.mean(0); s = c.max() - c.min()
    score = q.std(0).max() + (s + abs(c.mean() - 75) * .5 if lum is None else np.abs(c - lum).mean())
    if best is None or score < best[0]: best = (score, UV[k].copy(), c)
print("colour", best[2].round(), "score", round(float(best[0]), 1))

RING, SEG = 7, 16; t = np.linspace(0, 1, RING); a = np.arange(SEG) * 2 * np.pi / SEG
r = rad * (1 + .22 * (1 - t) ** 2 + .035 * (np.arange(RING) % 2))   # wider at the foot, faint ribs
c = at[0] + (at[1] - at[0]) * t[:, None]
p = np.array([[c[i, 0] + r[i] * np.sin(q), lo + (hi - lo) * t[i], c[i, 1] + r[i] * np.cos(q)] for i in range(RING) for q in a])
nn = np.array([[np.sin(q), 0, np.cos(q)] for _ in range(RING) for q in a]); w = np.clip((t - .25) / .5, 0, 1).repeat(SEG)
f = np.array([(i * SEG + k, i * SEG + (k + 1) % SEG, (i + 1) * SEG + (k + 1) % SEG, i * SEG + k, (i + 1) * SEG + (k + 1) % SEG, (i + 1) * SEG + k) for i in range(RING - 1) for k in range(SEG)]).ravel()
jj = np.zeros((len(p), 4)); jj[:, 0] = C; jj[:, 1] = H; ww = np.zeros((len(p), 4)); ww[:, 0] = 1 - w; ww[:, 1] = w
new = {"POSITION": np.r_[P, p], "NORMAL": np.r_[N, nn], "TEXCOORD_0": np.r_[UV, np.repeat(best[1][None], len(p), 0)], "JOINTS_0": np.r_[J, jj], "WEIGHTS_0": np.r_[W, ww]}
def put(i, x):
    ac = j["accessors"][i]; x = x.astype(TY[ac["componentType"]]); b.extend(b"\0" * (-len(b) % 4)); old = j["bufferViews"][ac["bufferView"]]
    j["bufferViews"].append({k: v for k, v in dict(old, buffer=0, byteOffset=len(b), byteLength=x.nbytes).items()}); b.extend(x.tobytes())
    ac.update(bufferView=len(j["bufferViews"]) - 1, byteOffset=0, count=len(x) if x.ndim > 1 else x.size)
    if "min" in ac: ac["min"], ac["max"] = [float(q) for q in np.atleast_2d(x.T).T.min(0)] if x.ndim > 1 else [int(x.min())], [float(q) for q in x.max(0)] if x.ndim > 1 else [int(x.max())]
for k, x in new.items(): put(A[k], x)
if len(P) + len(p) > 65535: j["accessors"][prim["indices"]]["componentType"] = 5125
put(prim["indices"], np.r_[I.ravel(), f + len(P)])
j["asset"].setdefault("extras", {})["neck"] = 1; b.extend(b"\0" * (-len(b) % 4)); j["buffers"][0]["byteLength"] = len(b)
s = json.dumps(j, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
open(path, "wb").write(struct.pack("<III", 0x46546C67, 2, 28 + len(s) + len(b)) + struct.pack("<II", len(s), 0x4E4F534A) + s + struct.pack("<II", len(b), 0x004E4942) + b)
print(path, len(f) // 3, "triangles added")
