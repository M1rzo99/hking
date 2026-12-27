"""Xaritani internetsiz ochish uchun fayllar: uv run python -m hiking_data.mobile_assets

Shrift (SDF glyph), belgilar (sprite) va PMTiles mobile/assets/map ichiga yoziladi.
Shriftga faqat paketdagi nomlarda uchraydigan harflar kiradi, shuning uchun paket
o'zgarsa bu skript qayta ishga tushiriladi.
"""

import hashlib
import json
import shutil
from pathlib import Path

import freetype
import numpy as np
import rasterio
from rasterio.features import rasterize
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
MOBILE = ROOT.parent / "mobile"
OUT = MOBILE / "assets" / "map"
PACKAGE = ROOT / "packages" / "soyosan"
FONT_FILE = ROOT / "fonts" / "IBMPlexSansKR-SemiBold.ttf"
FONT = "IBMPlexSansKR-SemiBold"

SIZE, BORDER, SPREAD = 24, 3, 8


def varint(value: int) -> bytes:
    out = bytearray()
    while value > 0x7F:
        out.append(value & 0x7F | 0x80)
        value >>= 7
    out.append(value)
    return bytes(out)


def number(field: int, value: int) -> bytes:
    return varint(field << 3) + varint(value)


def signed(field: int, value: int) -> bytes:
    return number(field, value * 2 if value >= 0 else -value * 2 - 1)


def data(field: int, value: bytes) -> bytes:
    return varint(field << 3 | 2) + varint(len(value)) + value


def glyph(face, char: str) -> bytes:
    """MapLibre glyph: 24 px SDF, 3 px hoshiya, harf cheti 191 qiymatda."""
    face.load_char(char, freetype.FT_LOAD_NO_HINTING | freetype.FT_LOAD_NO_BITMAP)
    slot = face.glyph
    fields = number(1, ord(char))
    advance = round(slot.linearHoriAdvance / 65536)
    if not slot.outline.points:
        return fields + number(3, 0) + number(4, 0) + signed(5, 0) + signed(6, 0) + number(7, advance)
    slot.render(freetype.FT_RENDER_MODE_SDF)
    bitmap = slot.bitmap
    grid = np.array(bitmap.buffer, dtype=float).reshape(bitmap.rows, bitmap.pitch)[:, : bitmap.width]
    # FreeType: chet 128, 8 px oraliq. MapLibre: chet 191.25, 8 px = 255.
    sdf = np.clip(191.25 + (grid - 128) / 128 * 255, 0, 255).round().astype(np.uint8)
    cut = SPREAD - BORDER
    sdf = sdf[cut:-cut, cut:-cut]
    height, width = sdf.shape
    top = slot.bitmap_top - cut - BORDER - round(face.size.ascender / 64)
    return (
        fields + data(2, sdf.tobytes()) + number(3, width - 2 * BORDER)
        + number(4, height - 2 * BORDER) + signed(5, slot.bitmap_left + cut + BORDER)
        + signed(6, top) + number(7, advance)
    )


def map_text() -> set[str]:
    """Xaritada chiqadigan hamma harflar (GPX qatlami xaritaga kirmaydi)."""
    chars = {chr(c) for c in range(0x20, 0x7F)}
    for path in PACKAGE.glob("*.geojson"):
        if not path.name.startswith("gpx_"):
            for feature in json.loads(path.read_text())["features"]:
                for key in ("name", "board_name"):
                    chars |= set(feature["properties"].get(key) or "")
    return chars


def write_glyphs(folder: Path) -> None:
    face = freetype.Face(str(FONT_FILE))
    face.set_pixel_sizes(0, SIZE)
    ranges = {}
    for char in sorted(map_text()):
        if not face.get_char_index(char):
            raise SystemExit(f"Shriftda bu harf yo'q: {char!r}")
        ranges.setdefault(ord(char) // 256 * 256, []).append(char)
    folder.mkdir(parents=True)
    for start, chars in ranges.items():
        name = f"{start}-{start + 255}"
        stack = data(1, FONT.encode()) + data(2, name.encode())
        stack += b"".join(data(3, glyph(face, char)) for char in chars)
        (folder / f"{name}.pbf").write_bytes(data(1, stack))


def icons() -> dict:
    """O'zimiz chizgan belgilar: 32 x 32 maydon, (shakl, rang) qatlamlari."""
    dark, green, yellow, blue, white = "#1B1716", "#7CC66B", "#F6A62A", "#1F6FD0", "#FFFFFF"
    mountain = unary_union([
        Polygon([(2, 27), (12, 8), (22, 27)]), Polygon([(12, 27), (21, 13), (30, 27)])
    ])
    drop = unary_union([Point(16, 19).buffer(5), Polygon([(16, 7), (11.6, 16.6), (20.4, 16.6)])])
    tile = box(5, 5, 27, 27).buffer(3)
    return {
        "peak": [(mountain.buffer(1.8), dark), (mountain, green)],
        "point": [(Point(16, 16).buffer(11), dark), (Point(16, 16).buffer(8.5), yellow)],
        "spring": [(tile.buffer(1.5), dark), (tile, blue), (drop, white)],
    }


def write_sprite(folder: Path) -> None:
    cell, fine = 32, 8
    for ratio in (1, 2):
        images, index = [], {}
        for i, (name, shapes) in enumerate(icons().items()):
            size = cell * ratio
            rgba = np.zeros((4, size, size))
            for shape, color in shapes:
                scale = ratio * fine
                mask = rasterize(
                    [shape], out_shape=(size * fine, size * fine),
                    transform=rasterio.Affine(1 / scale, 0, 0, 0, 1 / scale, 0),
                )
                cover = mask.reshape(size, fine, size, fine).mean(axis=(1, 3))
                rgb = [int(color[j : j + 2], 16) / 255 for j in (1, 3, 5)]
                alpha = cover + rgba[3] * (1 - cover)
                for band in range(3):
                    mixed = rgb[band] * cover + rgba[band] * rgba[3] * (1 - cover)
                    rgba[band] = np.divide(mixed, alpha, out=np.zeros_like(mixed), where=alpha > 0)
                rgba[3] = alpha
            images.append((rgba * 255).round().astype(np.uint8))
            index[name] = {"x": i * size, "y": 0, "width": size, "height": size, "pixelRatio": ratio}
        sheet = np.concatenate(images, axis=2)
        suffix = "" if ratio == 1 else "@2x"
        with rasterio.open(
            folder / f"sprite{suffix}.png", "w", driver="PNG", count=4, dtype="uint8",
            height=sheet.shape[1], width=sheet.shape[2],
        ) as target:
            target.write(sheet)
        (folder / f"sprite{suffix}.json").write_text(json.dumps(index))
        (folder / f"sprite{suffix}.png.aux.xml").unlink(missing_ok=True)


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    write_glyphs(OUT / "glyphs" / FONT)
    write_sprite(OUT)
    shutil.copyfile(PACKAGE / "map.pmtiles", OUT / "map.pmtiles")

    # Metro .png va .json ni o'zicha o'qiydi (@2x ham), shuning uchun kengaytma .bin
    lines, digest = [], hashlib.sha256()
    for path in sorted(p for p in OUT.rglob("*") if p.is_file()):
        target = path.relative_to(OUT).as_posix()
        digest.update(target.encode() + path.read_bytes())
        if path.name.startswith("sprite"):
            path = path.rename(OUT / (path.name.replace("@", "-").replace(".", "-") + ".bin"))
        lines.append(f"  '{target}': require('../../assets/map/{path.relative_to(OUT).as_posix()}'),")
    index = MOBILE / "src" / "map" / "files.ts"
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text(
        "// Skript yozadi: data/hiking_data/mobile_assets.py\n"
        f"export const mapVersion = '{digest.hexdigest()[:16]}';\n\n"
        "export const mapFiles: Record<string, number> = {\n" + "\n".join(lines) + "\n};\n"
    )
    total = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"{len(lines)} fayl, {total / 1024:.0f} KB: {OUT}")


if __name__ == "__main__":
    main()
