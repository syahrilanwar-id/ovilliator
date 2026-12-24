"""Membuat kartu konten Ovi (carousel Instagram atau foto TikTok) sesuai Panduan Brand v2.

Pakai:
    python3 buat_kartu.py spek.json --avatar profil/ovi-foto-profil-1080.jpg --out konten/2027-01-05/ig-duel

spek.json:
{
  "format": "ig",            # "ig" = 1080x1350 (4:5), "tiktok" = 1080x1920 (9:16)
  "slides": [
    {"label": "Tips Pintar", "title": "Judul hook", "body": "Isi singkat", "cta": "Geser >"},
    ...
  ]
}
Warna label bergantian pink tua dan teal tua. Nomor halaman (1/5) otomatis bila slide lebih dari satu.
Hasil: 1.jpg, 2.jpg, ... di folder --out, plus pratinjau.jpg (semua slide berjajar) untuk dicek.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parent / "assets" / "font"
BOLD = str(FONTS / "Poppins-Bold.ttf")
REG = str(FONTS / "Nunito-wght.ttf")

PINK = "#FF8FB1"
PINK_DARK = "#D8437D"
TEAL = "#26A69A"
TEAL_DARK = "#00796B"
CARD = "#FFF7F3"
INK = "#1E3C46"
MUTED = "#8FA9B0"
SIZES = {"ig": (1080, 1350), "tiktok": (1080, 1920)}


def font(path, size, weight=400):
    f = ImageFont.truetype(path, size)
    if path == REG:
        f.set_variation_by_axes([weight])
    return f


def wrap(d, text, f, width):
    lines = []
    for para in text.split("\n"):
        line = ""
        for w in para.split():
            test = (line + " " + w).strip()
            if d.textlength(test, font=f) <= width:
                line = test
            else:
                lines.append(line)
                line = w
        lines.append(line)
    return lines


def avatar(path, size):
    im = Image.open(path).convert("RGB")
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, (im.height - side) // 2,
                  (im.width + side) // 2, (im.height + side) // 2)).resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    return im, mask.resize((size, size), Image.LANCZOS)


def card(slide, fmt, accent, page, avatar_path):
    w, h = SIZES[fmt]
    tall = fmt == "tiktok"
    im = Image.new("RGB", (w, h), CARD)
    d = ImageDraw.Draw(im)
    m = 90
    d.rectangle([0, 0, w, 24], fill=PINK if accent == PINK_DARK else TEAL)
    av, mk = avatar(avatar_path, 120)
    im.paste(av, (m, 80), mk)
    d.text((m + 150, 100), "Ovi", font=font(BOLD, 44), fill=INK)
    d.text((m + 150, 155), "@ovilliator", font=font(REG, 32), fill=MUTED)
    if page:
        d.text((w - m, 125), page, font=font(REG, 32), fill=MUTED, anchor="rm")
    y = 640 if tall else 300
    label = slide.get("label", "")
    if label:
        fl = font(BOLD, 34)
        lw = d.textlength(label, font=fl)
        d.rounded_rectangle([m, y, m + lw + 60, y + 66], radius=33, fill=accent)
        d.text((m + 30, y + 35), label, font=fl, fill="white", anchor="lm")
        y += 120
    ft = font(BOLD, 88 if tall else 72)
    for line in wrap(d, slide["title"], ft, w - 2 * m):
        d.text((m, y), line, font=ft, fill=PINK_DARK)
        y += 108 if tall else 90
    y += 40
    if slide.get("body"):
        fb = font(REG, 52 if tall else 44)
        for line in wrap(d, slide["body"], fb, w - 2 * m):
            d.text((m, y), line, font=fb, fill=INK)
            y += 72 if tall else 62
    fy = h - 150
    cta_top = fy
    if slide.get("cta"):
        fc = font(REG, 38, 700)
        cl = wrap(d, slide["cta"], fc, w - 2 * m)
        cta_top = fy - 70 - 52 * (len(cl) - 1)
        for i, line in enumerate(cl):
            d.text((m, cta_top + 52 * i), line, font=fc, fill=accent)
    d.line([m, fy, w - m, fy], fill="#E6DCD5", width=3)
    d.text((m, fy + 45), "Pintar milih, hemat mikir", font=font(REG, 32), fill=MUTED)
    if y > min(fy, cta_top) - 30:
        print(f"PERINGATAN: teks slide '{slide['title'][:30]}' terlalu panjang dan menabrak bagian bawah. Persingkat.")
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spek")
    ap.add_argument("--avatar", required=True, help="foto asli Ovi, mis. profil/ovi-foto-profil-1080.jpg")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = json.loads(Path(a.spek).read_text())
    fmt = spec.get("format", "ig")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    slides = spec["slides"]
    imgs = []
    for i, s in enumerate(slides, 1):
        accent = PINK_DARK if i % 2 else TEAL_DARK
        page = f"{i}/{len(slides)}" if len(slides) > 1 else None
        im = card(s, fmt, accent, page, a.avatar)
        im.save(out / f"{i}.jpg", quality=92)
        imgs.append(im)
    tw = 270
    th = int(tw * imgs[0].height / imgs[0].width)
    sheet = Image.new("RGB", (len(imgs) * (tw + 10) + 10, th + 20), "white")
    for i, im in enumerate(imgs):
        sheet.paste(im.resize((tw, th)), (10 + i * (tw + 10), 10))
    sheet.save(out / "pratinjau.jpg", quality=85)
    print(f"{len(imgs)} kartu dibuat di {out}")


if __name__ == "__main__":
    main()
