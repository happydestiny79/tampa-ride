#!/usr/bin/env python3
"""One OSM tile -> tile.json (flat streets, extruded footprints, flagged heights).

Usage:
  python3 tampa_tile.py --out tile.json                      # fetch + build (Tampa bbox)
  python3 tampa_tile.py --osm raw.osm --out tile.json         # build from local xml
"""
import argparse, json, math, os, statistics, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

BBOX = (-82.4700, 27.9420, -82.4460, 27.9580)  # W,S,E,N  downtown Tampa ~2.4x1.8km
URL = "https://api.openstreetmap.org/api/0.6/map?bbox="
UA = {"User-Agent": "hermes-city-recon/1.0 (one-tile three.js scene)"}
LEVEL_M = 3.2


def fetch(bbox, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return dest
    req = urllib.request.Request(URL + ",".join(f"{v:.6f}" for v in bbox), headers=UA)
    with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest


def build(osm_path, out_path, bbox):
    lon0, lat0 = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    kx, kz = 111320 * __import__("math").cos(math.radians(lat0)), 110540

    def proj(lat, lon):
        return [round((lon - lon0) * kx, 1), round(-(lat - lat0) * kz, 1)]

    nodes, ways = {}, []
    for _, el in ET.iterparse(osm_path, events=("end",)):
        if el.tag == "node":
            nodes[el.get("id")] = proj(float(el.get("lat")), float(el.get("lon")))
            el.clear()
        elif el.tag == "way":
            ways.append((el.get("id"), {t.get("k"): t.get("v") for t in el.findall("tag")},
                         [nd.get("ref") for nd in el.findall("nd")]))
            el.clear()

    def pts(refs):
        out = [nodes[r] for r in refs if r in nodes]
        return out if len(out) >= (4 if out and out[0] == out[-1] else 3) else None

    streets, streets_by_class = [], ({})
    for _, tags, refs in ways:
        hw = tags.get("highway")
        if not hw or "area" in tags:
            continue
        p = [nodes[r] for r in refs if r in nodes]
        if len(p) < 2:
            continue
        cls = {"motorway": "highway", "trunk": "highway", "primary": "arterial",
               "secondary": "arterial", "tertiary": "collector", "residential": "local",
               "service": "service", "footway": "path", "cycleway": "path",
               "pedestrian": "path", "path": "path", "steps": "path"}.get(hw, "local")
        streets.append({"c": cls, "p": p})
    width = {"highway": 16, "arterial": 12, "collector": 9, "local": 7, "service": 4, "path": 2}

    buildings, heights, water = [], [], []
    for _, tags, refs in ways:
        if not tags:
            continue
        p = pts(refs)
        if not p:
            continue
        if tags.get("building"):
            h, guessed = None, False
            try:
                h = float(str(tags.get("height", "")).replace("m", "").strip())
            except ValueError:
                pass
            if h is None and tags.get("building:levels"):
                try:
                    h = float(tags["building:levels"]) * LEVEL_M
                except ValueError:
                    pass
            if h is None or h < 2 or h > 400:
                h, guessed = None, True
            buildings.append({"p": p, "h": h, "g": guessed, "k": tags.get("building")})
            if h:
                heights.append(h)
        elif tags.get("natural") == "water" or tags.get("waterway") == "riverbank":
            water.append({"p": p})

    uniq = {}
    for b in buildings:
        cx = sum(p[0] for p in b["p"]) / len(b["p"])
        cz = sum(p[1] for p in b["p"]) / len(b["p"])
        key = (round(cx / 2), round(cz / 2))
        prev = uniq.get(key)
        if prev is None or (b["h"], not b["g"]) > (prev["h"], not prev["g"]):
            uniq[key] = b
    buildings = list(uniq.values())

    fallback = round(statistics.median(heights), 1) if heights else 8.0
    for b in buildings:
        if b["h"] is None:
            b["h"], b["g"] = fallback, True

    data = {"meta": {"city": "Tampa, FL", "bbox": list(bbox), "lat0": lat0, "lon0": lon0,
                     "attribution": "Map data (c) OpenStreetMap contributors, ODbL 1.0",
                     "fallback_height": fallback, "widths": width,
                     "counts": {"streets": len(streets), "buildings": len(buildings),
                                "water": len(water), "guessed": sum(b["g"] for b in buildings)}},
            "streets": streets, "buildings": buildings, "water": water}
    with open(out_path, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    c = data["meta"]["counts"]
    print(f"{out_path} {os.path.getsize(out_path)/1e6:.1f}MB streets={c['streets']} "
          f"buildings={c['buildings']} guessed={c['guessed']} water={c['water']} "
          f"fallback_h={fallback}m")
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--osm")
    ap.add_argument("--out", default="tile.json")
    ap.add_argument("--bbox", nargs=4, type=float, default=BBOX)
    a = ap.parse_args()
    raw = a.osm or fetch(tuple(a.bbox), "tampa_raw.osm")
    build(raw, a.out, tuple(a.bbox))
