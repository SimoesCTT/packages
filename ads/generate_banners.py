#!/usr/bin/env python3
"""Generate 512x256 house-ad / sponsor banner creatives with PIL.

No external assets, no tracking pixels, no ad SDK. Re-run after editing
CREATIVES; output PNGs land next to this script.
"""
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 512, 256
OUT = Path(__file__).resolve().parent
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

CREATIVES = [
    # filename, eyebrow, headline lines, body, price pill, (top, bottom) gradient, accent
    ("android-bundle.png", "SIMOESCTT  •  HOUSE AD",
     ["Android Bundle"], "All SimoesCTT Android apps.\nPaid and ad-free. Signed APKs by email.",
     "$29.99", ((10, 42, 74), (8, 110, 92)), (64, 224, 178)),
    ("everything-bundle.png", "SIMOESCTT  •  HOUSE AD",
     ["Everything Bundle"], "Android + Linux Pro software\nin one bundle. Paid, ad-free, yours.",
     "$79.99", ((38, 20, 84), (112, 36, 110)), (255, 196, 86)),
    ("server-audit.png", "SIMOESCTT SYSTEMS  •  HOUSE AD",
     ["Linux Server Audit"], "Fixed-price hardening, patch\nand backup audit. Human approves.",
     "S$499", ((16, 24, 38), (28, 74, 110)), (96, 196, 255)),
    ("sponsor-slot.png", "SIMOESCTT  •  SPONSOR SLOT OPEN",
     ["Your ad here"], "One sponsor slot in SimoesCTT\nF-Droid apps. Flat fee, no tracking.",
     "S$50/mo", ((44, 34, 8), (122, 84, 10)), (255, 214, 92)),
]


def font(path, size):
    return ImageFont.truetype(path, size)


def gradient(top, bottom):
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / (H - 1)
        row = tuple(round(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = row
    return img


def rounded(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def make(spec):
    name, eyebrow, headline, body, pill, (top, bottom), accent = spec
    img = gradient(top, bottom)
    d = ImageDraw.Draw(img, "RGBA")
    # accent bar + decorative circles (drawn, not tracked)
    d.rectangle([0, 0, 10, H], fill=accent)
    for cx, cy, r, a in [(470, 30, 90, 36), (505, 215, 70, 28), (430, 240, 40, 22)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent + (a,))
    d.text((34, 28), eyebrow, font=font(BOLD, 15), fill=accent)
    y = 58
    for line in headline:
        d.text((32, y), line, font=font(BOLD, 44), fill=(255, 255, 255))
        y += 52
    d.multiline_text((34, y + 6), body, font=font(REG, 20),
                     fill=(232, 238, 245), spacing=5)
    # price pill bottom-left
    pf = font(BOLD, 26)
    tw = d.textlength(pill, font=pf)
    rounded(d, [32, H - 58, 32 + tw + 36, H - 14], 22, accent)
    d.text((50, H - 52), pill, font=pf, fill=(12, 18, 28))
    # footer note bottom-right
    note = "No tracking · No ad SDK"
    nf = font(REG, 14)
    d.text((W - 24 - d.textlength(note, font=nf), H - 36), note,
           font=nf, fill=(220, 228, 238))
    img.save(OUT / name, "PNG", optimize=True)
    print(name, img.size)


if __name__ == "__main__":
    for spec in CREATIVES:
        make(spec)
