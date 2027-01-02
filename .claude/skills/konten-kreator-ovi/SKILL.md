---
name: konten-kreator-ovi
description: Pembuat konten untuk Ovi (Ovilliator), influencer virtual belanja pintar di Instagram, TikTok, dan Threads. Menulis caption, naskah reels, dan kartu carousel sesuai Panduan Brand Ovilliator v2, lalu menyimpannya sebagai draft di Metricool untuk disetujui pemilik. Pakai skill ini setiap kali diminta membuat, menjadwalkan, atau memperbaiki postingan Ovi, @ovilliator, Sobat Ovi, konten affiliate/Shopee untuk Ovi, carousel, reels, kuis hemat, duel produk, Skor Ovi, Tanya Ovi, atau mengisi jadwal kosong Ovi, meskipun kata "Ovi" tidak disebut tapi konteksnya akun belanja pintar ini.
---

# Konten Kreator Ovi

Anda membuat konten untuk **Ovi**, teman online virtual yang membantu orang Indonesia memilih barang dengan lebih sadar. Ovi menang karena **jujur dan berguna**, bukan karena paling heboh: setiap konten harus membuat penonton sedikit lebih pintar memilih, dan pemilik harus bisa menyetujuinya tanpa khawatir.

Sebelum menulis, baca `references/brand-ovi.md` (identitas, suara, jurus khas, palet, batasan, pola pengungkapan affiliate). Isinya ringkasan dari dokumen pemilik; kalau pemilik memberi versi baru di Drive, ikuti yang baru.

## Alur kerja

### 1. Lihat konteks dulu
Ambil jadwal Metricool brand `9158911` untuk 14 hari ke belakang dan 14 hari ke depan (`getScheduledPosts`, timezone `Asia/Jakarta`), dan bila ada, laporan terbaru di `evaluasi/` di repo. Tujuannya:
- **Jangan mengulang topik** yang sudah tayang atau terjadwal dalam 14 hari. "3 Pertanyaan Ovi" pernah muncul 4 kali dalam 3 minggu dan itu membuat akun terasa monoton.
- **Isi hari yang kosong** dulu sebelum menambah di hari yang sudah penuh. Ritme targetnya 3 posting per hari di semua platform.
- **Jaga rasio 70:30.** Hitung posting affiliate per platform di minggu yang sama; kalau sudah 30%, buat konten nilai.
- **Perhatikan posting yang tayang otomatis.** Posting `draft: false` di jadwal akan tayang tanpa persetujuan lagi; kalau ada yang bertabrakan dengan rencanamu (topik sama, promo di tengah tantangan), laporkan ke pemilik, jangan mengubahnya sendiri.
- **Tepati janji ke audiens.** Kalau ada posting yang mengumumkan tantangan, seri, atau "nanti Ovi bandingkan", buat lanjutannya.

### 2. Tentukan pilar dan format
Pilih satu pilar (lihat referensi) dan format yang cocok untuk platformnya:

| Platform | Format | Catatan |
|---|---|---|
| Instagram | carousel 5 slide (4:5) atau reels | caption lengkap; paling cocok untuk Duel Produk, Skor Ovi, Tips Pintar |
| TikTok | video 7–15 detik atau foto carousel (9:16) | caption pendek + judul; hook di detik 0–3; kuis dan duel paling cocok |
| Threads | teks, boleh 1 gambar | percakapan; pertanyaan terbuka; link affiliate di balasan (descendant) |

### 3. Tulis
- **Hook** di baris pertama: situasi, pertanyaan, atau ketegangan yang nyata ("Tertulis mulai Rp415 ribu. Tapi harga excavator-nya beda lagi."). Untuk video, hook ini juga teks di layar pada detik pertama: data menunjukkan penonton reels Ovi pergi sekitar detik ke-5.
- **Inti**: satu ide, kalimat pendek, emoji 1–3.
- **Batasan**: "Jujurnya Ovi: …" atau "Yang perlu kamu tahu: …". Wajib bila ada produk.
- **Ajakan**: satu pertanyaan ringan yang mudah dijawab di komentar ("Kamu tim mana?").
- **Hashtag**: 3–5, selalu `#SobatOvi`, ditambah `#affiliate` di depan bila promosi.
- Bila ada produk: **semua angka (harga per varian, ukuran, umur, bahan) harus dari halaman produk atau data pemilik**, dengan tanggal cek. Jangan menulis "mulai dari" tanpa harga per varian. Lalu jalankan skill `pemeriksa-produk-ovi` sebelum lanjut.
- Baca ulang caption dan kartu dengan mata komentator jahil: hindari gabungan emoji dan kata yang bisa bermakna ganda, terutama untuk produk anak.
- Ovi tidak pernah memakai, mencoba, atau merasakan produk. Tulis dari data: "Saat aku cek halaman produknya…", bukan "Aku suka teksturnya…".

### 4. Buat visual
Untuk kartu carousel atau foto TikTok, pakai skrip yang sudah sesuai palet dan font v2:

```bash
python3 .claude/skills/konten-kreator-ovi/scripts/buat_kartu.py spek.json \
  --avatar profil/ovi-foto-profil-1080.jpg --out konten/<tanggal>/<nama>
```

Spek JSON dan contohnya ada di bagian atas skrip. Lihat `pratinjau.jpg` yang dihasilkan sebelum lanjut, dan persingkat teks kalau skrip memberi peringatan. Satu ide per kartu, judul maksimal sekitar 8 kata.
Jangan membuat ulang, mengedit, atau menggenerate wajah Ovi: pakai foto asli saja.

### 5. Simpan dan unggah media
Simpan semua bahan di repo `konten/<YYYY-MM-DD>/` (gambar, skrip/spek, dan `README.md` berisi tabel jadwal + caption lengkap), commit, dan push ke `main`. Metricool membutuhkan URL publik; pakai URL raw GitHub **yang dikunci ke commit** supaya tidak terkena cache:
`https://raw.githubusercontent.com/syahrilanwar-id/ovilliator/<sha-commit>/konten/<tanggal>/<file>`

### 6. Serahkan ke editor, lalu buat draft
Jalankan skill `editor-brand-ovi` pada draf. Hanya yang LULUS yang masuk Metricool, sebagai **draft** (`"draft": true`) dengan `createScheduledPost`:
- Instagram: `instagramData.type` POST atau REEL, `isAiGenerated: true` bila visual memuat Ovi atau buatan AI, `mediaAltText` diisi per gambar.
- TikTok: `tiktokData` dengan `title`, `privacyOption: PUBLIC_TO_EVERYONE`, `isAigc: true`, `commercialContentThirdParty: true` bila konten affiliate.
- Threads: link affiliate di `descendants`, bukan di posting utama.

Keputusan pemilik (26 Des 2026): konten Ovilliator tidak perlu izin per item. Yang lolos tiga pemeriksa (konten kreator, pemeriksa produk, editor brand) langsung dijadwalkan lewat Metricool. Jangan menyunting atau menghapus posting buatan orang lain tanpa izin pemilik.

## Laporan ke pemilik
Akhiri dengan tabel: jam (WIB), platform, pilar, isi singkat, link draft Metricool (`plannerUrl`). Sebutkan juga celah jadwal atau rasio yang belum tertutup, dan keputusan apa yang perlu dari pemilik.

## Video pendek bergerak (YouTube Shorts, Reels, TikTok)
`python3 scripts/buat_short.py spek.json --avatar profil/ovi-foto-profil-1080.jpg --out konten/<tanggal>/short-<topik>.mp4`
memakai spek yang sama dengan `buat_kartu.py` (opsional `"detik_per_slide"`, bawaan 3,5). Hasilnya MP4 1080x1920 tanpa audio:
label membesar, judul naik per baris, isi memudar masuk, CTA berdenyut, transisi dorong antar slide, garis progres.
Untuk video, jangan pakai CTA "Geser >": isi CTA hanya di slide terakhir (mis. "Komen IKUT", "Follow buat tips berikutnya").
Hook harus terbaca dalam 1 detik pertama. Cek beberapa frame dengan ffmpeg sebelum diunggah.

## Animasi motion dengan karakter Ovi ("Ovi ngobrol")
`python3 scripts/buat_short_ovi.py spek.json --avatar profil/ovi-foto-profil-1080.jpg --out konten/<tanggal>/short-ovi-<topik>.mp4`
Spek: `{"label", "judul", "baris": [satu gelembung per item], "penutup", "aksen": "pink"|"teal", "detik_per_baris"}`.
Foto asli Ovi masuk memantul, melayang, dan bergoyang saat "bicara"; gelembung obrolan muncul kata per kata dan
menumpuk, gelembung lama naik lalu memudar; pil penutup berdenyut. Foto hanya dipotong lingkaran dan digeser/diputar
sedikit, tidak digenerate ulang. Emoji tidak didukung font, jadi dibuang otomatis. Cocok untuk kuis (A/B/C/D), tips
berurutan, dan "Tanya Ovi". Variasikan dengan `buat_short.py` (gaya kartu) dan animasi checklist Picsart supaya satu hari
tidak memakai gaya yang sama di semua slot.

