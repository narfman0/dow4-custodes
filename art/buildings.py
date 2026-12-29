#!/usr/bin/python3
"""buildings.py: after remake_colours.py: pale metal of three buildings turned into gold, the headquarters with statues (hq.py) put in.

Writes out/remake/<model>/<model>.glb, out/models/<model>.tyrm and .paint. Run again after every remake_colours.py."""
import io, json, os, struct, subprocess, sys, gzip
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); TOOLS = os.environ.get("TOOLS", os.path.expanduser("~/workspace/dow4-factions-custodes/tools")); sys.path[:0] = [TOOLS, HERE]
import gild, pack_paint, shutil  # noqa: E402
from remake_colours import read_glb, write_glb, jsonc  # noqa: E402
LUM = np.array([.2126, .7152, .0722], np.float32); sch = jsonc(f"{REPO}/pack/schemes.json"); sch = sch["schemes"] if isinstance(sch, dict) else sch; first = np.array([sch[0][k] for k in ("primary", "secondary", "trim")], np.float32) / 255
def share(name, size):
    p = f"{REPO}/out/models/{name}.paint"
    if not os.path.exists(p): return np.zeros(size[::-1] + (3,), np.float32)
    b = gzip.open(p).read(); return np.asarray(Image.open(io.BytesIO(b[8:])).convert("RGB").resize(size), np.float32) / 255
def pic(doc, blob):
    t = doc["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]; k = doc["textures"][t]["source"]; v = doc["bufferViews"][doc["images"][k]["bufferView"]]; s = v.get("byteOffset", 0); return k, np.asarray(Image.open(io.BytesIO(blob[s:s + v["byteLength"]])).convert("RGB"), np.float32) / 255
def put(doc, blob, k, a):
    o = io.BytesIO(); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(o, "PNG", compress_level=4); doc["images"][k]["mimeType"] = "image/png"; parts, at = [], 0
    for i, v in enumerate(doc["bufferViews"]):
        s = v.get("byteOffset", 0); d = o.getvalue() if i == doc["images"][k]["bufferView"] else blob[s:s + v["byteLength"]]; pad = -at % 4; parts.append(b"\0" * pad + d); v["byteOffset"], v["byteLength"] = at + pad, len(d); at += pad + len(d)
    doc["buffers"] = [{"byteLength": at}]; return b"".join(parts)
new = {}
for n in ("bld_teleporter", "bld_turret", "bld_bunker"):
    p = f"{REPO}/out/remake/{n}/{n}.glb"; doc, blob = read_glb(p)
    if "gild" in doc["asset"].get("extras", {}): print(n, "already gold"); continue
    k, a = pic(doc, blob); o = dict(gild.GOLD, below=.26, dark=[52, 32, 12], mid=[176, 124, 50], light=[250, 214, 130], amount=.92); g = gild.gild(a, o); ch = np.abs(g - a).max(-1) > .02; q = share(n, (a.shape[1], a.shape[0])); w = np.clip(np.minimum((g @ LUM) / (first[0] @ LUM), (g / np.maximum(first[0], .04)).min(-1)), 0, 1); q[ch] = 0; q[..., 0] = np.where(ch, w, q[..., 0]); new[n] = q
    blob = put(doc, blob, k, g); doc["asset"].setdefault("extras", {})["gild"] = o; write_glb(p, doc, blob); print(n, "gilded", round(float(ch.mean()), 2))
h = f"{REPO}/out/hq/bld_hq.glb"
if os.path.exists(h):
    old = share("bld_hq", (2048, 2048)) if not os.path.exists(f"{REPO}/out/hq/share.npy") else np.load(f"{REPO}/out/hq/share.npy"); np.save(f"{REPO}/out/hq/share.npy", old); doc, blob = read_glb(h); k, a = pic(doc, blob); st = a[:, 2048:]; w = np.clip(np.minimum((st @ LUM) / (first[0] @ LUM), (st / np.maximum(first[0], .04)).min(-1)), 0, 1); q = np.zeros(a.shape, np.float32); q[:, :2048] = old; q[:, 2048:, 0] = w; new["bld_hq"] = q; shutil.copy(h, f"{REPO}/out/remake/bld_hq/bld_hq.glb")
    m = json.load(open(f"{REPO}/pack/mapping.json")); m["models"]["bld_hq"]["height"] = 28.9; json.dump(m, open(f"{REPO}/pack/mapping.json", "w"), indent=2); open(f"{REPO}/pack/mapping.json", "a").write("\n")
subprocess.run(["/usr/bin/python3", f"{TOOLS}/pack_models.py", REPO, "--force", *new], check=True)
for n, q in new.items(): pack_paint.write(f"{REPO}/out/models/{n}.paint", q)
