"""Muhit testi: kutubxonalar o'rnatilgan va birga ishlaydi."""

import geopandas as gpd
import gpxpy
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import Point

import hiking_data  # noqa: F401

GPX = """<gpx version="1.1" creator="test" xmlns="http://www.topografix.com/GPX/1/1">
<trk><trkseg><trkpt lat="37.95" lon="127.08"/></trkseg></trk></gpx>"""


def test_gpx_point_reads_elevation_from_raster(tmp_path):
    gpx_point = gpxpy.parse(GPX).tracks[0].segments[0].points[0]
    points = gpd.GeoSeries(
        [Point(gpx_point.longitude, gpx_point.latitude)], crs="EPSG:4326"
    )

    path = tmp_path / "dem.tif"
    with rasterio.open(
        path, "w", driver="GTiff", width=10, height=10, count=1,
        dtype="float32", crs="EPSG:4326",
        transform=from_origin(127.0, 38.0, 0.02, 0.02),
    ) as dem:
        dem.write(np.full((1, 10, 10), 500, dtype="float32"))

    with rasterio.open(path) as dem:
        assert points.crs == dem.crs
        elevation = next(dem.sample([(points.x[0], points.y[0])]))[0]
    assert elevation == 500
