"""Soyosan paketini yasaydi: uv run python -m hiking_data.build"""

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from shapely.geometry import LineString, Point, box

from . import courses, elevation, gpx, osm, soyosan, tiles

ROOT = Path(__file__).resolve().parents[1]
GPX_PAGE = "https://www.data.go.kr/data/15098177/fileData.do"
OSM_CREDIT = "© OpenStreetMap"


def feature(geometry_type, coordinates, **properties) -> dict:
    return {
        "type": "Feature",
        "geometry": {"type": geometry_type, "coordinates": coordinates},
        "properties": {k: v for k, v in properties.items() if v is not None},
    }


def clipped(coords, area):
    """Chiziqning hudud ichidagi bo'laklari."""
    if len(coords) < 2:
        return []
    part = LineString(coords).intersection(area)
    return [list(g.coords) for g in getattr(part, "geoms", [part]) if g.geom_type == "LineString"]


def osm_layers(source: osm.Osm, height: elevation.Elevation, area) -> dict:
    layers = {k: [] for k in ("trails", "roads", "waterways", "peaks", "facilities", "junctions")}
    for way in source.ways:
        tags = way["tags"]
        kind = tags.get("highway") or tags.get("waterway")
        if kind is None:
            continue
        layer = (
            "waterways" if "waterway" in tags else "trails" if kind in osm.TRAILS else "roads"
        )
        for part in clipped(source.line(way), area):
            coords = height.add(part) if layer == "trails" else part
            layers[layer].append(
                feature("LineString", coords, osm_id=f"way/{way['id']}", kind=kind,
                        name=tags.get("name"), surface=tags.get("surface"))
            )
    board_names = {
        value[1]: name for name, value in soyosan.POINTS.items()
        if name in soyosan.PEAKS and value[1] != name
    }
    for tags, point, osm_id in source.places():
        if not area.covers(Point(point)):
            continue
        kind = {"peak": "peak", "spring": "spring"}.get(tags.get("natural"))
        if tags.get("amenity") == "toilets":
            kind = "toilets"
        if kind is None:
            continue
        name = tags.get("name")
        layers["peaks" if kind == "peak" else "facilities"].append(
            feature("Point", height.add([point])[0], osm_id=osm_id, kind=kind, name=name,
                    board_name=board_names.get(name) if kind == "peak" else None,
                    osm_ele=tags.get("ele"))
        )
    for node, degree in source.trail_graph.degree():
        if degree >= 3 and area.covers(Point(source.nodes[node])):
            layers["junctions"].append(
                feature("Point", height.add([source.nodes[node]])[0],
                        osm_id=f"node/{node}", ways=degree)
            )
    return layers


def passes(segment, point):
    """Iz nuqtaga 30 m dan yaqin kelgan har safar uchun eng yaqin indeks."""
    gaps = [osm.distance(p, point) for p in segment]
    best = []
    for i, gap in enumerate(gaps):
        if gap > 30:
            continue
        if best and all(g <= 30 for g in gaps[best[-1] : i]):
            if gap < gaps[best[-1]]:
                best[-1] = i
        else:
            best.append(i)
    return best


def track_distance(files, a, b):
    """Shu ikki nuqtadan o'tgan GPX izidagi eng qisqa masofa, metr. Tekshirish uchun."""
    return min(
        (
            osm.length(segment[min(i, j) : max(i, j) + 1])
            for file in files for segment in file.segments
            for i in passes(segment, a) for j in passes(segment, b)
        ),
        default=None,
    )


def compare(source, places, files, pairs) -> list[str]:
    rows = ["| Bo'lak | Taxta, km | OSM, km | Farq | GPX izi, km |", "| --- | ---: | ---: | ---: | ---: |"]
    for a, b, board in pairs:
        coords = courses.route(source, places, [a, b])
        if coords is None:
            rows.append(f"| {a}–{b} | {board:.2f} | ulanmadi | | |")
            continue
        km = osm.length(coords) / 1000
        track = track_distance(files, places[a].coords, places[b].coords)
        if track and track > 2000 * km:
            track = None  # iz boshqa yo'ldan aylanib o'tgan, solishtirib bo'lmaydi
        rows.append(
            f"| {a}–{b} | {board:.2f} | {km:.2f} | {(km / board - 1) * 100:+.0f}% "
            f"| {f'{track / 1000:.2f}' if track else '–'} |"
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="OSM va balandlikni qayta yuklash")
    refresh = parser.parse_args().refresh
    out = ROOT / "packages" / soyosan.SLUG
    cache = ROOT / "cache"
    area = box(*soyosan.BBOX)

    osm_data = osm.download(soyosan.BBOX, cache / f"{soyosan.SLUG}-osm.json", refresh)
    source = osm.Osm(osm_data)
    dem = elevation.download(soyosan.BBOX, cache / f"{soyosan.SLUG}-dem.tif", refresh)
    height = elevation.Elevation(dem)
    files = gpx.read_raw(ROOT / "raw", soyosan.NAME)
    good, bad = gpx.split_by_gap(files)

    layers = osm_layers(source, height, area)

    # GPX alohida qatlam: OSM bilan birlashtirilmaydi, PMTiles ichiga ham kirmaydi
    gpx_routes = [
        feature("LineString", height.add(part), file=file.name)
        for file in good for segment in file.segments for part in clipped(segment, area)
    ]
    gpx_points = [
        feature("Point", height.add([point])[0], file=file.name, name=name)
        for file in good for name, point in file.points if area.covers(Point(point))
    ]

    names = {name: point for file in good for name, point in file.points}
    places, problems = courses.locate(source, soyosan.POINTS, names)
    layers["board_points"] = [
        feature("Point", height.add([p.coords])[0], name=p.name, located_by=p.located_by,
                snap_m=p.snap_m, osm_id=f"node/{p.node}")
        for p in places.values()
    ]
    layers["courses"] = []
    course_rows = ["| Kurs | OSM, km | Ko'tarilish, m | Tushish, m | To'liq ulangan |", "| --- | ---: | ---: | ---: | --- |"]
    for level, sequence in soyosan.COURSES.items():
        legs, leg_problems = courses.build(source, places, sequence, level, soyosan.VIA)
        problems += leg_problems
        lines = []
        for leg in legs:
            if leg["connected"]:
                if lines and lines[-1][-1] == leg["coords"][0]:
                    lines[-1] += leg["coords"][1:]
                else:
                    lines.append(list(leg["coords"]))
        climbs = [height.climb(line) for line in lines]
        up, down = sum(c[0] for c in climbs), sum(c[1] for c in climbs)
        meters = sum(leg["distance_m"] or 0 for leg in legs)
        complete = all(leg["connected"] for leg in legs)
        layers["courses"].append(
            feature("MultiLineString", [height.add(line) for line in lines], difficulty=level,
                    sequence=sequence, distance_m=meters, ascent_m=up, descent_m=down,
                    complete=complete,
                    legs=[{k: v for k, v in leg.items() if k != "coords"} for leg in legs])
        )
        course_rows.append(
            f"| {level} | {meters / 1000:.2f} | {up} | {down} | {'ha' if complete else 'yo‘q'} |"
        )
    problems += [f"Taxtada bor, OSM'da yo'q: {path}" for path in soyosan.BOARD_ONLY_PATHS]

    out.mkdir(parents=True, exist_ok=True)
    outputs = {**layers, "gpx_routes": gpx_routes, "gpx_points": gpx_points}
    for name, features in outputs.items():
        credit = GPX_PAGE if name.startswith("gpx_") else OSM_CREDIT
        text = json.dumps(
            {"type": "FeatureCollection", "attribution": credit, "features": features},
            ensure_ascii=False, separators=(",", ":"),
        )
        (out / f"{name}.geojson").write_text(text + "\n", encoding="utf-8")
    tile_count = tiles.write(out / "map.pmtiles", layers, soyosan.BBOX, OSM_CREDIT, soyosan.NAME)

    file_rows = ["| Fayl | Eng katta oraliq, m | Holati |", "| --- | ---: | --- |"] + [
        f"| {f.name} | {f.max_gap:.0f} | {'ajratildi' if f in bad else 'olindi'} |" for f in files
    ]
    if not files:
        file_rows = [f"data/raw ichida {soyosan.NAME} GPX fayli topilmadi. Manba: {GPX_PAGE}"]
    peaks = {p["properties"].get("board_name") or p["properties"].get("name"): p for p in layers["peaks"]}
    missing = [name for name in soyosan.PEAKS if name not in peaks]
    peak_rows = ["| Cho'qqi | OSM, m | Copernicus, m |", "| --- | ---: | ---: |"] + [
        f"| {n} | {peaks[n]['properties'].get('osm_ele', '–')} | {peaks[n]['geometry']['coordinates'][2]:.0f} |"
        for n in soyosan.PEAKS if n in peaks
    ]
    problems += [f"Cho'qqi topilmadi: {name}" for name in missing]
    report = "\n".join([
        f"# {soyosan.NAME} paketi: tekshiruv hisoboti", "",
        "Skript yozadi, qo'lda o'zgartirmang.", "",
        "## Kurslar", "", *course_rows, "",
        "## So'ralgan masofalar", "", *compare(source, places, good, soyosan.REQUESTED), "",
        *(f"- {note}" for note in soyosan.NOTES), "",
        "## Taxtadagi qolgan masofalar", "", *compare(source, places, good, soyosan.OTHER), "",
        "## Ulanmagan yoki aniq bo'lmagan joylar", "", *(f"- {p}" for p in problems), "",
        "## GPX fayllar", "", *file_rows, "",
        "## Cho'qqilar", "", *peak_rows, "",
    ])
    (out / "report.md").write_text(report, encoding="utf-8")

    manifest = {
        "id": soyosan.SLUG,
        "name": soyosan.NAME,
        "version": soyosan.VERSION,
        "created": datetime.now(UTC).isoformat(timespec="seconds"),
        "bbox": soyosan.BBOX,
        "attribution": OSM_CREDIT,
        "sources": [
            {"id": "osm", "name": "OpenStreetMap", "license": "ODbL 1.0",
             "url": "https://www.openstreetmap.org/copyright",
             "date": osm_data["osm3s"]["timestamp_osm_base"], "attribution": OSM_CREDIT},
            {"id": "gpx", "name": "한국등산트레킹지원센터 산림청 100대명산", "license": "이용허락범위 제한 없음",
             "url": GPX_PAGE, "date": "2022-01-12", "files": [f.name for f in good]},
            {"id": "elevation", "name": "Copernicus DEM GLO-30",
             "url": elevation.tile_url(soyosan.BBOX),
             "attribution": "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 "
                            "provided under COPERNICUS by the European Union and ESA; "
                            "all rights reserved"},
        ],
        "files": [
            {"path": p.name, "bytes": p.stat().st_size,
             "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(out.iterdir()) if p.suffix in (".geojson", ".pmtiles")
        ],
        "unresolved": problems,
    }
    (out / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(report)
    print({name: len(features) for name, features in outputs.items()}, "plitka:", tile_count)
    print(f"Natija: {out}")


if __name__ == "__main__":
    main()
