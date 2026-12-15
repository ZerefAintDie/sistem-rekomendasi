# CLAUDE.md: Replikasi REACTA + UI yang bisa dilihat prosesnya

File ini adalah pegangan utama untuk Claude Code di project ini. Baca seluruhnya sebelum menulis kode. Kalau ada yang bertentangan dengan permintaan Pino di sesi, ikuti Pino.

## 1. Tujuan project

Mereplikasi (tanpa menambah kebaruan) model **REACTA** dari paper:

> Tran, Sguerra, Meseguer-Brocal, Briand, Moussallam. *"Beyond the past": Leveraging Audio and Human Memory for Sequential Music Recommendation.* RecSys '25, hlm. 509–514.
> Kode & data resmi: https://github.com/deezer/recsys25-reacta (dataset di Zenodo, record 17154089, satu file `deezer-recsys25.tar.gz` ±9,8 GB).

Output akhir:
1. Pipeline Python modular (satu file `.py` per fungsi/kegunaan) yang melatih dan mengevaluasi REACTA pada **sampel** dataset Deezer.
2. **Aplikasi web dengan UI** yang bisa dipakai pengguna untuk memilih user, melihat rekomendasi sesi berikutnya, dan **melihat seluruh proses perhitungan di dalam model** (non-blackbox), bukan hanya hasil akhirnya.

Bukan tujuan: memperbaiki model, menambah fitur baru ke metode, atau mengejar angka paper persis (data kita hanya sampel).

## 2. Cara kerja Claude di project ini

- Bahasa komunikasi dengan Pino: **bahasa Indonesia sederhana, singkat, langsung ke inti**. Nama variabel, fungsi, dan komentar kode: bahasa Inggris.
- Kerjakan per fase (Bagian 9). Jangan lompat ke UI sebelum pipeline model lulus test.
- Setiap detail yang **tidak ditulis di paper** jangan dikarang diam-diam. Cek dulu kode resmi di GitHub. Kalau tetap tidak jelas, pakai default di Bagian 7 dan catat di `docs/DECISIONS.md` (satu baris: keputusan, alasan, sumber).
- Reproducibility: semua random pakai seed dari config. Semua path dan hyperparameter dari `configs/*.yaml`, tidak di-hardcode.
- File data besar (`data/raw`, `data/interim`) dan checkpoint tidak masuk git.
- Sebelum bilang suatu tahap selesai: jalankan script-nya dan test yang terkait, laporkan hasilnya (angka, bukan klaim).

## 3. Ringkasan metode (yang harus direplikasi)

Notasi: user `u`, lagu `v`, sesi `s_l`. Tiap user punya urutan `L = 30` sesi, target = sesi ke-31. Tiap sesi dipotong ke `K = 10` lagu pertama.

### 3.1 Komponen ACT-R
- **Base-level (Eq. 1)**: `BL_v = softmax( Σ_k (t_s − t_k)^(−α) )`, `α = 0.5`. `t_s` = waktu mulai sesi, `t_k` = waktu-waktu lagu `v` pernah didengar sebelum `t_s`. Softmax atas lagu-lagu dalam sesi.
- **Spreading (Eq. 2)**: `SPR_v = Σ_{v' ∈ s_{l−1}} C[v', v]`.
  - `F[i, j]` = berapa kali lagu `j` muncul di sesi tepat sebelum sesi yang berisi lagu `i`.
  - `D` = diagonal, `D_ii = Σ_j F_ij`. `C = D^(−1/2) F D^(−1/2)`.
- **Partial matching (Eq. 3)**: `P_v = Σ_{v' ∈ s_{l−1}} m_vᵀ m_v'` (embedding SVD).

### 3.2 PISA (basis REACTA)
- **Embedding sesi (Eq. 4–5)**: `m_s = Σ_{v ∈ s} w_v m_v`, `w_v ∝ w_BL·BL_v + w_SPR·SPR_v + w_P·P_v`, `w_v ≥ 0`, `Σ w_v = 1`. `w_BL, w_SPR, w_P` dipelajari.
- **Embedding user (Eq. 6)**: `m_u = β·m_short + (1 − β)·m_long`.
  - `m_short`: Transformer (B = 2 blok, H = 2 head, positional embedding yang dipelajari) atas urutan embedding sesi, ambil output posisi terakhir.
  - `m_long`: preferensi jangka panjang. Paper REACTA tidak merinci. Ikuti paper PISA asli (arXiv 2408.16578): rata-rata berbobot `BL` dari embedding lagu riwayat dengan `BL` tertinggi (top-20). Verifikasi di kode resmi.
  - `β ∈ [0, 1]` dari FFN satu lapis atas `[m_short ; m_long]` (default: sigmoid, catat sebagai asumsi).

### 3.3 Tambahan REACTA
- **Audio encoder `f`**: FFN 2 lapis, `a_v ∈ R^{d'}` → `f(a_v) ∈ R^{d}`, `d = 128`.
- **Prediktor ACT-R `g`**: FFN 2 lapis, input `[f(a_v) ; m_{u,l}]` (panjang `2d`), output `[BL̂_v ; SPR̂_v]`. `m_{u,l}` = embedding user dari PISA memakai `l` sesi pertama saja.
- **Skor (Eq. 7)**: `r(v) = BL_v + SPR_v + P_v`, dengan `P_v = m_uᵀ m_v`.
  - Lagu yang ada di riwayat user: `BL`, `SPR` dihitung langsung dengan rumus ACT-R.
  - Lagu yang belum pernah didengar user: `BL`, `SPR` diganti `BL̂`, `SPR̂` dari `g`.
- **Training (Eq. 8)**: `L = L_PISA + β·L_Enc + γ·L_ACTR` (β, γ di sini bobot loss, beda dengan β PISA).
  - Untuk tiap urutan, buat sub-urutan `l = 1..L−1`. Positif = lagu di `s_{l+1}`, negatif `o_{l+1}` = `K` lagu dari `V \ s_{l+1}`.
  - `L_PISA = λ Σ ln(1 + e^{−(m_{u,l}ᵀm_v − m_{u,l}ᵀm_v')}) + (1−λ) Σ (1 − m_{u,l}ᵀ m_{s_{l+1}})`.
  - `L_Enc = Σ ln(1 + e^{−(f(a_v)ᵀm_v − f(a_v)ᵀm_v')})`.
  - `L_ACTR = Σ_{v ∈ s_{l+1}} ‖ g([f(a_v); m_{u,l}]) − [BL_v ; SPR_v] ‖²`.
- **Varian**: REACTA-U (negatif uniform), REACTA-P (negatif berbasis popularitas).

### 3.4 Setup eksperimen paper
- Adam, batch 512, maksimal 100 epoch, `d = 128`, `α = 0.5`, `L = 30`, `B = 2`, `H = 2`.
- Grid search di validasi: lr ∈ {0.0002, 0.0005, 0.00075, 0.001}, λ ∈ {0.0, 0.3, 0.5, 0.8, 0.9, 1.0}, β, γ ∈ {0.2, 0.4, 0.6, 0.8, 1.0}.
- Split: 20 urutan terakhir tiap user, acak 10 validasi + 10 test. Tiap urutan: 30 sesi diamati, sesi ke-31 ditebak, top-`K = 10`.
- Metrik (8): Recall, NDCG, Recall_Rep, NDCG_Rep, Recall_Exp, NDCG_Exp, RepBias (rasio repeat rekomendasi − rasio repeat ground truth; ideal 0), PopBias (median rank popularitas lagu dalam sesi yang direkomendasikan).
- Baseline: ACT-R-Repeat, ACT-R-BPR, PISA-U, PISA-P.

Angka acuan paper (Tabel 1, data penuh), hanya untuk pembanding arah, bukan target:

| Model | NDCG | NDCG_Exp | Recall_Exp | RepBias | PopBias |
|---|---|---|---|---|---|
| ACT-R-Repeat | 10.74 | 0.00 | 0.00 | 16.21 | 28.05 |
| ACT-R-BPR | 7.41 | 1.78 | 2.59 | −21.28 | 6.46 |
| PISA-U | 8.34 | 2.01 | 2.89 | 1.87 | 27.88 |
| PISA-P | 8.88 | 2.36 | 3.34 | 1.48 | 25.54 |
| REACTA-U | 8.56 | 2.65 | 3.71 | 0.33 | 27.20 |
| REACTA-P | 9.35 | 3.30 | 4.52 | 0.09 | 23.96 |

Yang diharapkan dari replikasi sampel: **urutan relatif** di kolom eksplorasi (REACTA > PISA > ACT-R-BPR > ACT-R-Repeat = 0) dan RepBias REACTA paling dekat 0. Angka absolut boleh berbeda.

## 4. Data dan strategi sampling

Dataset 9,8 GB `.tar.gz` terlalu besar untuk dipakai utuh. Aturan:

1. **Jangan ekstrak seluruh arsip sembarangan.** Langkah pertama: `scripts/01_inspect_archive.py` membaca arsip secara streaming (`tarfile` mode `r|gz`) dan mencatat daftar file + ukurannya ke `docs/DATA_SCHEMA.md`. Untuk file Parquet, catat nama kolom, tipe, jumlah baris (dari metadata Parquet), dan 5 baris contoh.
2. Nama kolom, dimensi embedding, dan apakah sesi sudah ada di data **belum diketahui** (tidak ditulis di paper). Semua modul data membaca nama kolom dari `configs/data.yaml` yang diisi setelah langkah 1. Jangan menebak nama kolom di kode.
3. **Sampling user** (`scripts/02_extract_sample.py`):
   - Ekstrak hanya file yang dibutuhkan (log, embedding SVD, embedding audio).
   - Pilih user secara deterministik: `hash(user_id) % 1000 < sample_permille` (default 20, artinya ±2% user), lalu filter user yang punya cukup sesi (minimal `L + 1 + 19 = 50` sesi agar bisa diambil 20 urutan).
   - Batas atas default: 20.000 user. Bisa diturunkan lewat config kalau RAM/GPU terbatas.
   - Katalog lagu tetap 50.000 lagu (embedding semua lagu dipertahankan) supaya kandidat rekomendasi sama dengan paper.
   - Simpan ke `data/sample/*.parquet` + `data/sample/manifest.json` (seed, jumlah user, jumlah event, tanggal).
4. Kalau data belum berbentuk sesi: sesi dibentuk dengan aturan dari kode resmi. Kalau tidak ada, default: jeda > 30 menit memulai sesi baru (catat sebagai asumsi).
5. Data hanya berisi **ID** lagu dan user, tanpa judul. **Jangan mengarang judul lagu asli, nama artis, atau cover.** Pengecualian (keputusan Pino, 2026-12-15): UI boleh menampilkan **nama samaran fiktif** dari `app/aliases.py` selama ID asli tetap tampil di sampingnya, ada label jelas bahwa itu nama samaran, dan bisa dimatikan. Model, trace, dan data tetap memakai ID.

## 5. Struktur project

```
reacta-replication/
├── CLAUDE.md                     # file ini
├── DESIGN.md                     # arah visual UI, ditulis dari jawaban Pino (lihat Bagian 8)
├── README.md                     # cara install & menjalankan (dibuat di fase akhir)
├── requirements.txt
├── configs/
│   ├── data.yaml                 # path, nama kolom, aturan sampling & sesi
│   ├── model.yaml                # d, B, H, α, L, K, ukuran hidden f & g
│   └── train.yaml                # lr, batch, epoch, λ, β, γ, seed, varian U/P, grid
├── data/                         # tidak masuk git
│   ├── raw/                      # arsip asli (tar.gz)
│   ├── interim/                  # hasil ekstrak terpilih
│   ├── sample/                   # parquet sampel + manifest.json
│   └── processed/                # urutan, split, matriks C, popularitas, tensor siap latih
├── docs/
│   ├── DATA_SCHEMA.md            # hasil inspeksi arsip
│   ├── DECISIONS.md              # semua asumsi & keputusan di luar paper
│   └── RESULTS.md                # tabel hasil eksperimen vs paper
├── src/reacta/
│   ├── __init__.py
│   ├── config.py                 # load & validasi yaml -> dataclass
│   ├── utils/
│   │   ├── seed.py               # set seed python/numpy/torch
│   │   ├── io.py                 # baca/tulis parquet, npz, json
│   │   └── logging.py            # logger seragam
│   ├── data/
│   │   ├── inspect_archive.py    # streaming list isi tar.gz + skema parquet
│   │   ├── extract_sample.py     # ekstrak file terpilih + sampling user deterministik
│   │   ├── sessionize.py         # event -> sesi (atau pakai sesi bawaan), potong K lagu
│   │   ├── sequences.py          # sesi -> urutan 31 sesi, 20 urutan terakhir/user, split val/test
│   │   ├── cooccurrence.py       # F (sparse) dari data latih saja -> D -> C
│   │   ├── popularity.py         # hitung & rank popularitas lagu (untuk PopBias & negatif P)
│   │   ├── embeddings.py         # load M (SVD) & A (audio), mapping track_id -> index
│   │   └── torch_dataset.py      # Dataset/DataLoader: sub-urutan l=1..L-1, positif & negatif
│   ├── actr/
│   │   ├── base_level.py         # Eq. 1 (raw sum + softmax), vectorized + versi per-lagu untuk trace
│   │   ├── spreading.py          # Eq. 2 dari matriks C
│   │   └── partial_matching.py   # Eq. 3 dan P = m_uᵀ m_v
│   ├── models/
│   │   ├── session_embedding.py  # Eq. 4–5, bobot w_BL, w_SPR, w_P yang dipelajari
│   │   ├── user_embedding.py     # m_short (Transformer), m_long, β, Eq. 6
│   │   ├── pisa.py               # gabungan session + user embedding (PISA-U/P)
│   │   ├── audio_encoder.py      # f: FFN 2 lapis
│   │   ├── actr_predictor.py     # g: FFN 2 lapis -> [BL̂, SPR̂]
│   │   ├── reacta.py             # model utuh + skor Eq. 7 untuk seluruh katalog
│   │   └── baselines/
│   │       ├── actr_repeat.py    # hanya lagu ulang, skor ACT-R
│   │       └── actr_bpr.py       # ACT-R + BPR untuk lagu baru
│   ├── training/
│   │   ├── negative_sampling.py  # uniform (U) dan popularity-based (P)
│   │   ├── losses.py             # L_PISA, L_Enc, L_ACTR, total Eq. 8
│   │   ├── trainer.py            # loop latih, early stopping di validasi, simpan checkpoint
│   │   └── grid_search.py        # grid lr/λ/β/γ (bisa versi kecil untuk sampel)
│   ├── evaluation/
│   │   ├── metrics.py            # 8 metrik
│   │   └── evaluate.py           # jalankan semua model di test, rata-rata ± std dari n run
│   └── explain/
│       ├── trace_schema.py       # dataclass Trace (lihat Bagian 6)
│       ├── tracer.py             # jalankan inferensi 1 user & rekam semua nilai antara
│       └── toy_example.py        # contoh kecil 4 lagu (A, B, C, D) dengan angka dari slide
├── scripts/                      # titik masuk, dijalankan berurutan
│   ├── 01_inspect_archive.py
│   ├── 02_extract_sample.py
│   ├── 03_preprocess.py          # sesi, urutan, split, F/C, popularitas
│   ├── 04_train.py               # --model reacta|pisa|actr_bpr --variant U|P
│   ├── 05_evaluate.py            # tabel hasil -> docs/RESULTS.md
│   ├── 06_export_traces.py       # simpan trace contoh user untuk UI (json)
│   └── run_app.py                # menjalankan aplikasi UI
├── app/
│   ├── main.py                   # FastAPI app, mount static & templates
│   ├── routes.py                 # halaman & endpoint JSON trace
│   ├── services.py               # load model + data sekali, panggil tracer
│   ├── templates/                # Jinja2: base.html + satu partial per tahap proses
│   └── static/
│       ├── css/app.css
│       └── js/app.js             # interaksi langkah, tanpa framework berat
├── tests/
│   ├── test_toy_example.py       # angka hitung tangan harus sama (Bagian 10)
│   ├── test_actr.py              # BL/SPR/P kasus tepi (lagu tanpa riwayat, sesi pertama)
│   ├── test_metrics.py           # recall/ndcg/RepBias/PopBias dengan kasus kecil
│   ├── test_shapes.py            # dimensi tensor tiap modul
│   └── test_no_leakage.py        # F/C & popularitas tidak memakai sesi target/test
└── outputs/                      # tidak masuk git
    ├── checkpoints/
    ├── results/
    └── traces/
```

Aturan file: satu file satu tanggung jawab. Fungsi murni (tanpa side effect) di `src/`, side effect (baca arsip, tulis file) di `scripts/`. Script hanya merangkai fungsi dari `src/`.

## 6. Non-blackbox: Trace

Inti aplikasi adalah objek **Trace** yang dihasilkan `explain/tracer.py` untuk satu user dan satu urutan. UI hanya menampilkan isi Trace, tidak menghitung ulang.

Isi Trace, berurutan sesuai alur model:

1. **Input**: 30 sesi user (ID lagu, waktu), sesi target (ground truth, hanya untuk evaluasi), jumlah event sebelum/sesudah filter.
2. **ACT-R per lagu riwayat**: nilai mentah `Σ(t_s − t_k)^(−α)` beserta daftar `t_k`, hasil softmax `BL`; `SPR` beserta entri `C[v', v]` yang dijumlahkan; `P` beserta dot product per pasangan.
3. **PISA, embedding sesi**: untuk tiap sesi, `w_BL, w_SPR, w_P` yang dipelajari, bobot `w_v` tiap lagu, vektor `m_s`.
4. **PISA, embedding user**: attention weights Transformer (per head, per posisi sesi), `m_short`, `m_long` (+ lagu top-20 yang membentuknya), `β`, `m_u`.
5. **Jalur lagu baru**: untuk kandidat lagu baru teratas, `a_v` (ringkas), `f(a_v)`, kemiripan `f(a_v)` vs `m_v` asli, input `g`, output `BL̂`, `SPR̂`.
6. **Skor**: untuk top-N kandidat, `BL`, `SPR`, `P`, sumber `BL/SPR` (riwayat atau tebakan `g`), total `r(v)`, ranking.
7. **Output & evaluasi**: top-10, tanda ulang/baru, cocok dengan ground truth atau tidak, Recall, NDCG, Rep/Exp, RepBias, PopBias untuk urutan ini.

Vektor 128 dimensi ditampilkan ringkas (norma, kemiripan kosinus, atau strip nilai), dengan opsi lihat angka lengkap. Trace juga bisa dibuat dari `toy_example.py`, sehingga pengguna bisa mencocokkan dengan hitungan tangan di slide presentasi.

## 7. Keputusan yang belum dijelaskan paper (default + wajib dicek)

Cek dulu di https://github.com/deezer/recsys25-reacta. Kalau kode resmi menjawab, ikuti kode resmi dan catat di `docs/DECISIONS.md`.

| Hal | Default kalau tidak ketemu |
|---|---|
| Nama kolom & format data | Isi dari hasil `01_inspect_archive.py`, jangan menebak |
| Definisi sesi | Pakai sesi bawaan data; kalau tidak ada, jeda > 30 menit |
| Normalisasi `w_v` (Eq. 5) | Softmax atas lagu dalam sesi |
| Normalisasi `BL` saat skor akhir | Softmax atas lagu-lagu riwayat user pada waktu sesi target |
| `m_long` | Ikuti paper PISA: rata-rata berbobot BL dari top-20 lagu riwayat |
| Aktivasi `β` | Sigmoid |
| Ukuran hidden `f` dan `g`, aktivasi | Hidden 256, ReLU |
| Target `L_ACTR` untuk lagu di `s_{l+1}` yang tidak punya riwayat (BL/SPR tidak terdefinisi) | Di-mask (tidak ikut loss); catat jumlahnya |
| Distribusi negatif varian P | Proporsional terhadap frekuensi dengar di data latih |
| ACT-R-BPR | Ikuti Moscati et al.; boleh dikerjakan terakhir |
| Jumlah run untuk ± std | 3 run dengan seed berbeda (paper: 5) |
| Grid search | Versi kecil di sampel, catat grid yang dipakai |

Anti-leakage: `F/C`, popularitas, dan statistik lain hanya dari sesi yang diamati (bukan sesi ke-31 di validasi/test).

## 8. UI: aturan desain (antislop)

Pino meminta UI memakai skill **antislop**, dengan mode **during** (aturan dipakai sejak perencanaan sampai implementasi). Untuk pekerjaan UI, muat skill `antislop` (core), lalu `antislop-ui`, `antislop-copywriting`, `antislop-human`, dan `antislop-layoutmobile` sesuai tugasnya. Umumkan sekali: `antislop active: during (session override).` sebelum edit UI pertama.

Urutan kerja UI:
1. **Arah desain dulu (R-37).** `DESIGN.md` belum ada. Sebelum menulis UI, tanyakan ke Pino: identitas/kesan yang diinginkan, palet, tipografi, mood, dan terang/gelap. Pino yang menentukan, Claude hanya menuliskan ke `DESIGN.md`. Jangan mengarang arah sendiri. Kalau Pino memilih melewati langkah ini, beri label "draft without direction" dengan dial ENERGY 1 / RHYTHM 1 / MOTION 1.
2. Nyatakan **Design Read** satu baris dan tiga dial (ENERGY / RHYTHM / MOTION) sebelum membangun.
3. Bangun, lalu jalankan **Delivery Gate** antislop dan laporkan PASS/FAIL dengan bukti klik per elemen.

Ketentuan isi khusus project ini:
- Alur aplikasi mengikuti alur model, bertahap: **Pilih user → Riwayat sesi → Komponen ACT-R → PISA → Lagu baru (audio → f → g) → Skor & ranking → Evaluasi**. Pengguna bisa maju/mundur per tahap dan membuka detail angka di tiap tahap.
- Setiap angka yang tampil berasal dari Trace (data nyata model) atau contoh mainan yang diberi label jelas "contoh hitung tangan". Tidak ada statistik, testimoni, atau klaim karangan (R-17, R-36, R-38).
- Track dan user ditampilkan dengan ID asli. Nama samaran fiktif (Bagian 4.5) boleh tampil di sampingnya dengan label "nama samaran"; tanpa cover karangan.
- Wajib ada state kosong, loading, dan error (misalnya model belum dilatih, user tidak punya cukup sesi, trace gagal dibuat).
- Bisa dipakai dengan keyboard, fokus terlihat, kontras WCAG AA, rapi di layar HP.
- Tidak ada tombol mati: setiap kontrol punya aksi nyata.
- Bahasa UI: Indonesia. Tanpa em dash di teks UI.

Stack UI: **FastAPI + Jinja2 + CSS/JS sendiri** (bukan Streamlit), supaya tata letak, fokus keyboard, dan tema bisa dikendalikan penuh. Grafik sederhana (bar komposisi skor, heatmap attention) digambar sebagai SVG di template, tanpa library grafik berat. `scripts/run_app.py` menjalankan `uvicorn app.main:app`. Model dan data dimuat sekali saat startup.

## 9. Rencana kerja per fase

| Fase | Isi | Selesai jika |
|---|---|---|
| 0. Setup | `requirements.txt`, struktur folder, config loader, seed | `pytest` jalan (meski test masih sedikit) |
| 1. Data | Inspeksi arsip, `DATA_SCHEMA.md`, isi `configs/data.yaml`, ekstrak sampel | Manifest sampel ada, jumlah user/event tercatat |
| 2. Preprocess | Sesi, urutan 31 sesi, split val/test, F/C, popularitas | `test_no_leakage.py` lulus, statistik sampel dicatat (termasuk RepRatio-GT) |
| 3. ACT-R | `actr/*` + baseline ACT-R-Repeat | `test_toy_example.py` & `test_actr.py` lulus, ACT-R-Repeat punya NDCG_Exp = 0 |
| 4. PISA | session/user embedding, loss PISA, trainer | PISA-U/P terlatih, metrik di atas ACT-R-BPR/acak pada eksplorasi |
| 5. REACTA | `f`, `g`, loss Eq. 8, skor Eq. 7 | REACTA-U/P terlatih, hasil di `RESULTS.md` |
| 6. Evaluasi | 8 metrik, n run, tabel vs paper | `RESULTS.md` berisi tabel + catatan perbedaan |
| 7. Trace | `explain/*`, export trace contoh | Trace toy example cocok dengan angka slide, trace user nyata lengkap 7 bagian |
| 8. UI | `DESIGN.md` dari Pino, FastAPI app, semua tahap | Delivery Gate antislop PASS dengan bukti |
| 9. Rapikan | README, cara menjalankan dari nol | Orang lain bisa menjalankan dari arsip sampai UI |

## 10. Test acuan: contoh hitung tangan

`tests/test_toy_example.py` memakai contoh dari presentasi kelompok. Fungsi ACT-R harus menghasilkan angka ini (toleransi 1e-3). Bobot `w_BL=0.5, w_SPR=0.3, w_P=0.2` di contoh ini diberikan, bukan dilatih, dan normalisasinya pembagian dengan jumlah.

- Sesi: `s1 (t=1) = {A, C}`, `s2 (t=4) = {A, B}`, `s3 (t=9) = {A, B}`. Embedding: `m_A=[0.8,0.1,0.1]`, `m_B=[0.5,0.5,0.0]`, `m_C=[0.1,0.2,0.9]`, `m_D=[0.7,0.4,0.2]`.
- `F = [[2,1,1],[1,2,0],[1,0,1]]` (urutan A, B, C) → `D = diag(4,3,2)` → `C_AA=0.500, C_AB=0.289, C_AC=0.354, C_BA=0.289, C_BB=0.667, C_BC=0`.
- Di `t=9`: BL mentah `A=0.801, B=0.447` → softmax `0.587, 0.413`. `SPR_A=0.789, SPR_B=0.956`. `P_A=1.11, P_B=0.95`. `w_A=0.524, w_B=0.476`. `m_s3=[0.657, 0.290, 0.052]`.
- Di `t=10`: softmax BL `A=0.510, B=0.365, C=0.125`. `SPR_C=0.354`. Dengan `m_u≈[0.6,0.3,0.1]`: `P_A=0.52, P_B=0.45, P_C=0.21, P_D=0.56`.
- Dengan `BL̂_D=0.20, SPR̂_D=0.30`: skor `A=1.819, B=1.771, D=1.060, C=0.689`.
- Evaluasi (GT `{A, D}`): `Recall@2=0.50, NDCG@2=0.613, NDCG@3=0.920, NDCG_Exp@3=0.50, RepBias@2=+50, RepBias@3=+16.7`.

Catatan: contoh ini memakai `F` ilustrasi (mewakili data semua user), jadi `F` tidak diturunkan dari tiga sesi di atas. Test cukup memberi `F` langsung.

## 11. Perintah yang sering dipakai

```bash
pip install -r requirements.txt
python scripts/01_inspect_archive.py --archive data/raw/deezer-recsys25.tar.gz
python scripts/02_extract_sample.py --config configs/data.yaml
python scripts/03_preprocess.py --config configs/data.yaml
python scripts/04_train.py --model reacta --variant P --config configs/train.yaml
python scripts/05_evaluate.py --config configs/train.yaml
python scripts/06_export_traces.py --n-users 20
python scripts/run_app.py            # buka http://127.0.0.1:8000
pytest -q
```

Dependensi utama: `numpy`, `pandas`, `pyarrow`, `scipy` (matriks sparse), `torch`, `pyyaml`, `tqdm`, `fastapi`, `uvicorn`, `jinja2`, `pytest`.
