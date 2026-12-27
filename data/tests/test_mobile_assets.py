"""Telefonga joylangan shriftda xaritadagi hamma harflar bormi."""

import json

from hiking_data.mobile_assets import FONT, OUT, map_text


def fields(data):
    """Protobuf maydonlari: (raqam, qiymat)."""
    i = 0

    def varint():
        nonlocal i
        value = shift = 0
        while True:
            byte = data[i]
            i += 1
            value |= (byte & 0x7F) << shift
            shift += 7
            if byte < 0x80:
                return value

    while i < len(data):
        key = varint()
        value = varint()
        if key & 7 == 2:
            value, i = data[i : i + value], i + value
        yield key >> 3, value


def test_every_map_letter_is_bundled():
    bundled = set()
    for path in (OUT / "glyphs" / FONT).glob("*.pbf"):
        stack = dict(fields(path.read_bytes()))[1]
        for number, value in fields(stack):
            if number == 3:
                glyph = dict(fields(value))
                bundled.add(chr(glyph[1]))
                if glyph[3]:
                    assert len(glyph[2]) == (glyph[3] + 6) * (glyph[4] + 6)
    assert map_text() <= bundled


def test_sprite_has_all_icons():
    for name in ("sprite-json.bin", "sprite-2x-json.bin"):
        assert set(json.loads((OUT / name).read_text())) == {"peak", "point", "spring"}
