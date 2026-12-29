# Replikasi REACTA + UI proses model

Replikasi model **REACTA** dari paper:

> Tran, Sguerra, Meseguer-Brocal, Briand, Moussallam. *"Beyond the past": Leveraging Audio and Human Memory for
> Sequential Music Recommendation.* RecSys '25, hlm. 509–514.
> Kode dan data resmi: https://github.com/deezer/recsys25-reacta

Project ini melatih dan mengevaluasi REACTA beserta baseline-nya (ACT-R-Repeat, ACT-R-BPR, PISA-U/P) pada **sampel
±2 % user** dataset Deezer. Ada juga aplikasi web untuk memilih user dan melihat setiap langkah perhitungan model,
mulai dari riwayat sesi sampai skor dan evaluasi, serta UI pemutar musik yang menampilkan hasil rekomendasinya.

Hasil lengkap dan perbedaannya dengan paper ada di [docs/RESULTS.md](docs/RESULTS.md). Semua keputusan yang tidak
tertulis di paper dicatat di [docs/DECISIONS.md](docs/DECISIONS.md). Cara sampling data dijelaskan di
[docs/SAMPLING.md](docs/SAMPLING.md).

## Isi folder

| Folder | Isi |
|---|---|
| `src/reacta/` | Kode inti: data, ACT-R, model (PISA, REACTA, baseline), training, evaluasi, trace |
| `scripts/` | Titik masuk, `01` sampai `05` untuk pipeline, `06` export trace, `07` chart EDA, `run_app.py` untuk aplikasi |
| `configs/` | Semua path dan hyperparameter (`data.yaml`, `model.yaml`, `train.yaml`, `app.yaml`) |
| `app/` | Aplikasi web (FastAPI + Jinja2, CSS/JS sendiri) dan API untuk `web/` |
| `web/` | UI pemutar musik (React + Vite) yang memakai API dari `app/` |
| `tests/` | Test, termasuk contoh hitung tangan dari presentasi (`test_toy_example.py`) |
| `docs/` | Skema data, sampling, chart EDA, keputusan, hasil, catatan UI |
| `data/`, `outputs/` | Data dan hasil training. **Tidak masuk git** (lihat bagian berikut) |

## 1. Instalasi

Butuh Python 3.10 atau lebih baru (dikembangkan dengan 3.12).

```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

`requirements.txt` memasang `torch` versi default. Untuk training di GPU, pasang `torch` versi CUDA sesuai petunjuk
di pytorch.org. Aplikasi web cukup memakai CPU.

## 2. Mendapatkan data

Ada tiga jalan. Pilih salah satu.

### Jalan A: hanya menjalankan aplikasi web (paling ringan)

Unduh `reacta-app-data.zip` (±700 MB) dari
[Google Drive](https://drive.google.com/drive/folders/1igj8C0SpizYbHXmmt33wWNKaclK78TBa?usp=sharing). Isinya hanya yang
dibutuhkan aplikasi:

| Isi zip | Keterangan |
|---|---|
| `data/processed/` (8 file) | Sesi, sampel, embedding, fitur audio, matriks F dan C, popularitas, `stats.json` |
| `outputs/checkpoints/reacta_P_seed2025.pt` | Model REACTA-P yang dipakai aplikasi (`configs/app.yaml`) |

1. Clone repo dan masuk ke foldernya:

```bash
git clone https://github.com/ZerefAintDie/sistem-rekomendasi.git
cd sistem-rekomendasi
```

2. Taruh `reacta-app-data.zip` di folder itu (root repo, sejajar dengan `README.md`), lalu ekstrak **di tempat**,
   jangan ke subfolder baru. Path di dalam zip sudah lengkap, jadi folder `data/processed/` dan
   `outputs/checkpoints/` terbentuk sendiri.

```bash
# Windows (PowerShell)
Expand-Archive reacta-app-data.zip -DestinationPath .
# Linux/macOS
unzip reacta-app-data.zip
```

3. Pasang dependensi (langkah 1) lalu jalankan aplikasi (langkah 5):

```bash
pip install -r requirements.txt
python scripts/run_app.py      # buka http://127.0.0.1:8000
```

Paket ini cukup untuk aplikasi, tapi tidak untuk evaluasi semua model (`05_evaluate.py` butuh checkpoint lain). Untuk
itu pakai Jalan B.

### Jalan B: pakai paket data lengkap yang sudah diproses

File `reacta_data.tar` (±1,8 GB, tidak ada di git, minta ke pemilik repo) berisi `data/sample`, `data/processed`,
`outputs/checkpoints`, dan `outputs/results`. Paket ini dibuat sebelum REACTA-P selesai dilatih, jadi checkpoint REACTA-P
tidak ada di dalamnya. Untuk menjalankan aplikasi, ekstrak juga zip dari Jalan A. Ekstrak di folder project:

```bash
tar -xf reacta_data.tar
```

Langkah 3 dan 4 hanya perlu kalau ingin mengulang training atau evaluasi.

### Jalan C: dari arsip asli

1. Unduh `deezer-recsys25.tar.gz` (±9,8 GB) dari Zenodo (record 17154089) ke `data/raw/`.
2. Jalankan:

```bash
python scripts/01_inspect_archive.py      # daftar isi arsip + skema Parquet -> docs/DATA_SCHEMA.md
python scripts/02_extract_sample.py       # sampel user -> data/sample/ + manifest.json
python scripts/03_preprocess.py           # sesi, urutan, split, matriks C, popularitas -> data/processed/
```

Arsip dibaca secara streaming, tidak diekstrak utuh. Aturan sampling ada di `configs/data.yaml`: user dipilih dengan
`hash(user_id, seed) % 1000 < 20`, lalu disaring yang punya minimal 50 sesi. Penjelasan lengkap ada di
[docs/SAMPLING.md](docs/SAMPLING.md).

## 3. Training (butuh GPU)

Training penuh dijalankan di GPU 32 GB. Di CPU bisa jalan, tetapi sangat lama.

Satu model:

```bash
python scripts/04_train.py --model pisa --variant P --grid          # grid PISA: lr dan λ terbaik
python scripts/04_train.py --model reacta --variant P --grid        # grid REACTA: β dan γ, memakai lr/λ dari grid PISA
python scripts/04_train.py --model reacta --variant P --seed 2025   # training final dengan parameter grid terbaik
```

Hasil grid tersimpan di `outputs/results/grid_<model>_<varian>.json` dan otomatis dipakai training final
(`--no-grid-params` untuk memakai nilai `train.yaml` saja).

`--model` bisa `pisa`, `reacta`, atau `actr_bpr`; `--variant` bisa `U` atau `P`. Checkpoint tersimpan di
`outputs/checkpoints/`, log di `outputs/logs/` kalau output diarahkan ke sana.

Semua model sekaligus (Linux):

```bash
bash scripts/run_experiments.sh
```

Script ini menjalankan tiga rantai training **paralel** di satu GPU. Di GPU 32 GB, cara ini kehabisan memori pada
REACTA-P. Kalau itu terjadi, jalankan model yang gagal satu per satu dengan perintah `04_train.py` di atas.

## 4. Evaluasi

```bash
python scripts/05_evaluate.py
```

Mengevaluasi semua checkpoint di data test dan menulis `docs/RESULTS.md`. Isi `docs/RESULTS_NOTES.md` ditempel otomatis
di akhirnya.

## 5. Aplikasi web

```bash
python scripts/run_app.py               # buka http://127.0.0.1:8000
python scripts/run_app.py --port 8010   # kalau port 8000 sedang dipakai
```

Aplikasi butuh `data/processed/` dan checkpoint di `configs/app.yaml` (default `reacta_P_seed2025.pt`). Model dan data
dimuat sekali saat aplikasi mulai. Selama proses itu halaman menampilkan status memuat. Kalau checkpoint belum ada,
halaman menampilkan pesan bahwa model belum dilatih.

Alur di aplikasi: **Pilih user → Riwayat sesi → Komponen ACT-R → PISA → Lagu baru (audio → f → g) → Skor & ranking →
Evaluasi**. Ada juga contoh hitung tangan 4 lagu (A, B, C, D) yang angkanya sama dengan slide presentasi.

Data tidak memuat judul lagu, nama artis, atau nama user. Nama yang tampil di aplikasi adalah **nama samaran fiktif** dari
`app/aliases.py`, dan ID asli selalu tampil di sampingnya. Untuk menampilkan ID saja, ubah `aliases.enabled` menjadi
`false` di `configs/app.yaml`.

Contoh sesi yang bagus untuk demo (REACTA-P): user 422, sesi 287 (8 dari 10 lagu tertebak). Banyak sesi lain punya
nilai 0 karena metrik di aplikasi dihitung untuk satu sesi saja. Rata-rata keseluruhan ada di `docs/RESULTS.md`.

### UI pemutar musik (React + Vite)

Folder `web/` berisi UI kedua yang tampil seperti app musik: pilih user dan sesi, klik Login, lalu model menghitung dan
menampilkan beranda serta playlist Discover Weekly (30 lagu). Backend-nya tetap FastAPI di atas, jadi jalankan keduanya di
dua terminal. Butuh Node.js 20.19 atau lebih baru.

```bash
python scripts/run_app.py               # terminal 1, backend di port 8000
cd web && npm install && npm run dev    # terminal 2, buka http://127.0.0.1:5173
```

Kalau backend memakai port lain, buat file `web/.env.local` berisi `VITE_BACKEND=http://127.0.0.1:8010`. Perbandingan
model di panel kanan dibaca dari `docs/RESULTS.md`.

## 6. Export trace (opsional)

```bash
python scripts/06_export_traces.py --n-users 20
```

Menyimpan trace JSON untuk 20 user test (sesi target terakhir tiap user) dan contoh hitung tangan ke `outputs/traces/`,
beserta `index.json`. Aplikasi tidak membutuhkan file ini karena trace dihitung langsung. File ini berguna sebagai
lampiran atau untuk diperiksa manual.

## 7. Chart EDA (opsional)

```bash
python scripts/07_eda.py
```

Membuat enam chart sampel data ke `docs/eda/`: hasil sampling, sesi per user, sesi per bulan, jam mendengar, popularitas
lagu, dan lagu ulang. Butuh `data/sample/` dan `data/processed/` (Jalan B atau C). Chart yang sudah jadi ada di repo.

## Lisensi data

Paket data di Google Drive adalah turunan dari
[Deezer-RecSys25 organic listening events dataset](https://zenodo.org/records/17154089) (Tran dkk., 2025) dengan lisensi
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/): wajib mencantumkan sumber dan tidak untuk keperluan
komersial. Perubahan dari data asli: diambil ±2 % user, disaring minimal 50 sesi, lalu diolah menjadi fitur untuk model.

## Batasan

- Hanya ±2 % user dan minimal 50 sesi per user (kode resmi memakai 300), jadi angka absolut berbeda dari paper.
  Perbedaannya dibahas di `docs/RESULTS.md`.
- Grid search memakai versi kecil dari grid paper (lihat `configs/train.yaml`).
- Rata-rata ± std dari 3 seed (paper: 5).
