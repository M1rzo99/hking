"""Davlat GPX fayllari. Balandlik va vaqt olinmaydi."""

import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import gpxpy

from .osm import distance

MAX_GAP_M = 100


@dataclass
class GpxFile:
    name: str
    segments: list = field(default_factory=list)
    points: list = field(default_factory=list)  # (nom, (lon, lat))

    @property
    def max_gap(self) -> float:
        """Ketma-ket ikki nuqta orasidagi eng katta masofa, segmentlar orasi ham kiradi."""
        coords = [p for segment in self.segments for p in segment]
        return max((distance(a, b) for a, b in zip(coords, coords[1:])), default=0)


def parse(name: str, text: str) -> GpxFile:
    gpx = gpxpy.parse(text)
    return GpxFile(
        name,
        [
            [(p.longitude, p.latitude) for p in segment.points]
            for track in gpx.tracks
            for segment in track.segments
            if segment.points
        ],
        [((w.name or "").strip(), (w.longitude, w.latitude)) for w in gpx.waypoints],
    )


def _zip_name(info: zipfile.ZipInfo) -> str:
    # UTF-8 belgisi yo'q zip: koreyscha nomlar CP949 da yozilgan
    if info.flag_bits & 0x800:
        return info.filename
    return info.filename.encode("cp437").decode("cp949", "replace")


def read_raw(raw: Path, mountain: str) -> list[GpxFile]:
    """data/raw dagi .gpx va .zip ichidan nomida tog' nomi bor fayllar."""
    files = [
        parse(path.name, path.read_text(encoding="utf-8-sig"))
        for path in sorted(raw.rglob("*.gpx"))
        if mountain in str(path.relative_to(raw))
    ]
    for archive in sorted(raw.rglob("*.zip")):
        with zipfile.ZipFile(archive) as content:
            for info in content.infolist():
                name = _zip_name(info)
                if name.lower().endswith(".gpx") and f"/{mountain}/" in f"/{name}":
                    text = content.read(info).decode("utf-8-sig")
                    files.append(parse(Path(name).name, text))
    return files


def split_by_gap(files: list[GpxFile]) -> tuple[list[GpxFile], list[GpxFile]]:
    good = [f for f in files if f.max_gap <= MAX_GAP_M]
    return good, [f for f in files if f.max_gap > MAX_GAP_M]
