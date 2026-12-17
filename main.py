"""Night Shift Operator: a retro-futuristic mission patch.

Program-drawn with Pillow at 2x and downscaled to 1024x1024. Lettering is a
small built-in stroke font, so it stays crisp with no font files needed.
Writes /output/entry.png.
"""
import math
import os
import random

from PIL import Image, ImageDraw

S = 2
W = 1024 * S
NAVY = 13, 22, 52
NAVY2 = 22, 38, 84
CREAM = 255, 240, 214
ORANGE = 244, 130, 60
RED = 232, 76, 60
TEAL = 64, 196, 182
GOLD = 255, 205, 84

# Stroke glyphs on a 10 x 14 grid (y up), each a list of polylines.
GLYPHS = {
    "N": [[(0, 0), (0, 14), (10, 0), (10, 14)]],
    "I": [[(5, 0), (5, 14)], [(1, 14), (9, 14)], [(1, 0), (9, 0)]],
    "G": [[(10, 11), (7, 14), (3, 14), (0, 10), (0, 4), (3, 0), (7, 0), (10, 3), (10, 7), (6, 7)]],
    "H": [[(0, 0), (0, 14)], [(10, 0), (10, 14)], [(0, 7), (10, 7)]],
    "T": [[(0, 14), (10, 14)], [(5, 14), (5, 0)]],
    "S": [[(10, 12), (7, 14), (3, 14), (0, 11), (0, 8), (3, 6), (7, 5), (10, 3), (10, 1), (7, 0), (3, 0), (0, 2)]],
    "F": [[(10, 14), (0, 14), (0, 0)], [(0, 7), (7, 7)]],
    "O": [[(3, 14), (7, 14), (10, 11), (10, 3), (7, 0), (3, 0), (0, 3), (0, 11), (3, 14)]],
    "P": [[(0, 0), (0, 14), (7, 14), (10, 11), (10, 8), (7, 6), (0, 6)]],
    "E": [[(10, 14), (0, 14), (0, 0), (10, 0)], [(0, 7), (7, 7)]],
    "R": [[(0, 0), (0, 14), (7, 14), (10, 11), (10, 8), (7, 6), (0, 6)], [(6, 6), (10, 0)]],
    "A": [[(0, 0), (5, 14), (10, 0)], [(2, 5), (8, 5)]],
    "0": [[(3, 14), (7, 14), (10, 11), (10, 3), (7, 0), (3, 0), (0, 3), (0, 11), (3, 14)]],
    "3": [[(0, 12), (3, 14), (7, 14), (10, 11), (8, 8), (4, 7)], [(4, 7), (8, 6), (10, 3), (7, 0), (3, 0), (0, 2)]],
    ":": [],
    ".": [],
    " ": [],
}


def sc(box):
    return [v * S for v in box]


def draw_glyph(d, ch, cx, cy, size, angle, colour, width):
    """Draw one glyph centred at (cx, cy); angle rotates its up direction."""
    ux, uy = math.sin(angle), -math.cos(angle)      # glyph up in image space
    rx, ry = math.cos(angle), math.sin(angle)       # glyph right
    unit = size / 14.0

    def pt(gx, gy):
        lx, ly = (gx - 5) * unit, (gy - 7) * unit
        return ((cx + lx * rx + ly * ux) * S, (cy + lx * ry + ly * uy) * S)

    if ch in " .:":
        dots = [(5, 1)] if ch == "." else [(5, 4), (5, 10)] if ch == ":" else []
        for gx, gy in dots:
            x, y = pt(gx, gy)
            r = width * S * 0.62
            d.ellipse([x - r, y - r, x + r, y + r], fill=colour)
        return
    for line in GLYPHS[ch]:
        pts = [pt(gx, gy) for gx, gy in line]
        d.line(pts, fill=colour, width=int(width * S), joint="curve")
        for x, y in pts:
            r = width * S / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=colour)


def arc_text(d, text, centre, radius, size, colour, width, top=True, spread=None):
    n = len(text)
    step = spread if spread else (size * 0.92) / radius
    start = -step * (n - 1) / 2
    for i, ch in enumerate(text):
        a = start + i * step
        if top:
            x = centre[0] + radius * math.sin(a)
            y = centre[1] - radius * math.cos(a)
            draw_glyph(d, ch, x, y, size, a, colour, width)
        else:
            x = centre[0] + radius * math.sin(a)
            y = centre[1] + radius * math.cos(a)
            draw_glyph(d, ch, x, y, size, -a, colour, width)


def flat_text(d, text, cx, cy, size, colour, width):
    step = size * 0.86
    x = cx - step * (len(text) - 1) / 2
    for ch in text:
        draw_glyph(d, ch, x, cy, size, 0, colour, width)
        x += step


def star(d, cx, cy, r, colour):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        pts.append(((cx + rad * math.sin(ang)) * S, (cy - rad * math.cos(ang)) * S))
    d.polygon(pts, fill=colour)


def main():
    img = Image.new("RGB", (W, W), (8, 12, 34))
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(3)
    for _ in range(240):  # backdrop stars
        x, y, r = rng.uniform(0, 1024), rng.uniform(0, 1024), rng.uniform(1, 3.2)
        d.ellipse(sc([x - r, y - r, x + r, y + r]), fill=(255, 244, 214, rng.randint(60, 200)))

    cx = cy = 512
    # patch body: stitched cream border, navy field, retro rings
    d.ellipse(sc([cx - 486, cy - 486, cx + 486, cy + 486]), fill=CREAM)
    d.ellipse(sc([cx - 486, cy - 486, cx + 486, cy + 486]), outline=(10, 16, 40), width=6 * S)
    for i in range(72):  # stitching dashes
        a = i / 72 * 2 * math.pi
        x1, y1 = cx + 462 * math.sin(a), cy - 462 * math.cos(a)
        x2, y2 = cx + 462 * math.sin(a + 0.045), cy - 462 * math.cos(a + 0.045)
        d.line(sc([x1, y1, x2, y2]), fill=RED, width=7 * S)
    d.ellipse(sc([cx - 440, cy - 440, cx + 440, cy + 440]), fill=NAVY)
    d.ellipse(sc([cx - 440, cy - 440, cx + 440, cy + 440]), outline=ORANGE, width=10 * S)
    d.ellipse(sc([cx - 414, cy - 414, cx + 414, cy + 414]), outline=TEAL, width=4 * S)

    # stars inside the field
    for _ in range(90):
        a, rr = rng.uniform(0, 2 * math.pi), 400 * math.sqrt(rng.random())
        x, y = cx + rr * math.sin(a), cy - rr * math.cos(a)
        r = rng.uniform(1.2, 3.4)
        d.ellipse(sc([x - r, y - r, x + r, y + r]), fill=(255, 244, 214, rng.randint(90, 230)))
    star(d, 238, 300, 22, GOLD)
    star(d, 792, 268, 18, CREAM)
    star(d, 818, 640, 20, GOLD)
    star(d, 206, 656, 16, TEAL)

    # retro horizon stripes across the lower field (chords of the inner circle)
    stripe_cols = [RED, ORANGE, GOLD, TEAL]
    for i, col in enumerate(stripe_cols):
        yy = 652 + i * 30
        half = math.sqrt(max(0, 414 ** 2 - (yy - cy) ** 2)) - 6
        d.rounded_rectangle(sc([cx - half, yy, cx + half, yy + 17]), radius=8 * S, fill=col)

    # big crescent moon behind the operator
    d.ellipse(sc([cx - 238, 196, cx + 238, 672]), fill=GOLD)
    d.ellipse(sc([cx - 128, 168, cx + 308, 604]), fill=NAVY)
    # re-scatter a few stars over the moon cut-out
    for _ in range(26):
        x, y = rng.uniform(430, 760), rng.uniform(210, 580)
        if (x - cx) ** 2 + (y - 434) ** 2 < 400 ** 2:
            r = rng.uniform(1.2, 3)
            d.ellipse(sc([x - r, y - r, x + r, y + r]), fill=(255, 244, 214, 200))

    # orbit ring around the head, with a satellite bead
    d.ellipse(sc([cx - 300, 352, cx + 300, 560]), outline=TEAL, width=7 * S)
    d.ellipse(sc([cx + 252, 402, cx + 292, 442]), fill=ORANGE, outline=NAVY, width=5 * S)
    star(d, cx + 272, 422, 13, CREAM)

    # shoulders / suit
    d.polygon([(v * S) for v in (cx - 196, 760, cx - 150, 640, cx + 150, 640, cx + 196, 760)],
              fill=NAVY2, outline=CREAM, width=8 * S)
    d.polygon([(v * S) for v in (cx - 58, 646, cx + 58, 646, cx, 724)], fill=ORANGE, outline=CREAM, width=5 * S)
    # chest badge: tiny moon + star
    d.ellipse(sc([cx - 118, 676, cx - 66, 728]), fill=CREAM)
    d.ellipse(sc([cx - 100, 668, cx - 48, 720]), fill=NAVY2)
    star(d, cx + 96, 702, 24, GOLD)
    # suit stripes
    d.line(sc([cx - 176, 724, cx - 84, 724]), fill=TEAL, width=12 * S)
    d.line(sc([cx + 84, 724, cx + 176, 724]), fill=TEAL, width=12 * S)

    # robot head
    d.rounded_rectangle(sc([cx - 168, 300, cx + 168, 620]), radius=88 * S, fill=(20, 34, 78), outline=CREAM, width=10 * S)
    # face plate
    d.rounded_rectangle(sc([cx - 132, 352, cx + 132, 566]), radius=64 * S, fill=(10, 18, 46), outline=TEAL, width=5 * S)
    # antenna with star beacon
    d.line(sc([cx, 300, cx, 232]), fill=CREAM, width=10 * S)
    star(d, cx, 208, 34, GOLD)
    d.ellipse(sc([cx - 12, 196, cx + 12, 220]), fill=RED)
    # headset: band + ear cups + boom mic
    d.arc(sc([cx - 196, 272, cx + 196, 620]), start=180, end=360, fill=ORANGE, width=20 * S)
    for ex in (cx - 196, cx + 156):
        d.rounded_rectangle(sc([ex, 438, ex + 40, 536]), radius=18 * S, fill=ORANGE, outline=CREAM, width=6 * S)
        d.ellipse(sc([ex + 10, 472, ex + 30, 502]), fill=NAVY)
    d.line(sc([cx + 176, 520, cx + 96, 580]), fill=ORANGE, width=13 * S)
    d.ellipse(sc([cx + 72, 562, cx + 104, 594]), fill=RED, outline=CREAM, width=5 * S)
    # eyes: one crescent (asleep on duty), one bright and awake
    d.ellipse(sc([cx - 96, 418, cx - 34, 480]), fill=GOLD)
    d.ellipse(sc([cx - 72, 410, cx - 10, 472]), fill=(10, 18, 46))
    d.ellipse(sc([cx + 40, 414, cx + 98, 484]), fill=(120, 240, 225))
    d.ellipse(sc([cx + 58, 432, cx + 80, 458]), fill=NAVY)
    d.ellipse(sc([cx + 62, 436, cx + 72, 448]), fill=CREAM)
    # calm operator mouth: a small waveform
    wave = []
    for i in range(25):
        x = cx - 66 + i * 5.5
        y = 528 + 13 * math.sin(i / 24 * 4 * math.pi) * (1 - abs(i - 12) / 16)
        wave.append((x * S, y * S))
    d.line(wave, fill=TEAL, width=8 * S, joint="curve")
    # cheek status lights
    for i, col in enumerate([RED, GOLD, TEAL]):
        d.ellipse(sc([cx - 112 + i * 26, 508, cx - 94 + i * 26, 526]), fill=col)

    # Lettering: navy shadow pass first so cream letters stay legible over
    # the moon and stripes, then the cream pass on top.
    arc_text(d, "NIGHT SHIFT", (cx + 4, cy + 4), 356, 74, NAVY, 17, top=True)
    arc_text(d, "OPERATOR", (cx + 4, cy + 4), 356, 74, NAVY, 17, top=False)
    arc_text(d, "NIGHT SHIFT", (cx, cy), 356, 74, CREAM, 13, top=True)
    arc_text(d, "OPERATOR", (cx, cy), 356, 74, CREAM, 13, top=False)
    star(d, 140, 512, 26, ORANGE)
    star(d, 884, 512, 26, ORANGE)

    # Downscale from the 2x canvas: gate wants exactly 1024x1024, <= 1 MiB.
    img = img.resize((1024, 1024), Image.LANCZOS)
    assert img.size == (1024, 1024)
    os.makedirs("/output", exist_ok=True)
    img.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
