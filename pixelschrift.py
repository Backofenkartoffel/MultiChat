"""Erzeugt web/pixel.ttf, die Schrift des Pixel-Designs. Eigene Zeichnung, ohne fremde Vorlage und ohne Zusatzpakete.

Ein Zeichen besteht aus Zeilen mit je fuenf Punkten. Jede Zeile ist eine Ziffer zur Basis 32 (0-9, a-v), "h" ist also #...#.
Die ersten sieben Zeilen stehen auf der Grundlinie, weitere darunter. "^": beginnt zwei Zeilen hoeher.
"""
import struct
from pathlib import Path

GLYPHS = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "ehhvhhh uhhuhhu ehggghe uhhhhhu vgguggv vgguggg ehgnhhf hhhvhhh e44444e 72222ic hikokih ggggggv hrllhhh hhpljhh "
                  "ehhhhhe uhhuggg ehhhlid uhhukih fgge11u v444444 hhhhhhe hhhhha4 hhhllla hha4ahh hhha444 v1248gv".split()))
GLYPHS |= dict(zip("0123456789", "ehjlphe 4c4444e eh1248v v2421he 26aiv22 vgu11he 68guhhe v124888 ehhehhe ehhf12c".split()))
GLYPHS |= dict(zip("abcdefghijklmnopqrstuvwxyz", "00e1fhf ggmphhu 00egghe 11djhhf 00ehvge 698s888 00fhhhf1e ggmphhh 40c444e 2062222ic ggikoki c44444e 00qllhh 00mphhh "
                   "00ehhhe 00uhhhugg 00fhhhf11 00mpggg 00fge1u 88s8896 00hhhjd 00hhha4 00hhlla 00ha4ah 00hhhhf1e 00v248v".split()))
GLYPHS |= dict(zip("!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~", "4444404 aa00000 aavavaa 4fke5u4 op248j3 cik8lid 4400000 2488842 8422248 04lel40 044v440 00000c48 000v000 00000cc "
                   "01248g0 0cc0cc0 0cc0c48 248g842 00v0v00 8421248 eh12404 eh1dlle e88888e 0g84210 e22222e 4ah0000 0000000v 8420000 2448442 4444444 8442448 0008l20".split()))
GLYPHS |= dict(zip("ÄÖÜäöüßéèêáàâóòôíúùûñç€…–—„“”‚‘’•·×°↑↓→←", "^a0ehhvhhh ^a0ehhhhhe ^a0hhhhhhe a0e1fhf a0ehhhe a0hhhjd ehikihm 24ehvge 84ehvge 4aehvge 24e1fhf 84e1fhf 4ae1fhf 24ehhhe 84ehhhe 4aehhhe "
                   "24c444e 24hhhjd 84hhhjd 4ahhhjd dmmphhh 00egghe48 78u8u87 000000l 000v000 000v000 0000099i 9ii0000 99i0000 00000448 2440000 4480000 00eee00 0004000 00a4a00 4a40000 "
                   "4el4444 4444le4 042v240 048v840".split()))
EM, DOT, TOP, BOTTOM = 1000, 100, 900, -200  # zehn Punkte sind ein Geviert


def outline(code):
    """Rechtecke (links, unten, rechts, oben) in Punkten und die Breite des Zeichens."""
    first = 6 + 2 * code.startswith("^")
    rows = [int(c, 32) for c in code.lstrip("^")]
    used = [x for x in range(5) if any(r >> (4 - x) & 1 for r in rows)]
    left, boxes = min(used, default=0), []
    for i, r in enumerate(rows):
        x = 0
        while x < 5:
            if r >> (4 - x) & 1:
                end = x
                while end < 5 and r >> (4 - end) & 1:
                    end += 1
                boxes.append((x - left, first - i, end - left, first - i + 1))
                x = end
            x += 1
    return boxes, (max(used) - left + 2 if used else 4)


def glyph(boxes):
    if not boxes:
        return b""
    points = [p for a, b, c, d in boxes for p in ((a, b), (a, d), (c, d), (c, b))]
    xs, ys = [x * DOT for x, _ in points], [y * DOT for _, y in points]
    out = struct.pack(">hhhhh", len(boxes), min(xs), min(ys), max(xs), max(ys))
    out += b"".join(struct.pack(">H", 4 * i + 3) for i in range(len(boxes))) + struct.pack(">H", 0) + b"\x01" * len(points)
    for values in (xs, ys):
        last = 0
        for v in values:
            out += struct.pack(">h", v - last)
            last = v
    return out + b"\0" * (-len(out) % 4)


def build():
    chars = sorted(GLYPHS | {" ": "0"})
    shapes = [([(0, 0, 4, 7)], 5)] + [outline(GLYPHS.get(c, "0")) for c in chars]
    data = [glyph(b) for b, _ in shapes]
    count, offsets = len(shapes), [0]
    for d in data:
        offsets.append(offsets[-1] + len(d))
    segments = [(ord(c), i + 1) for i, c in enumerate(chars)] + [(0xFFFF, 0)]
    n = len(segments)
    half = 1
    while half * 2 <= n:
        half *= 2
    u16 = lambda *v: struct.pack(f">{len(v)}H", *(x & 0xFFFF for x in v))
    sub = u16(n * 2, half * 2, half.bit_length() - 1, 2 * n - half * 2) + u16(*(c for c, _ in segments)) + u16(0) + u16(*(c for c, _ in segments))
    sub += u16(*((g - c if c != 0xFFFF else 1) for c, g in segments)) + u16(*([0] * n))
    names = {1: "MultiChat Pixel", 2: "Regular", 3: "MultiChat Pixel 1.0", 4: "MultiChat Pixel", 5: "Version 1.0", 6: "MultiChatPixel"}
    strings, records = b"", b""
    for k, text in names.items():
        raw = text.encode("utf-16-be")
        records += u16(3, 1, 0x409, k, len(raw), len(strings))
        strings += raw
    widest = max(w for _, w in shapes) * DOT
    tables = {
        "OS/2": struct.pack(">HhHHHhhhhhhhhhhh10s4L4sHHHhhhHH2LhhHHH", 4, 500, 400, 5, 0, 600, 600, 0, 0, 600, 600, 0, 300, 50, 300, 0, bytes(10), 3, 0, 0, 0, b"MLTC", 0x40,
                            ord(chars[0]), ord(chars[-1]), TOP, BOTTOM, 0, TOP, -BOTTOM, 1, 0, 500, 700, 0, 32, 1),
        "cmap": u16(0, 1, 3, 1) + struct.pack(">L", 12) + u16(4, len(sub) + 6, 0) + sub,
        "glyf": b"".join(data),
        "head": struct.pack(">LLLLHHQQhhhhHHhhh", 0x10000, 0x10000, 0, 0x5F0F3CF5, 3, EM, 0, 0, 0, BOTTOM, widest, TOP, 0, 7, 2, 1, 0),
        "hhea": struct.pack(">LhhhHhhhhhhhhhhhH", 0x10000, TOP, BOTTOM, 0, widest, 0, 0, widest, 1, 0, 0, 0, 0, 0, 0, 0, count),
        "hmtx": b"".join(struct.pack(">Hh", w * DOT, 0) for _, w in shapes),
        "loca": struct.pack(f">{count + 1}L", *offsets),
        "maxp": struct.pack(">LHHHHHHHHHHHHHH", 0x10000, count, max(4 * len(b) for b, _ in shapes), max(len(b) for b, _ in shapes), 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0),
        "name": u16(0, len(names), 6 + len(records)) + records + strings,
        "post": struct.pack(">LLhhLLLLL", 0x30000, 0, -100, 50, 0, 0, 0, 0, 0),
    }
    pad = lambda b: b + b"\0" * (-len(b) % 4)
    total = lambda b: sum(struct.unpack(f">{len(pad(b)) // 4}L", pad(b))) & 0xFFFFFFFF
    power = 2 ** (len(tables).bit_length() - 1)
    head = struct.pack(">LHHHH", 0x10000, len(tables), power * 16, len(tables).bit_length() - 1, len(tables) * 16 - power * 16)
    at, body = len(head) + 16 * len(tables), b""
    for tag, raw in sorted(tables.items()):
        head += struct.pack(">4sLLL", tag.encode(), total(raw), at + len(body), len(raw))
        body += pad(raw)
    font = bytearray(head + body)
    where = next(struct.unpack(">L", head[i + 8:i + 12])[0] for i in range(12, len(head), 16) if head[i:i + 4] == b"head")
    font[where + 8:where + 12] = struct.pack(">L", (0xB1B0AFBA - total(bytes(font))) & 0xFFFFFFFF)
    return bytes(font)


if __name__ == "__main__":
    out = Path(__file__).with_name("web") / "pixel.ttf"
    out.write_bytes(build())
    print(out.name, out.stat().st_size, "Bytes,", len(GLYPHS), "Zeichen")
