"""OpenStreetMap: yuklash, yo'l tarmog'i va nuqtalar."""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import networkx as nx
from pyproj import Geod

OVERPASS = "https://overpass-api.de/api/interpreter"
TRAILS = {"path", "footway", "steps", "track"}
GEOD = Geod(ellps="WGS84")


def distance(a, b) -> float:
    """Ikki (lon, lat) nuqta orasi, metr."""
    return GEOD.inv(a[0], a[1], b[0], b[1])[2]


def length(coords) -> float:
    return sum(distance(a, b) for a, b in zip(coords, coords[1:]))


def download(bbox, cache: Path, refresh=False) -> dict:
    if cache.exists() and not refresh:
        return json.loads(cache.read_text())
    west, south, east, north = bbox
    area = f"({south},{west},{north},{east})"
    query = f"""[out:json][timeout:60];
(way["highway"]{area}; way["waterway"~"^(river|stream)$"]{area};
nwr["name"]["natural"~"^(peak|spring|rock)$"]{area}; node["natural"~"^(peak|spring)$"]{area};
nwr["amenity"~"^(toilets|place_of_worship)$"]{area}; node["information"="guidepost"]{area};);
out body; >; out skel qt;"""
    request = urllib.request.Request(
        OVERPASS,
        urllib.parse.urlencode({"data": query}).encode(),
        {"User-Agent": "trail-package-builder/0.1"},
    )
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                data = json.load(response)
            # Overpass xatoni 200 javob ichida ham qaytaradi
            if data.get("remark") or not data["elements"]:
                raise ValueError(data.get("remark", "bo'sh javob"))
            cache.parent.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(data, ensure_ascii=False))
            return data
        except (urllib.error.URLError, TimeoutError, ValueError) as error:
            last = error
            if attempt < 2:
                time.sleep(5 * (attempt + 1))
    raise SystemExit(f"OpenStreetMap ma'lumoti yuklanmadi: {last}. Keyinroq qayta urinib ko'ring.")


class Osm:
    def __init__(self, data: dict):
        self.nodes = {
            e["id"]: (e["lon"], e["lat"]) for e in data["elements"] if e["type"] == "node"
        }
        self.ways = [e for e in data["elements"] if e["type"] == "way" and e.get("tags")]
        self.tagged_nodes = [e for e in data["elements"] if e["type"] == "node" and e.get("tags")]
        self.trail_graph = self._graph(TRAILS)
        # Ibodatxona yo'li OSM'da "service": piyoda ham shu yerdan yuriladi
        self.graph = self._graph(TRAILS | {"service"})

    def _graph(self, kinds) -> nx.Graph:
        graph = nx.Graph()
        for way in self.ways:
            if way["tags"].get("highway") in kinds:
                for a, b in zip(way["nodes"], way["nodes"][1:]):
                    graph.add_edge(a, b, length=distance(self.nodes[a], self.nodes[b]))
        return graph

    def line(self, way):
        return [self.nodes[n] for n in way["nodes"]]

    def places(self):
        """(teglar, (lon, lat), osm id). Bino bo'lsa, burchaklari o'rtachasi."""
        for node in self.tagged_nodes:
            yield node["tags"], self.nodes[node["id"]], f"node/{node['id']}"
        for way in self.ways:
            if "highway" in way["tags"] or "waterway" in way["tags"]:
                continue
            points = [self.nodes[n] for n in dict.fromkeys(way["nodes"])]
            center = tuple(sum(p[i] for p in points) / len(points) for i in (0, 1))
            yield way["tags"], center, f"way/{way['id']}"

    def find(self, name):
        return next((point for tags, point, _ in self.places() if tags.get("name") == name), None)

    def nearest(self, point):
        node = min(self.graph, key=lambda n: distance(self.nodes[n], point))
        return node, distance(self.nodes[node], point)
