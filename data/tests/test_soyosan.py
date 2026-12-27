"""Yasalgan Soyosan paketi to'g'riligi."""

import gzip
import hashlib
import json
from pathlib import Path

import mapbox_vector_tile
import pytest
from pmtiles.reader import MmapSource, Reader, all_tiles

from hiking_data import soyosan
from hiking_data.osm import length

PACKAGE = Path(__file__).resolve().parents[1] / "packages" / "soyosan"
pytestmark = pytest.mark.skipif(
    not (PACKAGE / "manifest.json").exists(), reason="avval: python -m hiking_data.build"
)


def features(name):
    return json.loads((PACKAGE / f"{name}.geojson").read_text())["features"]


def test_six_peaks():
    found = {f["properties"].get("board_name") or f["properties"].get("name") for f in features("peaks")}
    assert set(soyosan.PEAKS) <= found


def test_courses_have_no_jumps_and_use_osm_trails():
    courses = {f["properties"]["difficulty"]: f for f in features("courses")}
    assert set(courses) == {"easy", "medium", "hard"}
    for course in courses.values():
        assert course["properties"]["complete"]
        assert len(course["geometry"]["coordinates"]) == 1
        line = course["geometry"]["coordinates"][0]
        assert line[0] == line[-1]  # 일주문 dan 일주문 gacha
        assert length(line) == pytest.approx(course["properties"]["distance_m"], abs=10)
    trail = {tuple(p[:2]) for name in ("trails", "roads") for f in features(name)
             for p in f["geometry"]["coordinates"]}
    assert all(tuple(p[:2]) in trail for c in courses.values()
               for p in c["geometry"]["coordinates"][0])


def test_unlocated_point_is_not_on_map():
    assert "선녀탕" not in {f["properties"]["name"] for f in features("board_points")}


def test_manifest_matches_files():
    manifest = json.loads((PACKAGE / "manifest.json").read_text())
    assert {s["id"] for s in manifest["sources"]} == {"osm", "gpx", "elevation"}
    assert manifest["attribution"] == "© OpenStreetMap"
    for file in manifest["files"]:
        assert hashlib.sha256((PACKAGE / file["path"]).read_bytes()).hexdigest() == file["sha256"]


def test_pmtiles_opens_and_keeps_gpx_out():
    with (PACKAGE / "map.pmtiles").open("rb") as file:
        source = MmapSource(file)
        assert Reader(source).metadata()["attribution"] == "© OpenStreetMap"
        layers = set()
        for _, data in all_tiles(source):
            layers |= set(mapbox_vector_tile.decode(gzip.decompress(data)))
    assert {"trails", "courses", "peaks", "board_points"} <= layers
    assert not any(name.startswith("gpx") for name in layers)
