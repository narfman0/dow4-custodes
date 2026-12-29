"""glbinfo.py <glb>...: what is in the file, read without Blender: triangles, joints, materials, pictures, clips, height, weights"""
import json, struct, sys
for f in sys.argv[1:]:
    d = open(f, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; j = json.loads(d[20:20 + n]); b = d[28 + n:]; A = j["accessors"]
    P = [p for m in j["meshes"] for p in m["primitives"]]; print(f, "meshes", len(j["meshes"]), "prims", len(P), "tris", sum(A[p["indices"]]["count"] for p in P) // 3, "verts", sum(A[p["attributes"]["POSITION"]]["count"] for p in P), "joints", [len(s["joints"]) for s in j["skins"]])
    lo = [min(A[p["attributes"]["POSITION"]]["min"][i] for p in P) for i in range(3)]; hi = [max(A[p["attributes"]["POSITION"]]["max"][i] for p in P) for i in range(3)]; print(" box", [round(x, 2) for x in lo], [round(x, 2) for x in hi])
    for m in j["materials"]: print(" material", m["name"], {k: v for k, v in m.items() if k not in ("name", "extensions")})
    for i in j["images"]: v = j["bufferViews"][i["bufferView"]]; o = v.get("byteOffset", 0); print(" picture", i["name"], struct.unpack(">II", b[o + 16:o + 24]) if i["mimeType"].endswith("png") else i["mimeType"], v["byteLength"] // 1024, "KB")
    print(" clips", {a["name"]: round(max(A[s["input"]]["max"][0] for s in a["samplers"]), 2) for a in j["animations"]})
