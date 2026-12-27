"""GeoJSON qatlamlardan vektor PMTiles."""

import gzip
from math import cos, floor, log, pi, radians, tan
from pathlib import Path

import mapbox_vector_tile
from pmtiles.tile import Compression, TileType, zxy_to_tileid
from pmtiles.writer import Writer
from shapely.geometry import box, shape
from shapely.ops import transform

MIN_ZOOM, MAX_ZOOM = 10, 15
WORLD = 2 * pi * 6378137
EXTENT = 4096


def _mercator(x, y, z=None):
    return (
        [WORLD * (lon + 180) / 360 for lon in x],
        [WORLD * (0.5 + log(tan(pi / 4 + radians(lat) / 2)) / (2 * pi)) for lat in y],
    )


def _tile(lon, lat, zoom):
    lat = radians(lat)
    n = 2**zoom
    return floor((lon + 180) / 360 * n), floor((1 - log(tan(lat) + 1 / cos(lat)) / pi) / 2 * n)


def write(path: Path, layers: dict[str, list[dict]], bbox, attribution: str, name: str) -> int:
    projected = {
        layer: [
            (
                transform(_mercator, shape(f["geometry"])),
                {k: v for k, v in f["properties"].items() if isinstance(v, (str, int, float))},
            )
            for f in features
        ]
        for layer, features in layers.items()
    }
    tiles = []
    for zoom in range(MIN_ZOOM, MAX_ZOOM + 1):
        size = WORLD / 2**zoom
        x0, y0 = _tile(bbox[0], bbox[3], zoom)
        x1, y1 = _tile(bbox[2], bbox[1], zoom)
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                bounds = (x * size, WORLD - (y + 1) * size, (x + 1) * size, WORLD - y * size)
                clip = box(*bounds).buffer(size / 64, join_style="mitre")
                content = []
                for layer, features in projected.items():
                    visible = []
                    for geometry, properties in features:
                        part = geometry.intersection(clip)
                        if zoom < MAX_ZOOM:
                            part = part.simplify(size / EXTENT * 4)
                        if not part.is_empty:
                            visible.append({"geometry": part, "properties": properties})
                    if visible:
                        content.append({"name": layer, "features": visible})
                if content:
                    data = mapbox_vector_tile.encode(
                        content, default_options={"quantize_bounds": bounds, "extents": EXTENT}
                    )
                    tiles.append((zxy_to_tileid(zoom, x, y), gzip.compress(data, mtime=0)))

    west, south, east, north = (round(v * 1e7) for v in bbox)
    fields = {
        layer: {
            key: "Number" if isinstance(value, (int, float)) else "String"
            for _, properties in features
            for key, value in properties.items()
        }
        for layer, features in projected.items()
    }
    with path.open("wb") as file:
        writer = Writer(file)
        for tile_id, data in sorted(tiles):
            writer.write_tile(tile_id, data)
        writer.finalize(
            {
                "tile_type": TileType.MVT,
                "tile_compression": Compression.GZIP,
                "min_lon_e7": west, "min_lat_e7": south, "max_lon_e7": east, "max_lat_e7": north,
                "center_zoom": 13,
                "center_lon_e7": (west + east) // 2,
                "center_lat_e7": (south + north) // 2,
            },
            {
                "name": name,
                "attribution": attribution,
                "vector_layers": [
                    {"id": layer, "fields": fields[layer], "minzoom": MIN_ZOOM, "maxzoom": MAX_ZOOM}
                    for layer in layers
                ],
            },
        )
    return len(tiles)
