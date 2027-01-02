"""Short animasi "Ovi ngobrol": foto asli Ovi bergerak + gelembung obrolan yang muncul kata per kata.

Pakai:
    python3 buat_short_ovi.py spek.json --avatar profil/ovi-foto-profil-1080.jpg --out konten/2027-01-05/short-ovi.mp4

spek.json:
{
  "label": "Kuis Ovi",                       # pil kecil di atas (opsional)
  "judul": "Kapan kamu paling sering checkout iseng?",
  "baris": ["A. Tengah malam", "B. Habis gajian", "..."],   # tiap item = satu gelembung obrolan
  "penutup": "Komen A, B, C, atau D",        # pil ajakan di akhir
  "aksen": "pink" | "teal",                  # opsional, default pink
  "detik_per_baris": 2.2                     # opsional
}

Gerak: latar dengan bulatan lembut yang bergeser pelan, judul naik per baris, foto Ovi masuk dari bawah
dengan pantulan lalu melayang dan sedikit bergoyang saat "bicara", gelembung muncul memantul dan teksnya
terketik, gelembung lama naik dan memudar, pil penutup berdenyut. Foto Ovi hanya dipotong lingkaran dan
digeser/diputar sedikit, tidak diubah atau digenerate. Tanpa audio.
"""
import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buat_kartu import BOLD, CARD, INK, MUTED, PINK, PINK_DARK, REG, TEAL, TEAL_DARK, avatar, font, wrap  # noqa: E402

W, H, FPS, M = 1080, 1920, 30, 80
INTRO, OUTRO = 1.0, 2.6
AV = 520                      # diameter foto Ovi
AV_CX, AV_CY = W // 2, 1400   # pusat foto saat diam
TOP_LIMIT, STACK_BOTTOM = 600, 1075


def clamp(t):
    return max(0.0, min(1.0, t))


def ease(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def back(t, s=1.70158):
    t = clamp(t) - 1
    return t * t * ((s + 1) * t + s) + 1


def rgba(hexc, a=255):
    hexc = hexc.lstrip("#")
    return tuple(int(hexc[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


class Bubble:
    FB = None

    def __init__(self, text, start, dur, accent):
        text = "".join(ch for ch in text if ord(ch) < 0x2600).strip()  # font tidak punya emoji
        self.text, self.start, self.dur, self.accent = text, start, dur, accent
        probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
        self.lines = wrap(probe, text, Bubble.FB, W - 2 * M - 120)
        self.w = int(max(probe.textlength(l, font=Bubble.FB) for l in self.lines)) + 100
        self.h = 70 * len(self.lines) + 60
        self.words = text.split()

    def image(self, t, newest):
        """Gelembung pada waktu t (detik sejak awal video); teks terketik per kata."""
        k = clamp((t - self.start - 0.15) / max(0.4, min(1.2, 0.09 * len(self.words))))
        shown = max(1, math.ceil(k * len(self.words))) if t >= self.start else 0
        tail = 34 if newest else 0
        im = Image.new("RGBA", (self.w + 24, self.h + tail + 24), (0, 0, 0, 0))
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([12, 18, self.w + 12, self.h + 18], radius=44, fill=(30, 60, 70, 40))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
        border = rgba(self.accent) if newest else rgba("#F3D9E2")
        d.rounded_rectangle([8, 8, self.w + 8, self.h + 8], radius=44, fill="white", outline=border, width=5)
        if tail:
            cx = (self.w + 16) // 2
            d.polygon([(cx - 30, self.h + 4), (cx + 30, self.h + 4), (cx, self.h + 8 + tail)], fill="white")
            d.line([(cx - 30, self.h + 8), (cx, self.h + 8 + tail), (cx + 30, self.h + 8)], fill=border, width=5)
        left = shown
        y = 38
        for line in self.lines:
            ws = line.split()
            part = " ".join(ws[:left])
            left = max(0, left - len(ws))
            if part:
                d.text((58, y), part, font=Bubble.FB, fill=INK)
            y += 70
        return im


def background(t, accent):
    im = Image.new("RGBA", (W, H), CARD)
    d = ImageDraw.Draw(im)
    a1 = rgba("#FDE3EC")
    a2 = rgba("#DDF2EF")
    x1 = W - 260 + 40 * math.sin(t * 0.7)
    y1 = 260 + 30 * math.cos(t * 0.5)
    d.ellipse([x1 - 300, y1 - 300, x1 + 300, y1 + 300], fill=a1)
    x2 = 140 + 40 * math.cos(t * 0.6)
    y2 = H - 380 + 30 * math.sin(t * 0.8)
    d.ellipse([x2 - 340, y2 - 340, x2 + 340, y2 + 340], fill=a2)
    d.rectangle([0, 0, W, 20], fill=PINK if accent == PINK_DARK else TEAL)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spek")
    ap.add_argument("--avatar", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spek = json.load(open(a.spek, encoding="utf-8"))
    accent = TEAL_DARK if spek.get("aksen") == "teal" else PINK_DARK
    per = float(spek.get("detik_per_baris", 2.2))
    Bubble.FB = font(REG, 50, 700)

    baris = spek.get("baris", [])
    bubbles = [Bubble(b, INTRO + 0.4 + i * per, per, accent) for i, b in enumerate(baris)]
    talk_end = INTRO + 0.4 + len(baris) * per
    total = talk_end + OUTRO

    # Foto Ovi: lingkaran + cincin putih + cincin aksen
    av, mk = avatar(a.avatar, AV)
    ring = AV + 60
    face = Image.new("RGBA", (ring, ring), (0, 0, 0, 0))
    df = ImageDraw.Draw(face)
    df.ellipse([0, 0, ring - 1, ring - 1], fill=rgba(accent))
    df.ellipse([12, 12, ring - 13, ring - 13], fill="white")
    face.paste(av, (30, 30), mk)
    name = font(BOLD, 40)

    # Judul
    probe = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    ft = font(BOLD, 76)
    tlines = wrap(probe, spek.get("judul", ""), ft, W - 2 * M)
    fl = font(BOLD, 38)
    fc = font(BOLD, 44)

    ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
                           "-movflags", "+faststart", a.out], stdin=subprocess.PIPE)
    frames = int(total * FPS)
    for f in range(frames):
        t = f / FPS
        im = background(t, accent)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, int(W * t / total), 20], fill=accent)

        # label + judul
        y = 120
        if spek.get("label"):
            lw = int(d.textlength(spek["label"], font=fl))
            s = back(t / 0.45)
            pill = Image.new("RGBA", (lw + 60, 70), (0, 0, 0, 0))
            dp = ImageDraw.Draw(pill)
            dp.rounded_rectangle([0, 0, lw + 59, 69], radius=35, fill=accent)
            dp.text((30, 35), spek["label"], font=fl, fill="white", anchor="lm")
            if s > 0.01:
                pw, ph = max(1, int(pill.width * s)), max(1, int(pill.height * s))
                im.alpha_composite(pill.resize((pw, ph)), (M, y + (70 - ph) // 2))
            y += 110
        for i, line in enumerate(tlines):
            k = ease((t - 0.2 - 0.15 * i) / 0.5)
            if k <= 0:
                continue
            ln = Image.new("RGBA", (W - 2 * M, 100), (0, 0, 0, 0))
            ImageDraw.Draw(ln).text((0, 0), line, font=ft, fill=INK if i == 0 else accent)
            ln.putalpha(ln.getchannel("A").point(lambda v, k=k: int(v * k)))
            im.alpha_composite(ln, (M, int(y + 40 * (1 - k))))
            y += 96

        # gelembung: tumpukan dengan yang terbaru paling bawah (dekat Ovi)
        shown = [b for b in bubbles if t >= b.start]
        if shown:
            gap = 26
            ybot = STACK_BOTTOM
            newest = shown[-1]
            # geser halus saat gelembung baru masuk
            slide = ease((t - newest.start) / 0.35)
            offs = (newest.h + gap) * (1 - slide)
            draw = []
            for j, b in enumerate(reversed(shown)):
                is_new = j == 0
                bim = b.image(t, is_new)
                if is_new:
                    s = 0.6 + 0.4 * back((t - b.start - 0.12) / 0.35)
                    vis = clamp((t - b.start - 0.12) / 0.12)
                    bw, bh = max(1, int(bim.width * s)), max(1, int(bim.height * s))
                    bim = bim.resize((bw, bh))
                    x, yy = (W - bw) // 2, ybot - bh + 12
                    alpha = vis
                    ybot = ybot - (b.h + 34) - gap
                else:
                    x = (W - bim.width) // 2
                    yy = ybot - b.h + offs
                    alpha = 1.0
                    ybot = yy - offs - gap
                lim = y + 30
                if yy < lim:
                    alpha = min(alpha, clamp(1 - (lim - yy) / 140))
                if alpha <= 0 and not is_new:
                    break
                draw.append((bim, int(x), int(yy), alpha))
            for bim, x, yy, alpha in reversed(draw):  # lama dulu, terbaru paling atas
                if alpha <= 0:
                    continue
                if alpha < 1:
                    bim.putalpha(bim.getchannel("A").point(lambda v, al=alpha: int(v * al)))
                im.alpha_composite(bim, (x, yy))

        # Ovi: masuk memantul, melayang, goyang saat bicara
        enter = back((t - 0.1) / 0.7, 1.4)
        talking = any(b.start <= t < b.start + 0.9 for b in bubbles)
        rot = 2.5 * math.sin(t * 9) if talking else 1.0 * math.sin(t * 1.6)
        scale = 1 + (0.025 * abs(math.sin(t * 9)) if talking else 0)
        cy = AV_CY + 12 * math.sin(t * 2.4) + (1 - enter) * 700
        fimg = face.resize((int(ring * scale), int(ring * scale)), Image.LANCZOS).rotate(rot, resample=Image.BICUBIC)
        im.alpha_composite(fimg, (int(AV_CX - fimg.width / 2), int(cy - fimg.height / 2)))
        # papan nama
        nw = int(d.textlength("Ovi", font=name)) + 60
        nx, ny = AV_CX - nw // 2, int(cy + ring / 2 - 30)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([nx, ny, nx + nw, ny + 64], radius=32, fill=INK)
        d.text((AV_CX, ny + 32), "Ovi", font=name, fill="white", anchor="mm")

        # penutup
        if spek.get("penutup") and t >= talk_end:
            k = back((t - talk_end) / 0.4)
            pulse = 1 + 0.04 * math.sin((t - talk_end) * 6)
            txt = spek["penutup"]
            tw = int(d.textlength(txt, font=fc)) + 90
            pill = Image.new("RGBA", (tw, 96), (0, 0, 0, 0))
            dp = ImageDraw.Draw(pill)
            dp.rounded_rectangle([0, 0, tw - 1, 95], radius=48, fill=TEAL_DARK if accent == PINK_DARK else PINK_DARK)
            dp.text((tw // 2, 48), txt, font=fc, fill="white", anchor="mm")
            s = max(0.01, k * pulse)
            pw, ph = int(tw * s), int(96 * s)
            im.alpha_composite(pill.resize((max(1, pw), max(1, ph))), ((W - pw) // 2, 1800 - ph // 2))
        else:
            d.text((W // 2, 1800), "@ovilliator", font=font(REG, 36, 700), fill=MUTED, anchor="mm")

        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close()
    ff.wait()
    print(f"OK {a.out}: {len(baris)} gelembung, {total:.1f} detik")


if __name__ == "__main__":
    main()
