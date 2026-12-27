"""Taxtadagi nuqtalarni OSM tarmog'iga ulash. Ulanmagan bo'lak chizilmaydi."""

from dataclasses import dataclass

import networkx as nx

from .osm import Osm, length

MAX_SNAP_M = 30


@dataclass
class Place:
    name: str
    node: int
    coords: tuple
    located_by: str
    snap_m: float


def locate(osm: Osm, points: dict, gpx_points: dict) -> tuple[dict, list[str]]:
    places, problems = {}, []
    for name, source in points.items():
        if source is None:
            problems.append(f"{name}: OSM'da ham, GPX'da ham yo'q")
            continue
        kind, *value = source
        if kind == "osm":
            target = osm.find(value[0])
        elif kind == "gpx":
            target = gpx_points.get(value[0])
        else:
            target = (value[1], value[0])
        if target is None:
            problems.append(f"{name}: '{value[0]}' {kind} manbasida topilmadi")
            continue
        node, snap = osm.nearest(target)
        if snap > MAX_SNAP_M:
            problems.append(f"{name}: eng yaqin yo'lgacha {snap:.0f} m, ulanmadi")
            continue
        places[name] = Place(name, node, osm.nodes[node], kind, round(snap, 1))
    return places, problems


def route(osm: Osm, places: dict, names: list[str]):
    """Nuqtalar orqali eng qisqa yo'l koordinatalari yoki ulanmasa None."""
    if any(name not in places for name in names):
        return None
    nodes = [places[names[0]].node]
    for a, b in zip(names, names[1:]):
        try:
            part = nx.shortest_path(osm.graph, places[a].node, places[b].node, weight="length")
        except nx.NetworkXNoPath:
            return None
        nodes += part[1:]
    return [osm.nodes[n] for n in nodes]


def build(osm: Osm, places: dict, sequence: list[str], course: str, via: dict):
    """Kurs bo'laklari. O'rni noma'lum nuqta faqat VIA da yo'li yozilgan bo'lsa o'tiladi."""
    legs, problems = [], []
    i = 0
    while i < len(sequence) - 1:
        start, end, skipped = sequence[i], sequence[i + 1], []
        i += 1
        if end not in places and i < len(sequence) - 1 and (course, start, sequence[i + 1]) in via:
            skipped, end = [end], sequence[i + 1]
            i += 1
        between = via.get((course, start, end), []) if skipped else []
        coords = route(osm, places, [start, *between, end])
        label = "–".join([start, *skipped, end])
        if coords is None:
            problems.append(f"{course}: {label} ulanmadi, chizilmadi")
        elif skipped:
            problems.append(
                f"{course}: {label} chizildi ({', '.join(between)} orqali), "
                f"lekin {skipped[0]} nuqtasining aniq o'rni noma'lum"
            )
        legs.append(
            {
                "from": start,
                "to": end,
                "connected": coords is not None,
                "unlocated": skipped,
                "distance_m": round(length(coords)) if coords else None,
                "coords": coords,
            }
        )
    return legs, problems
