"""Membuat cover highlight Instagram Ovi (1080x1920) dengan palet pink dan sage.

Jalankan: python3 highlight/buat_cover.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent
S = 3  # supersampling supaya garis halus
W, H = 1080, 1920
CX, CY = W // 2, H // 2

PINK = "#FF8FB1"  # Panduan Brand v2
SAGE = "#26A69A"  # Panduan Brand v2
CREAM = "#FFF7F3"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def s(v):
    return int(v * S)


def heart(d):
    pts = []
    for i in range(360):
        t = math.radians(i)
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((s(CX + x * 15), s(CY - 20 - y * 15)))
    d.polygon(pts, fill=CREAM)


def star(d):
    pts = []
    for i in range(10):
        r = 270 if i % 2 == 0 else 115
        a = math.radians(-90 + i * 36)
        pts.append((s(CX + r * math.cos(a)), s(CY + 15 + r * math.sin(a))))
    d.polygon(pts, fill=CREAM)


def bubble(d):
    lw = s(34)
    d.rounded_rectangle([s(CX - 250), s(CY - 210), s(CX + 250), s(CY + 130)], radius=s(90), outline=CREAM, width=lw)
    d.polygon([(s(CX - 130), s(CY + 115)), (s(CX - 40), s(CY + 115)), (s(CX - 150), s(CY + 240))], fill=CREAM)
    f = ImageFont.truetype(FONT, s(250))
    d.text((s(CX), s(CY - 40)), "?", font=f, fill=CREAM, anchor="mm")


def bag_slash(d):
    lw = s(34)
    d.rounded_rectangle([s(CX - 200), s(CY - 120), s(CX + 200), s(CY + 240)], radius=s(40), outline=CREAM, width=lw)
    d.arc([s(CX - 110), s(CY - 270), s(CX + 110), s(CY + 10)], start=180, end=360, fill=CREAM, width=lw)
    d.line([s(CX - 230), s(CY - 230), s(CX + 230), s(CY + 260)], fill=CREAM, width=s(40))


COVERS = [
    ("01-kenalan", PINK, heart),
    ("02-skor-ovi", SAGE, star),
    ("03-tanya-ovi", PINK, bubble),
    ("04-gak-perlu-beli", SAGE, bag_slash),
]


def main():
    for name, bg, draw_icon in COVERS:
        im = Image.new("RGB", (s(W), s(H)), bg)
        draw_icon(ImageDraw.Draw(im))
        im.resize((W, H), Image.LANCZOS).save(OUT / f"{name}.png")
        print("dibuat", name)


if __name__ == "__main__":
    main()
