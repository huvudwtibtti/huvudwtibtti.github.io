"""Generate PLACEHOLDER GeoJSON for the two example projects.

These values are synthetic. They exist only so the site has something to draw
until the real analysis outputs replace them. Run from the repo root:
    python3 tools/make_placeholder_data.py
"""
import json, math, random

random.seed(42)

def cell(x, y, dx, dy):
    return [[[x, y], [x + dx, y], [x + dx, y + dy], [x, y + dy], [x, y]]]

def gauss(x, y, cx, cy, s):
    return math.exp(-(((x - cx) ** 2 + (y - cy) ** 2) / (2 * s * s)))

# Coachella Valley: real data now lives in data/coachella-ndvi-change.geojson (from Azriel's analysis), so it is not generated here.

# New York: flood exposure class 1-5 (fake), plus a few fake facilities
feats = []
d = 0.01
coast = [(-74.015, 40.705, 0.012), (-74.012, 40.678, 0.012), (-73.985, 40.577, 0.02),
         (-73.82, 40.60, 0.035), (-73.84, 40.64, 0.03), (-73.93, 40.60, 0.02),
         (-73.96, 40.73, 0.008)]
x = -74.05
while x < -73.75:
    y = 40.55
    while y < 40.80:
        cx, cy = x + d / 2, y + d / 2
        s = max(gauss(cx, cy, a, b, w) for a, b, w in coast) + random.uniform(0, 0.12)
        cls = 1 + min(4, int(s * 5))
        feats.append({
            "type": "Feature",
            "properties": {"exposure_class": cls},
            "geometry": {"type": "Polygon", "coordinates": cell(round(x, 4), round(y, 4), d, d)},
        })
        y += d
    x += d
facilities = [("Example hospital A", -74.005, 40.71), ("Example school B", -73.99, 40.68),
              ("Example shelter C", -73.98, 40.58), ("Example clinic D", -73.82, 40.595),
              ("Example school E", -73.86, 40.655), ("Example hospital F", -73.95, 40.74)]
for name, lon, lat in facilities:
    feats.append({"type": "Feature", "properties": {"facility": name},
                  "geometry": {"type": "Point", "coordinates": [lon, lat]}})
json.dump({"type": "FeatureCollection", "placeholder": True, "features": feats},
          open("data/nyc-flood-exposure.geojson", "w"), separators=(",", ":"))
print("wrote placeholder data")

# Chicago: minutes to walk to frequent transit (fake), plus fake routes and stations
feats = []
d = 0.01
routes = [  # (name, list of lon/lat) rough, invented lines
    ("Example line North", [(-87.63, 41.88), (-87.64, 41.92), (-87.66, 41.96), (-87.67, 42.00)]),
    ("Example line West", [(-87.63, 41.88), (-87.68, 41.88), (-87.73, 41.88), (-87.78, 41.88)]),
    ("Example line Southwest", [(-87.63, 41.88), (-87.66, 41.84), (-87.70, 41.81), (-87.74, 41.79)]),
    ("Example line South", [(-87.63, 41.88), (-87.63, 41.83), (-87.625, 41.78), (-87.62, 41.73)]),
]
stations = []  # invented stations about every 1.5 km along each line
for _, line in routes:
    for (a1, b1), (a2, b2) in zip(line, line[1:]):
        n = max(1, int(math.hypot((a2 - a1) * 83, (b2 - b1) * 111) / 1.5))
        stations += [(round(a1 + (a2 - a1) * k / n, 4), round(b1 + (b2 - b1) * k / n, 4)) for k in range(n + 1)]
x = -87.80
while x < -87.58:
    y = 41.72
    while y < 42.02:
        cx, cy = x + d / 2, y + d / 2
        if cx > -87.53 - (cy - 41.75) * 0.56:  # crude Lake Michigan shoreline cut-off
            y += d; continue
        km = min(math.hypot((cx - a) * 83, (cy - b) * 111) for a, b in stations)
        minutes = round(km / 5 * 60 + random.uniform(0, 4))
        feats.append({"type": "Feature", "properties": {"walk_min": minutes},
                      "geometry": {"type": "Polygon", "coordinates": cell(round(x, 4), round(y, 4), d, d)}})
        y += d
    x += d
for name, line in routes:
    feats.append({"type": "Feature", "properties": {"route": name},
                  "geometry": {"type": "LineString", "coordinates": [list(p) for p in line]}})
for i, (a, b) in enumerate(dict.fromkeys(stations)):
    feats.append({"type": "Feature", "properties": {"station": f"Example station {i + 1}"},
                  "geometry": {"type": "Point", "coordinates": [a, b]}})
json.dump({"type": "FeatureCollection", "placeholder": True, "features": feats},
          open("data/chicago-transit-access.geojson", "w"), separators=(",", ":"))

# Oregon Cascades: burn severity class from dNBR (fake fire), plus fire perimeter
feats = []
d = 0.01
cx0, cy0 = -122.15, 44.85
x = cx0 - 0.25
while x < cx0 + 0.25:
    y = cy0 - 0.16
    while y < cy0 + 0.16:
        cx, cy = x + d / 2, y + d / 2
        r = math.hypot((cx - cx0) / 0.22, (cy - cy0) / 0.12) + random.uniform(-0.12, 0.12)
        if r < 1:
            dnbr = round(max(0.05, 0.85 * (1 - r) + random.uniform(-0.1, 0.1)), 3)
            sev = 1 if dnbr < 0.1 else 2 if dnbr < 0.27 else 3 if dnbr < 0.44 else 4 if dnbr < 0.66 else 5
            feats.append({"type": "Feature", "properties": {"dnbr": dnbr, "severity": sev},
                          "geometry": {"type": "Polygon", "coordinates": cell(round(x, 4), round(y, 4), d, d)}})
        y += d
    x += d
ring = [[round(cx0 + 0.23 * math.cos(t / 40 * 2 * math.pi), 4), round(cy0 + 0.13 * math.sin(t / 40 * 2 * math.pi), 4)] for t in range(41)]
feats.append({"type": "Feature", "properties": {"perimeter": "Example fire perimeter"},
              "geometry": {"type": "LineString", "coordinates": ring}})
json.dump({"type": "FeatureCollection", "placeholder": True, "features": feats},
          open("data/oregon-burn-severity.geojson", "w"), separators=(",", ":"))
print("wrote Chicago and Oregon placeholder data")
