"""Turn an analysis layer into a small web-ready GeoJSON for the portfolio maps.

Reprojects to WGS84 (EPSG:4326, which MapLibre needs), keeps only the fields
you name, simplifies geometry and rounds coordinates so the file stays small.

Examples (run from the repo root, in the environment where you did the analysis):

  # Coachella sections with their NDVI change
  python tools/export_for_web.py results.gpkg data/coachella-ndvi-change.geojson \
      --layer sections --keep section_id ndvi_2015 ndvi_2025 ndvi_change owner_class \
      --rename ndvi_chg=ndvi_change

  # Ownership boundaries, dissolved by owner class
  python tools/export_for_web.py results.gpkg data/coachella-ownership.geojson \
      --layer ownership --keep owner_class --dissolve owner_class --tolerance 20

Needs geopandas (pip install geopandas).
"""
import argparse
import json

import geopandas as gpd
from shapely import set_precision


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="input file: GeoPackage, shapefile, GeoJSON, file geodatabase")
    ap.add_argument("dst", help="output .geojson path")
    ap.add_argument("--layer", help="layer name inside a GeoPackage or geodatabase")
    ap.add_argument("--keep", nargs="*", default=None, help="fields to keep (after renaming); default keeps all")
    ap.add_argument("--rename", nargs="*", default=[], help="old=new field renames")
    ap.add_argument("--dissolve", help="dissolve polygons by this field")
    ap.add_argument("--tolerance", type=float, default=10, help="simplify tolerance in meters (default 10)")
    ap.add_argument("--decimals", type=int, default=3, help="round numeric fields (default 3)")
    a = ap.parse_args()

    gdf = gpd.read_file(a.src, layer=a.layer) if a.layer else gpd.read_file(a.src)
    if gdf.crs is None:
        raise SystemExit("Input has no coordinate system. Set it before exporting.")
    gdf = gdf.rename(columns=dict(r.split("=", 1) for r in a.rename))
    gdf = gdf[~gdf.geometry.is_empty & gdf.geometry.notna()]
    gdf["geometry"] = gdf.geometry.make_valid()

    if a.dissolve:
        gdf = gdf.dissolve(by=a.dissolve, as_index=False)
    if a.keep is not None:
        missing = [k for k in a.keep if k not in gdf.columns]
        if missing:
            raise SystemExit(f"Fields not found: {missing}. Available: {[c for c in gdf.columns if c != 'geometry']}")
        gdf = gdf[a.keep + ["geometry"]]

    # Simplify in meters (UTM 11N suits the Coachella Valley; any projected CRS works), then go to WGS84.
    metric = gdf.estimate_utm_crs()
    gdf = gdf.to_crs(metric)
    gdf["geometry"] = gdf.geometry.simplify(a.tolerance, preserve_topology=True)
    gdf = gdf.to_crs(4326)
    gdf["geometry"] = set_precision(gdf.geometry.values, 1e-5)  # about 1 m
    gdf = gdf[~gdf.geometry.is_empty]

    for c in gdf.columns:
        if c != "geometry" and gdf[c].dtype.kind == "f":
            gdf[c] = gdf[c].round(a.decimals)

    gdf.to_file(a.dst, driver="GeoJSON")
    size_kb = len(open(a.dst, "rb").read()) / 1024
    with open(a.dst) as f:
        n = len(json.load(f)["features"])
    print(f"Wrote {n} features to {a.dst} ({size_kb:.0f} KB)")
    if size_kb > 5000:
        print("Over 5 MB: raise --tolerance, keep fewer fields, or consider PMTiles.")


if __name__ == "__main__":
    main()
