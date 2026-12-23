"""Extract the seven Assembly segments of Thiruvananthapuram Lok Sabha seat from DataMeet's shapefile (CC BY 2.5 IN)."""
import struct
from common import RAW, save
D = RAW / "datameet"
b = (D / "India_AC.dbf").read_bytes(); n, hl, rl = struct.unpack("<IHH", b[4:12]); fields, p, off = [], 32, 1
while b[p] != 13:
    fields.append((b[p:p+11].split(b"\0")[0].decode(), off, b[p+16])); off += b[p+16]; p += 32
recs = [{f: b[hl+i*rl+o:hl+i*rl+o+l].decode("latin1").strip() for f, o, l in fields} for i in range(n)]
def simplify(pts, tol):
    """Douglas-Peucker line simplification, iterative."""
    keep, st = {0, len(pts)-1}, [(0, len(pts)-1)]
    while st:
        a, z = st.pop(); (x1, y1), (x2, y2) = pts[a], pts[z]; L = ((x2-x1)**2+(y2-y1)**2)**.5; best, bi = 0, None
        for i in range(a+1, z):
            x, y = pts[i]; d = abs((x2-x1)*(y1-y)-(x1-x)*(y2-y1))/L if L else ((x-x1)**2+(y-y1)**2)**.5
            if d > best: best, bi = d, i
        if best > tol: keep.add(bi); st += [(a, bi), (bi, z)]
    return [pts[i] for i in sorted(keep)]
s = (D / "India_AC.shp").read_bytes(); p, i, out = 100, 0, []
while p < len(s):
    ln = struct.unpack(">I", s[p+4:p+8])[0]*2; c = s[p+8:p+8+ln]; r = recs[i]; i += 1; p += 8+ln
    if r.get("ST_NAME", "").upper() != "KERALA" or r.get("PC_NAME", "").upper()[:12] != "THIRUVANANTH": continue
    np, npt = struct.unpack("<II", c[36:44]); parts = list(struct.unpack(f"<{np}I", c[44:44+4*np]))+[npt]; q = 44+4*np
    pts = [struct.unpack("<dd", c[q+16*k:q+16*k+16]) for k in range(npt)]
    rings = [simplify(pts[a:z], .0004) for a, z in zip(parts, parts[1:])]
    out.append({"no": r["AC_NO"], "name": r["AC_NAME"].title(), "rings": [[[round(x, 4), round(y, 4)] for x, y in g] for g in rings]})
print(list(recs[0])); print([(o["no"], o["name"], sum(map(len, o["rings"]))) for o in out])
save("map.json", out)
