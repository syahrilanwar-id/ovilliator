"""Membuat video pendek bergerak (YouTube Shorts / Reels / TikTok) 1080x1920 dari spek kartu Ovi.

Pakai:
    python3 buat_short.py spek.json --avatar profil/ovi-foto-profil-1080.jpg --out konten/2027-01-05/short-tips.mp4

spek.json sama dengan buat_kartu.py:
{"slides": [{"label": "Tips Pintar", "title": "Judul hook", "body": "Isi singkat", "cta": "Follow buat tips berikutnya"}, ...],
 "detik_per_slide": 3.5}   # opsional

Gerak: label muncul membesar, baris judul naik satu per satu, isi memudar masuk, CTA berdenyut,
slide berikutnya mendorong masuk dari kanan, garis progres di atas. Foto Ovi hanya ditempel apa adanya
(crop lingkaran), tidak diubah. Tanpa audio: musik ditambahkan di platform bila perlu.
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buat_kartu import (BOLD, CARD, INK, MUTED, PINK, PINK_DARK, REG, TEAL, TEAL_DARK,  # noqa: E402
                        avatar, font, wrap)

W, H, FPS, M = 1080, 1920, 30, 90
PUSH = 0.35  # detik transisi antar slide


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def layer(size):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def build_slide(slide, accent, avatar_path):
    """Kembalikan latar statis dan daftar elemen (gambar RGBA, posisi, waktu muncul, jenis gerak)."""
    base = Image.new("RGBA", (W, H), CARD)
    d = ImageDraw.Draw(base)
    av, mk = avatar(avatar_path, 120)
    base.paste(av, (M, 110), mk)
    d.text((M + 150, 128), "Ovi", font=font(BOLD, 44), fill=INK)
    d.text((M + 150, 183), "@ovilliator", font=font(REG, 32), fill=MUTED)
    d.ellipse([W - 360, H - 520, W + 160, H], fill="#FDE3EC")
    d.text((M, H - 140), "#SobatOvi", font=font(BOLD, 34), fill=TEAL_DARK)

    els = []
    y = 420
    if slide.get("label"):
        fl = font(BOLD, 40)
        tw = int(ImageDraw.Draw(layer((1, 1))).textlength(slide["label"], font=fl))
        im = layer((tw + 64, 76))
        di = ImageDraw.Draw(im)
        di.rounded_rectangle([0, 0, tw + 63, 75], radius=38, fill=accent)
        di.text((32, 10), slide["label"], font=fl, fill="white")
        els.append((im, (M, y), 0.05, "pop"))
        y += 130
    ft = font(BOLD, 88)
    probe = ImageDraw.Draw(layer((1, 1)))
    for i, line in enumerate(wrap(probe, slide.get("title", ""), ft, W - 2 * M)):
        im = layer((W - 2 * M, 120))
        ImageDraw.Draw(im).text((0, 0), line, font=ft, fill=INK if i == 0 else accent)
        els.append((im, (M, y), 0.25 + 0.15 * i, "rise"))
        y += 112
    y += 40
    if slide.get("body"):
        fb = font(REG, 50)
        lines = wrap(probe, slide["body"], fb, W - 2 * M)
        im = layer((W - 2 * M, 74 * len(lines) + 20))
        di = ImageDraw.Draw(im)
        for i, line in enumerate(lines):
            di.text((0, 74 * i), line, font=fb, fill=INK)
        els.append((im, (M, y), 0.9, "fade"))
        y += im.height + 30
    if slide.get("cta"):
        fc = font(REG, 46, 800)
        lines = wrap(probe, slide["cta"], fc, W - 2 * M - 60)
        im = layer((W - 2 * M, 70 * len(lines) + 50))
        di = ImageDraw.Draw(im)
        di.rounded_rectangle([0, 0, W - 2 * M - 1, im.height - 1], radius=30, fill="white")
        for i, line in enumerate(lines):
            di.text((30, 22 + 70 * i), line, font=fc, fill=accent)
        els.append((im, (M, H - 300 - im.height), 1.4, "pulse"))
    # Geser blok teks ke tengah vertikal (di bawah header, di atas CTA).
    text_els = [e for e in els if e[3] != "pulse"]
    if text_els:
        top = text_els[0][1][1]
        bottom = max(e[1][1] + e[0].height for e in text_els)
        shift = max(0, (300 + (H - 420)) // 2 - (top + bottom) // 2)
        els = [(im, (x, y0 + shift), st, k) if k != "pulse" else (im, (x, y0), st, k)
               for im, (x, y0), st, k in els]
        if bottom + shift > H - 420:
            print(f"PERINGATAN: teks slide '{slide.get('title', '')[:30]}' terlalu panjang", file=sys.stderr)
    return base, els


def render_slide(base, els, t):
    fr = base.copy()
    for im, (x, y), start, kind in els:
        p = ease((t - start) / 0.4)
        if p <= 0:
            continue
        el = im
        if kind == "pop":
            s = 0.6 + 0.4 * p + 0.08 * math.sin(p * math.pi)
            el = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            x, y = x + (im.width - el.width) // 2, y + (im.height - el.height) // 2
        elif kind == "rise":
            y += int(60 * (1 - p))
        elif kind == "pulse" and p >= 1:
            s = 1 + 0.03 * math.sin((t - start) * 2 * math.pi / 1.2)
            el = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
            x, y = x - (el.width - im.width) // 2, y - (el.height - im.height) // 2
        if p < 1:
            a = el.getchannel("A").point(lambda v: int(v * p))
            el = el.copy()
            el.putalpha(a)
        fr.alpha_composite(el, (int(x), int(y)))
    return fr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spek")
    ap.add_argument("--avatar", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spek = json.loads(Path(a.spek).read_text())
    dur = float(spek.get("detik_per_slide", 3.5))
    slides = [build_slide(s, PINK_DARK if i % 2 == 0 else TEAL_DARK, a.avatar)
              for i, s in enumerate(spek["slides"])]
    n = len(slides)
    total = int(dur * n * FPS)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
                           "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    for f in range(total):
        t = f / FPS
        i = min(int(t // dur), n - 1)
        lt = t - i * dur
        frame = render_slide(*slides[i], lt + (0.45 if i else 0))  # lanjut dari keadaan saat transisi
        if i + 1 < n and lt > dur - PUSH:
            p = ease((lt - (dur - PUSH)) / PUSH)
            nxt = render_slide(*slides[i + 1], 0.45)  # label sudah tampak saat masuk
            canvas = Image.new("RGBA", (W, H), CARD)
            canvas.alpha_composite(frame, (-int(W * p), 0))
            canvas.alpha_composite(nxt, (W - int(W * p), 0))
            frame = canvas
        bar = ImageDraw.Draw(frame)
        bar.rectangle([0, 0, W, 16], fill="#FDE3EC")
        bar.rectangle([0, 0, int(W * (f + 1) / total), 16], fill=PINK if i % 2 == 0 else TEAL)
        ff.stdin.write(frame.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print(f"OK {a.out}: {n} slide, {total / FPS:.1f} detik")


if __name__ == "__main__":
    main()
