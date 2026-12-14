#!/usr/bin/env python3
"""Cut OSM canal centrelines between documented anchor points for the
east-Bangkok canal-wall overlay. Input: waterways GeoJSON (osmium export).
Output: GeoJSON FeatureCollection of segment geometries keyed by id."""
import json, sys
from shapely.geometry import LineString, Point, shape, mapping
from shapely.ops import linemerge, substring

src = json.load(open(sys.argv[1]))
def canal(name):
    lines = [shape(f["geometry"]) for f in src["features"] if f["properties"].get("name") == name]
    m = linemerge(lines)
    if m.geom_type == "MultiLineString":           # keep the longest connected piece
        m = max(m.geoms, key=lambda g: g.length)
    return m

KX = 111320 * 0.9716   # metres per degree lon at ~13.7N
def metres(line):
    c = list(line.coords)
    return sum(((b[0]-a[0])*KX)**2 + ((b[1]-a[1])*110574)**2 for a, b in zip(c, c[1:])) and \
        sum((((b[0]-a[0])*KX)**2 + ((b[1]-a[1])*110574)**2) ** 0.5 for a, b in zip(c, c[1:]))

def cut(line, a, b):
    """a, b = (lat, lon) anchors; returns the canal piece between their projections."""
    da = line.project(Point(a[1], a[0])); db = line.project(Point(b[1], b[0]))
    if da > db: da, db = db, da
    seg = substring(line, da, db)
    return seg

pk = canal("คลองพระโขนง")
hm = canal("คลองหัวหมาก")
pw = canal("คลองประเวศบุรีรมย์")
nb = canal("คลองหนองบอน")
ss = canal("คลองแสนแสบ")
for n, l in [("pk", pk), ("hm", hm), ("pw", pw), ("nb", nb), ("ss", ss)]:
    print(n, l.geom_type, round(metres(l)), "m", l.coords[0], l.coords[-1], file=sys.stderr)

A = {
    "mouth": (13.69911, 100.58018), "rotfai": (13.70524, 100.58855), "ps": (13.70903, 100.59520),
    "sukhumvit": (13.7112, 100.5970), "onnut19": (13.7133, 100.6124), "huamak": (13.71473, 100.62390),
    "srinakarin": (13.71492, 100.63927), "lao": (13.7274, 100.6310), "nongbon_j": (13.71809, 100.65150),
    "nongbon_lake": (13.70004, 100.65294), "songhong": (13.71717, 100.67889), "bkk_east": (13.69936, 100.85515),
}
segs = {
    "P0": cut(pk, A["mouth"], A["rotfai"]),
    "P0B": cut(pk, A["rotfai"], A["ps"]),
    "P1": cut(pk, A["ps"], A["sukhumvit"]),
    "P2": cut(pk, A["sukhumvit"], A["onnut19"]),
    "P3": cut(pk, A["onnut19"], A["huamak"]),
    "PK_UP": cut(pk, A["huamak"], A["srinakarin"]),
    "R1": cut(hm, A["huamak"], A["lao"]),
    "R2a": cut(pw, A["srinakarin"], A["songhong"]),
    "R2b": cut(pw, A["songhong"], A["bkk_east"]),
    "R3": cut(nb, A["nongbon_j"], A["nongbon_lake"]),
    # BMA's Saen Saep works cover the ~47.5 km Bangkok section, measured from the western (Pratunam) end
    "SS": substring(ss, 0, 47500 / metres(ss), normalized=True) if ss.coords[0][0] < ss.coords[-1][0]
          else substring(ss, 1 - 47500 / metres(ss), 1, normalized=True),
}
out = {"type": "FeatureCollection", "features": []}
for k, g in segs.items():
    g = g.simplify(0.00003)
    print(k, round(metres(g)), "m", file=sys.stderr)
    out["features"].append({"type": "Feature", "properties": {"id": k, "length_m": round(metres(g))},
                            "geometry": {"type": "LineString", "coordinates": [[round(x, 5), round(y, 5)] for x, y in g.coords]}})
json.dump(out, open(sys.argv[2], "w"))
