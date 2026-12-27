"""Paket mantiqi: internetsiz, kichik sun'iy ma'lumot bilan."""

import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin

from hiking_data import courses, gpx, osm
from hiking_data.elevation import Elevation


def track(*lats, ele=9999):
    points = "".join(f'<trkpt lat="{lat}" lon="127.08"><ele>{ele}</ele></trkpt>' for lat in lats)
    return (
        '<gpx version="1.1" creator="t" xmlns="http://www.topografix.com/GPX/1/1">'
        f"<trk><trkseg>{points}</trkseg></trk></gpx>"
    )


@pytest.fixture
def network():
    """1-2-3 ulangan yo'l, 4-5 undan ajralgan, 6-7 avtomobil yo'li."""
    lats = {1: 37.940, 2: 37.941, 3: 37.942, 4: 37.945, 5: 37.946, 6: 37.950, 7: 37.951}
    ways = [([1, 2, 3], "path"), ([4, 5], "steps"), ([6, 7], "primary")]
    return osm.Osm({"elements": [
        *({"type": "node", "id": i, "lat": lat, "lon": 127.08} for i, lat in lats.items()),
        *({"type": "way", "id": i, "nodes": nodes, "tags": {"highway": kind}}
          for i, (nodes, kind) in enumerate(ways)),
    ]})


def test_gpx_with_gap_over_100m_is_set_aside():
    good, bad = gpx.split_by_gap(
        [gpx.parse("yaxshi", track(37.9400, 37.9405)), gpx.parse("uzuq", track(37.940, 37.942))]
    )
    assert [f.name for f in good] == ["yaxshi"]
    assert [f.name for f in bad] == ["uzuq"]


def test_gpx_gap_between_segments_counts():
    text = track(37.940, 37.942).replace('<trkpt lat="37.942"', '</trkseg><trkseg><trkpt lat="37.942"')
    assert gpx.parse("a", text).max_gap > 100


def test_elevation_is_from_raster_not_gpx(tmp_path):
    path = tmp_path / "dem.tif"
    with rasterio.open(
        path, "w", driver="GTiff", width=10, height=10, count=1, dtype="float32",
        crs="EPSG:4326", transform=from_origin(127.0, 38.0, 0.02, 0.02),
    ) as dem:
        dem.write(np.tile(np.arange(10, dtype="float32") * 100, (10, 1))[None])
    height = Elevation(path)
    line = gpx.parse("a", track(37.9400, 37.9405, ele=9999)).segments[0]
    # lon 127.08: 3- va 4-ustun o'rtasi, 300 va 400 orasi
    assert [p[2] for p in height.add(line)] == [350, 350]
    assert height.climb([(127.03, 37.94), (127.09, 37.94), (127.03, 37.94)]) == (300, 300)


def test_far_or_missing_point_is_reported_not_snapped(network):
    places, problems = courses.locate(
        network, {"yaqin": ("junction", 37.9400, 127.0801), "uzoq": ("junction", 37.9435, 127.08),
                  "yo'q": None}, {},
    )
    assert list(places) == ["yaqin"]
    assert len(problems) == 2


def test_disconnected_leg_is_not_drawn(network):
    points = {"a": ("junction", 37.940, 127.08), "b": ("junction", 37.942, 127.08),
              "c": ("junction", 37.945, 127.08)}
    places, _ = courses.locate(network, points, {})
    legs, problems = courses.build(network, places, ["a", "b", "c"], "easy", {})
    assert [leg["connected"] for leg in legs] == [True, False]
    assert legs[0]["distance_m"] == pytest.approx(222, abs=1)
    assert legs[1]["coords"] is None
    assert "b–c" in problems[0]


def test_unlocated_point_without_known_path_is_not_drawn(network):
    points = {"a": ("junction", 37.940, 127.08), "b": None, "c": ("junction", 37.942, 127.08)}
    places, _ = courses.locate(network, points, {})
    legs, _ = courses.build(network, places, ["a", "b", "c"], "easy", {})
    assert not any(leg["connected"] for leg in legs)
