"""Membuat gambar posting Ovi untuk 30 Desember 2026.

Jalankan dari root repo: python3 konten/2026-12-30/buat_gambar.py
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
AVATAR = HERE.parent.parent / "profil" / "ovi-foto-profil-1080.jpg"

# Palet dan font dari Panduan Brand Ovilliator v2
PINK = "#FF8FB1"
PINK_DARK = "#D8437D"
SAGE = "#26A69A"
SAGE_DARK = "#00796B"
CREAM = "#FFF7F3"
INK = "#1E3C46"
MUTED = "#8FA9B0"
FONTS = Path(__file__).resolve().parent.parent.parent / "aset" / "font"
BOLD = str(FONTS / "Poppins-Bold.ttf")
REG = str(FONTS / "Nunito-wght.ttf")


def font(path, size, weight=400):
    f = ImageFont.truetype(path, size)
    if path == REG:
        f.set_variation_by_axes([weight])
    return f


def wrap(d, text, f, width):
    lines = []
    for para in text.split("\n"):
        words, line = para.split(), ""
        for w in words:
            test = (line + " " + w).strip()
            if d.textlength(test, font=f) <= width:
                line = test
            else:
                lines.append(line)
                line = w
        lines.append(line)
    return lines


def avatar(size):
    im = Image.open(AVATAR).convert("RGB").resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size * 4, size * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    return im, mask.resize((size, size), Image.LANCZOS)


def card(path, w, h, label, title, body="", accent=SAGE, page=None, footer_cta=None):
    im = Image.new("RGB", (w, h), CREAM)
    d = ImageDraw.Draw(im)
    m = 90
    # pita atas
    d.rectangle([0, 0, w, 24], fill=PINK if accent == PINK_DARK else SAGE)
    # kepala: avatar + nama
    av, mk = avatar(120)
    im.paste(av, (m, 80), mk)
    d.text((m + 150, 100), "Ovi", font=font(BOLD, 44), fill=INK)
    d.text((m + 150, 155), "@ovilliator", font=font(REG, 32), fill=MUTED)
    if page:
        d.text((w - m, 125), page, font=font(REG, 32), fill=MUTED, anchor="rm")
    # label pil
    y = 300 if h <= 1350 else 640
    fl = font(BOLD, 34)
    lw = d.textlength(label, font=fl)
    d.rounded_rectangle([m, y, m + lw + 60, y + 66], radius=33, fill=accent)
    d.text((m + 30, y + 35), label, font=fl, fill="white", anchor="lm")
    y += 120
    # judul
    ft = font(BOLD, 72 if h <= 1350 else 88)
    for line in wrap(d, title, ft, w - 2 * m):
        d.text((m, y), line, font=ft, fill=PINK_DARK)
        y += 90 if h <= 1350 else 108
    y += 40
    # isi
    if body:
        fb = font(REG, 44 if h <= 1350 else 52)
        for line in wrap(d, body, fb, w - 2 * m):
            d.text((m, y), line, font=fb, fill=INK)
            y += 62 if h <= 1350 else 72
    # kaki
    fy = h - 150
    if footer_cta:
        d.text((m, fy - 70), footer_cta, font=font(REG, 38, 700), fill=accent)
    d.line([m, fy, w - m, fy], fill="#E6DCD5", width=3)
    d.text((m, fy + 45), "Pintar milih, hemat mikir", font=font(REG, 32), fill=MUTED)
    im.save(path, quality=92)


def main():
    ig = HERE / "ig-keranjang"
    ig.mkdir(exist_ok=True)
    slides = [
        ("Tips Pintar", "Bersih-bersih keranjang sebelum 2027",
         "Pilah isi keranjangmu jadi 3 kelompok. Geser untuk caranya.", "Geser >"),
        ("1. Hapus", "Lupa kenapa dulu dimasukkan?",
         "Kalau kamu sudah lupa alasannya, kemungkinan besar barang itu memang belum perlu.", None),
        ("2. Simpan", "Perlu, tapi belum mendesak",
         "Biarkan di keranjang. Nanti bandingkan lagi harga dan pilihannya sebelum memutuskan.", None),
        ("3. Beli", "Lolos 3 Pertanyaan Ovi",
         "Untuk siapa? Masalah apa yang diselesaikan? Budget berapa? Kalau ketiganya jelas, baru checkout.", None),
        ("Jujurnya Ovi", "Bukan jaminan, tapi membantu",
         "Memilah keranjang tidak membuat semua belanjamu pasti tepat. Tapi bisa mengurangi checkout karena buru-buru.",
         "Keranjangmu isi berapa? Tulis di komentar"),
    ]
    accents = [PINK_DARK, SAGE_DARK, PINK_DARK, SAGE_DARK, PINK_DARK]
    for i, (lab, t, b, cta) in enumerate(slides, 1):
        card(ig / f"{i}.jpg", 1080, 1350, lab, t, b, accents[i - 1], f"{i}/5", cta)

    tt = HERE / "tiktok-gak-perlu-beli"
    tt.mkdir(exist_ok=True)
    tslides = [
        ("Gak Perlu Beli", "Gak perlu beli cuma biar semangat tahun baru",
         "Cek, mana yang pernah kamu lakukan.", "Geser >"),
        ("Gak Perlu Beli", "Planner baru",
         "Kalau planner tahun ini sudah kosong sejak bulan Maret.", None),
        ("Gak Perlu Beli", "Alat olahraga baru",
         "Kalau yang lama belum sempat dipakai.", None),
        ("Gak Perlu Beli", "Tas atau dompet baru",
         "Kalau alasannya cuma biar terasa fresh.", None),
        ("Jujurnya Ovi", "Yang ditahan cuma yang karena euforia",
         "Kalau barangnya memang rusak atau benar-benar perlu, beli saja.", "Kamu pernah yang mana?"),
    ]
    taccents = [SAGE_DARK, PINK_DARK, SAGE_DARK, PINK_DARK, SAGE_DARK]
    for i, (lab, t, b, cta) in enumerate(tslides, 1):
        card(tt / f"{i}.jpg", 1080, 1920, lab, t, b, taccents[i - 1], f"{i}/5", cta)

    card(HERE / "ig-tanya-ovi.jpg", 1080, 1350, "Tanya Ovi",
         "Barang apa yang mau kamu beli di 2027?",
         "Tulis di komentar: barangnya, buat siapa, dan budget-nya. Nanti Ovi bantu bandingkan pilihannya lewat data.",
         PINK_DARK, None, "Tulis di komentar")


if __name__ == "__main__":
    main()
