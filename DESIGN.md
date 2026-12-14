# DESIGN.md: arah visual UI REACTA

Ditulis dari jawaban Pino (2026-12-14). Pino yang menentukan arah, Claude hanya menuliskan.

## Arah dari Pino

| Hal | Pilihan Pino |
|---|---|
| Kesan | Gabungan dua kesan: **alat akademis** (menunjukkan cara model bekerja, dari pilih user, sesi, sampai cara angka dihitung) dan **app musik modern** yang enak dipandang. Referensi rasa: Spotify, YouTube Music (inspirasi, bukan tiruan) |
| Tema | **Gelap saja** (tanpa mode terang) |
| Warna aksen | **Ungu** |
| Font | **Inter** |
| Animasi | **Secukupnya** |
| Sidik jari lagu | **Dipakai**: pola visual tiap lagu digambar dari embedding asli lagu itu, diberi label bahwa ini bukan cover |
| Masalah UI lama | Monoton dan terlalu banyak teks |

Dial: ENERGY 2 / RHYTHM 2 / MOTION 2

## Turunan dari arah di atas

- **Teks sedikit, visual dulu.** Tiap tahap: judul + satu kalimat. Penjelasan akademis lengkap ada di bagian "Cara hitung" yang bisa dibuka.
- **Rasa app musik**: daftar rekomendasi berbentuk tracklist (peringkat, sidik jari, ID lagu, label ulang/baru, bar skor). Navigasi tahap seperti sidebar playlist, tombol maju/mundur tahap di bar bawah seperti player.
- **Rasa akademis**: rumus paper tampil jelas dengan nomor Eq., lalu angka user ini mengisi rumus tersebut. Warna BL / SPR / P tetap sama di semua tahap.
- **Ungu hanya untuk**: tahap aktif, aksi utama, dan fokus. Bukan untuk latar, glow, atau gradien di seluruh halaman.
- **Animasi secukupnya**: transisi antar tahap, bar yang terisi saat tahap dibuka. Dimatikan saat `prefers-reduced-motion`.
- **Data asli saja**: lagu ditampilkan dengan ID. Sidik jari berasal dari vektor embedding lagu, bukan gambar karangan.
- **Batas inspirasi**: tidak memakai logo, hijau khas Spotify, atau tata letak yang dijiplak.

## Catatan antislop

- Ungu di atas latar gelap termasuk pola R-01 (palet default AI). Pino memilih **tetap ungu** dengan batasan di atas (2026-12-14).
