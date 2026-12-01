"""Check each map color ramp against the dark basemap (WCAG 1.4.11 asks for 3:1 for meaningful graphics)."""
def lum(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def ratio(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True); return (la + 0.05) / (lb + 0.05)
BACKGROUNDS = {"land": "#0e0e0e", "water": "#2c353c"}
RAMPS = {
    "ndvi_change (BrBG, diverging)": ["#dfc27d", "#bf812d", "#6b6b6b", "#35978f", "#80cdc1"],
    "flood_exposure (viridis, sequential)": ["#2a788e", "#22a884", "#7ad151", "#bddf26", "#fde725"],
    "transit_walk_minutes (cividis, sequential)": ["#7c7b78", "#a69d75", "#c4b56c", "#e1cc55", "#fee838"],
    "burn_severity (inferno, sequential)": ["#6b6b6b", "#d44842", "#f37819", "#fcb519", "#fcffa4"],
    "alumni_density (green sequential)": ["#3f8a6e", "#56a585", "#7cc4a2", "#acdfc4", "#e3f6ea"],
    "dunkin (purple county fill, orange points)": ["#7b5cc4", "#ffa94d"],
    "text and UI": ["#e8ecef", "#a9b4bf", "#ffc857"],
}
ok = True
for name, cols in RAMPS.items():
    print(name)
    for c in cols:
        r = {k: round(ratio(c, v), 2) for k, v in BACKGROUNDS.items()}
        flag = "" if r["land"] >= 3 else "  <-- below 3:1 on land"
        ok &= r["land"] >= 3
        print(f"  {c}  land {r['land']}:1  water {r['water']}:1{flag}")
print("all pass on land background" if ok else "SOME FAIL")
