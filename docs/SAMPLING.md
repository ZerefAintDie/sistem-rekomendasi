# Cara Kerja Sampling Dataset

Kami memakai 2% user dari dataset Deezer. Riwayat setiap user yang terpilih diambil utuh.

## 1. Kenapa perlu sampling

| Data asli | Ukuran |
|---|---|
| Arsip `deezer-recsys25.tar.gz` | 9,8 GB |
| Data sesi setelah dibuka | 17,6 GB, 500 file |
| Jumlah event (satu lagu diputar satu kali) | 893.222.300 |
| Katalog lagu | 50.000 |

Data sesi yang sudah dibuka tidak muat di disk kami, yang saat itu hanya punya sisa sekitar 8 GB.

## 2. Alur sampling

```
Arsip 9,8 GB
   │  baca satu file sesi di memori, tanpa ekstrak ke disk
   ▼
Hitung hash setiap user_id
   │  simpan baris kalau hash % 1000 < 20
   ▼
Sampel 2%: 80.018 user
   │  buang user dengan kurang dari 50 sesi
   ▼
Data yang dipakai: 9.786 user
```

### Langkah 1: baca arsip secara streaming

Script membuka file sesi satu per satu di memori, menyimpan baris milik user terpilih, lalu lanjut ke file berikutnya. Arsip tetap diunduh dan dibaca sampai habis, tetapi hanya hasil sampel yang ditulis ke disk.

### Langkah 2: pilih user dengan hash

```
hash(user_id, seed) % 1000 < 20        seed = 101
```

Hash mengubah `user_id` menjadi angka yang tampak acak. Sisa bagi 1000 selalu bernilai 0 sampai 999. Kami mengambil nilai 0 sampai 19, yaitu 20 dari 1000 kemungkinan, atau sekitar 2%.

Contoh dari data kami:

| user_id | hash % 1000 | Hasil |
|---|---|---|
| 2938732 | 9 | Diambil |
| 422 | 12 | Diambil |
| 2611197 | 334 | Dilewati |
| 3697210 | 503 | Dilewati |

### Langkah 3: buang user yang sesinya terlalu sedikit

Setiap user harus punya minimal 50 sesi:

| Kebutuhan | Jumlah sesi |
|---|---|
| Sesi yang diamati model | 30 |
| Sesi target yang ditebak | 1 |
| Tambahan supaya ada 20 urutan (10 validasi, 10 test) | 19 |
| **Total** | **50** |

## 3. Hasil

| Tahap | Event | Sesi | User |
|---|---|---|---|
| Data asli | 893.222.300 | tidak dihitung | tidak dihitung |
| Sampel 2% user | 17.838.380 (2,0%) | 1.783.838 | 80.018 |
| Minimal 50 sesi | 9.817.160 (1,1%) | 981.716 | 9.786 |

Katalog lagu tidak ikut disampling. Semua 50.000 lagu tetap menjadi kandidat rekomendasi, sama seperti di paper.

![Jumlah event dari data asli sampai data yang dipakai](eda/01_sampling.png)

![Sebaran jumlah sesi per user](eda/02_sesi_per_user.png)

## 4. Alasan pilihan kami

| Pertanyaan | Jawaban |
|---|---|
| Kenapa memilih user, bukan baris acak? | ACT-R menghitung ingatan dari semua waktu sebuah lagu pernah didengar. Kalau baris diacak, riwayat itu bolong dan nilainya salah. |
| Kenapa memakai hash, bukan fungsi acak biasa? | Data satu user bisa tersebar di banyak file. Hash memberi keputusan yang sama untuk user yang sama di setiap file, tanpa perlu daftar semua user lebih dulu. |
| Apakah hasilnya bisa diulang? | Bisa. Dengan seed 101, user yang terpilih selalu sama. |

## 5. Batasan

- Filter minimal 50 sesi hanya meloloskan 12,2% user sampel, jadi data latih condong ke user yang aktif.
- Kode resmi paper memakai minimal 300 sesi. Di sampel kami hanya 119 user yang memenuhi syarat itu, jadi batasnya kami turunkan ke 50.
- Karena data dan batasnya berbeda, angka hasil kami tidak bisa disamakan langsung dengan angka di paper.

## 6. Ringkasan untuk slide

**Judul:** Sampling: 2% user, riwayat tetap utuh

- Arsip 9,8 GB dibaca secara streaming, tanpa ekstrak ke disk
- User dipilih dengan `hash(user_id, seed) % 1000 < 20`
- Hanya user dengan minimal 50 sesi yang dipakai
- Dari 893,2 juta event menjadi 9,8 juta event dari 9.786 user
- Semua 50.000 lagu tetap menjadi kandidat

**Catatan pembicara:** "Data aslinya hampir 900 juta event, jadi kami mengambil 2% user. Yang kami pilih adalah user, bukan baris acak, karena ACT-R butuh riwayat mendengar yang lengkap. Pemilihannya memakai hash supaya hasilnya selalu sama kalau diulang. Setelah itu kami hanya memakai user yang punya minimal 50 sesi, karena model butuh 30 sesi untuk diamati, satu sesi untuk ditebak, dan sisanya untuk evaluasi."

## Sumber

| Isi | File |
|---|---|
| Kode sampling | `src/reacta/data/extract_sample.py`, `scripts/02_extract_sample.py` |
| Filter minimal sesi | `scripts/03_preprocess.py` |
| Pengaturan (2%, seed, batas sesi) | `configs/data.yaml` |
| Angka hasil | `data/sample/manifest.json`, `data/processed/stats.json` |
| Chart | `scripts/07_eda.py` |
