"""A focused Shiba barista pouring latte art, drawn with stdlib only.

The grader's Python has no PIL, so this renders a 1024x1024 PNG
with a tiny scanline painter (rects, ellipses, polygons, thick
lines) plus a zlib/struct PNG encoder. Everything is drawn at
twice size and box-downsampled, which anti-aliases the edges.
The scene is one clear moment: ears up, eyes down on the cup,
pitcher tilted, a white stream landing in a heart of latte art.
"""
import math
import os
import struct
import zlib
from pathlib import Path

SS = 2                      # supersample factor
W = H = 1024
CW, CH = W * SS, H * SS
canvas = bytearray(CW * CH * 3)


def paint(x0, x1, y, rgb):
    """Fill one scanline span, clipped to the canvas."""
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0))
    x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    row = (y * CW + x0) * 3
    canvas[row:row + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    for yy in range(int(y * SS), int((y + h) * SS)):
        paint(x * SS, (x + w) * SS, yy, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        paint((cx - half) * SS, (cx + half) * SS, yy, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            paint(nodes[i] * SS, nodes[i + 1] * SS, yy, rgb)


def thick_line(points, width, rgb):
    """A polyline stamped with circles, so joins stay round."""
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                    width / 2, width / 2, rgb)


def ring(cx, cy, rx, ry, width, rgb):
    steps = 90
    pts = [(cx + rx * math.cos(2 * math.pi * i / steps),
            cy + ry * math.sin(2 * math.pi * i / steps))
           for i in range(steps + 1)]
    thick_line(pts, width, rgb)


# Palette
CREAM = (246, 231, 205)
WALL = (238, 214, 178)
TEAL = (43, 105, 100)
TEAL_DARK = (31, 79, 76)
WOOD = (146, 96, 58)
WOOD_DARK = (112, 70, 40)
ORANGE = (216, 138, 61)
ORANGE_DARK = (188, 110, 42)
DOG_CREAM = (252, 240, 218)
INK = (58, 40, 30)
PINK = (244, 172, 160)
RED = (190, 62, 52)
STEEL = (176, 184, 190)
STEEL_DARK = (128, 138, 146)
WHITE = (255, 252, 246)
COFFEE = (122, 74, 42)
MILK = (253, 244, 224)
GREEN = (74, 128, 84)


def scene():
    # Cafe wall, wainscot and counter.
    rect(0, 0, W, H, WALL)
    rect(0, 640, W, 384, TEAL)
    rect(0, 632, W, 12, TEAL_DARK)
    rect(0, 812, W, 212, WOOD)
    rect(0, 812, W, 18, WOOD_DARK)
    for x in range(60, W, 150):
        rect(x, 852, 6, 172, WOOD_DARK)

    # Menu board with chalk lines and a chalk cup.
    rect(56, 64, 300, 250, TEAL_DARK)
    rect(70, 78, 272, 222, (38, 62, 58))
    for i, wdt in enumerate((180, 230, 150, 210)):
        rect(96, 118 + i * 44, wdt, 10, (226, 232, 220))
    ring(292, 118, 26, 14, 6, (226, 232, 220))
    thick_line([(268, 118), (274, 148), (310, 148), (316, 118)], 6,
               (226, 232, 220))

    # Pendant lamps.
    for cx in (520, 800):
        rect(cx - 3, 0, 6, 96, INK)
        polygon([(cx - 52, 150), (cx + 52, 150), (cx + 24, 94),
                 (cx - 24, 94)], RED)
        ellipse(cx, 158, 26, 12, (255, 214, 120))

    # Shelf with cups, top right.
    rect(700, 300, 280, 12, WOOD_DARK)
    for i, col in enumerate((WHITE, RED, TEAL, WHITE)):
        x = 724 + i * 66
        rect(x, 258, 44, 42, col)
        ring(x + 50, 279, 10, 12, 6, col)

    # Plant on the counter, far right.
    polygon([(928, 812), (1004, 812), (990, 742), (942, 742)], RED)
    for ang, ln in ((-0.9, 92), (-0.45, 118), (0.0, 128), (0.45, 112),
                    (0.9, 88)):
        tip = (966 + ln * math.sin(ang), 742 - ln * math.cos(ang))
        thick_line([(966, 748), tip], 13, GREEN)
        ellipse(tip[0], tip[1], 17, 24, GREEN)

    # ---- The Shiba -------------------------------------------------
    # Ears first, so the head overlaps their bases.
    polygon([(258, 330), (300, 150), (408, 262)], ORANGE)
    polygon([(602, 330), (560, 150), (452, 262)], ORANGE)
    polygon([(292, 300), (312, 198), (376, 262)], PINK)
    polygon([(568, 300), (548, 198), (484, 262)], PINK)
    # Head and cream cheeks.
    ellipse(430, 442, 236, 212, ORANGE)
    ellipse(430, 540, 168, 118, DOG_CREAM)
    ellipse(300, 512, 74, 62, DOG_CREAM)
    ellipse(560, 512, 74, 62, DOG_CREAM)
    # Forehead tuft and cap (barista uniform).
    polygon([(392, 252), (430, 196), (468, 252)], ORANGE_DARK)
    polygon([(300, 300), (560, 300), (512, 222), (348, 222)], TEAL)
    rect(288, 292, 284, 26, TEAL_DARK)
    ellipse(430, 262, 30, 20, DOG_CREAM)          # paw-print badge
    for dx, dy in ((-34, -16), (-12, -26), (12, -26), (34, -16)):
        ellipse(430 + dx, 262 + dy, 9, 12, DOG_CREAM)
    # Focused face: brows angled down, eyes dropped to the cup.
    thick_line([(316, 420), (384, 442)], 15, ORANGE_DARK)
    thick_line([(544, 420), (476, 442)], 15, ORANGE_DARK)
    ellipse(374, 492, 25, 30, INK)                # gaze down-right,
    ellipse(522, 492, 25, 30, INK)                # toward the pour
    ellipse(364, 478, 8, 10, WHITE)               # catchlights stay up-left
    ellipse(512, 478, 8, 10, WHITE)
    # One bead of concentration sweat by the right ear.
    polygon([(640, 372), (622, 404), (658, 404)], (140, 196, 224))
    ellipse(640, 406, 18, 16, (140, 196, 224))
    ellipse(430, 556, 34, 24, INK)                # nose
    ellipse(418, 548, 10, 7, (120, 96, 84))
    thick_line([(430, 580), (430, 598)], 7, INK)  # determined mouth
    thick_line([(430, 598), (404, 610)], 7, INK)
    thick_line([(430, 598), (456, 610)], 7, INK)
    ellipse(430, 618, 17, 13, PINK)               # tongue-tip of effort
    thick_line([(430, 608), (430, 626)], 4, (214, 128, 116))
    ellipse(286, 548, 34, 20, PINK)               # blush
    ellipse(574, 548, 34, 20, PINK)

    # Body: cream shirt, teal apron, red bow tie, name tag.
    polygon([(250, 1024), (276, 660), (584, 660), (610, 1024)], DOG_CREAM)
    polygon([(322, 1024), (344, 700), (516, 700), (538, 1024)], TEAL)
    rect(344, 700, 172, 20, TEAL_DARK)
    polygon([(430, 676), (382, 648), (382, 704)], RED)
    polygon([(430, 676), (478, 648), (478, 704)], RED)
    ellipse(430, 676, 15, 15, (150, 44, 38))
    rect(452, 756, 58, 30, WHITE)
    ellipse(481, 771, 10, 8, ORANGE)
    # Apron pocket with a stitched rim.
    rect(376, 880, 108, 96, TEAL_DARK)
    rect(384, 888, 92, 80, TEAL)
    rect(384, 896, 92, 6, TEAL_DARK)

    # Left paw resting on the counter.
    thick_line([(300, 740), (238, 824)], 58, ORANGE)
    ellipse(232, 836, 44, 30, DOG_CREAM)

    # Right arm reaching to the pitcher.
    thick_line([(556, 724), (676, 620)], 58, ORANGE)
    ellipse(688, 612, 40, 34, DOG_CREAM)

    # Milk pitcher, tilted, spout toward the cup.
    polygon([(668, 540), (776, 512), (796, 640), (700, 668)], STEEL)
    polygon([(668, 540), (776, 512), (782, 548), (676, 576)], STEEL_DARK)
    polygon([(776, 512), (824, 540), (782, 560)], STEEL)
    # Milk surface at the tilted mouth, and a brushed-steel highlight.
    polygon([(686, 552), (766, 532), (770, 544), (692, 564)], MILK)
    thick_line([(724, 576), (738, 646)], 14, (206, 214, 220))
    ring(676, 596, 30, 38, 13, STEEL_DARK)
    # Paw toes wrapped over the handle, so the grip reads.
    for dy in (-22, 0, 22):
        ellipse(660, 596 + dy, 15, 11, DOG_CREAM)

    # The pour: a white stream from spout to cup.
    thick_line([(818, 548), (806, 620), (788, 700), (778, 748)], 11, MILK)
    ellipse(778, 752, 20, 8, MILK)

    # Ceramic cup and saucer on the counter, grounded by a shadow.
    ellipse(764, 838, 146, 20, WOOD_DARK)
    ellipse(764, 826, 132, 26, (226, 218, 204))
    polygon([(656, 742), (872, 742), (838, 824), (690, 824)], WHITE)
    ring(884, 782, 34, 34, 15, WHITE)
    ellipse(764, 742, 108, 30, COFFEE)
    ring(764, 742, 92, 24, 5, MILK)               # crema ring
    # Latte-art heart: two lobes and a point, in steamed milk.
    ellipse(736, 736, 30, 17, MILK)
    ellipse(792, 736, 30, 17, MILK)
    polygon([(712, 740), (816, 740), (764, 772)], MILK)
    # A second, smaller cup waiting its turn at the counter's edge.
    ellipse(120, 884, 58, 14, (226, 218, 204))
    polygon([(72, 836), (168, 836), (152, 882), (88, 882)], TEAL)
    ellipse(120, 836, 48, 13, COFFEE)
    ring(176, 858, 16, 16, 9, TEAL)

    # Coffee beans scattered on the counter top, by the saucer.
    for x, y in ((604, 834), (638, 848), (618, 856)):
        ellipse(x, y, 17, 12, COFFEE)
        thick_line([(x - 12, y), (x + 12, y)], 4, (84, 50, 28))


def downsample():
    """Box-average the supersampled canvas to 1024x1024 RGB rows."""
    rows = []
    for y in range(H):
        row = bytearray(W * 3)
        top = (2 * y) * CW * 3
        bottom = (2 * y + 1) * CW * 3
        for x in range(W):
            i = 2 * x * 3
            for c in range(3):
                row[x * 3 + c] = (canvas[top + i + c] + canvas[top + i + 3 + c]
                                  + canvas[bottom + i + c]
                                  + canvas[bottom + i + 3 + c]) // 4
        rows.append(bytes(row))
    return rows


def png_bytes(rows):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    scene()
    data = png_bytes(downsample())
    assert len(data) <= 1024 * 1024, len(data)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(data)
    print(len(data), "bytes, 1024x1024")
