# DECISIONS: keputusan di luar paper

Satu baris per keputusan: **keputusan**, alasan, sumber. "Resmi" = kode https://github.com/deezer/recsys25-reacta (commit yang di-clone 2026-12-09, folder `external/`).

## Data dan sampling

| Keputusan | Alasan | Sumber |
|---|---|---|
| Sampling dilakukan streaming dari arsip tanpa mengekstrak file sesi | Data sesi 17,6 GB setelah dekompresi, disk kosong hanya ±8 GB | `docs/DATA_SCHEMA.md` |
| Hash user: finaliser splitmix64 atas (user_id + seed · 0x9E3779B97F4A7C15) mod 2^64, lalu % 1000 < 20 (rumus persis direkonstruksi 2026-12-12: lolos untuk 100 % user di sampel) | `hash()` Python untuk int = nilai int itu sendiri; mixer membuat sampel tidak bergantung pola ID. Tetap deterministik | CLAUDE.md §4.3 |
| Minimal 50 sesi per user (bukan 300) | CLAUDE.md §4.3. Resmi memakai `min_sessions: 300`, tetapi di sampel 2 % hanya 119 user yang lolos 300 sesi; dengan 50 sesi ada 9.786 user | CLAUDE.md, `configs/deezer/au2actr.json` |
| Sesi memakai `session_id` bawaan data, waktu sesi = `ts` event pertama | Data sudah berisi `session_id`; resmi juga memakai `session_id` dan `ts` baris pertama | `au2actr/data/datasets/deezer.py` |
| Potong ke 10 lagu pertama per sesi | Paper catatan kaki 2. Di data ini semua sesi sudah tepat 10 lagu, jadi pemotongan tidak mengubah apa pun | paper, inspeksi data |
| Split: 20 sesi terakhir tiap user = target; posisi target validasi dipilih sekali dengan `np.random.seed(0)` dan sama untuk semua user (offset −19, −18, −16, −14, −12, −10, −7, −3, −2, −1), sisanya test | Paper hanya menyebut "acak 10/10"; resmi memilih indeks dengan seed 0 | `dataset.py` |
| Urutan input target = 30 sesi tepat sebelum target (bisa berisi sesi target lain) | Sama dengan resmi; "urutan" di paper = jendela 30 sesi sebelum sesi target | `sampler_pisa.py` |
| Jendela latih berakhir di sesi lokal n−22, n−42, … (> 30), langkah 20 | Resmi `samples_step: 20`; jendela latih tidak menyentuh 20 sesi terakhir | `_load_train_session_indexes` |
| `F`, `C`, popularitas, dan himpunan "lagu riwayat" untuk metrik hanya dari sesi latih (semua sesi sebelum 20 sesi terakhir) | Anti-leakage CLAUDE.md §7; sama dengan resmi | `adjmat.py`, `dataset.py` |
| Embedding SVD dan audio dinormalisasi L2 | Resmi `normalize_embedding: true` | `deezer.py` |

## ACT-R

| Keputusan | Alasan | Sumber |
|---|---|---|
| BL memakai `ln` sebelum softmax: `softmax(ln Σ(t_s−t_k)^−α)` (= dibagi jumlah). Bisa dimatikan `bl_log: false` | Eq. 1 paper tidak menulis `ln`, tetapi kode resmi memakainya dan aktivasi base-level ACT-R memang `ln Σ t^−d`. Waktu dalam detik membuat `softmax` tanpa `ln` hampir seragam (Δt=1 hari memberi 0,003) | `actr_weights.py::_calculate_bll_weights` |
| Contoh hitung tangan memakai BL tanpa `ln` | Angka slide dihitung tanpa `ln` | CLAUDE.md §10 |
| BL untuk embedding sesi: waktu acuan = awal sesi itu sendiri, softmax atas lagu dalam sesi (Eq. 1 paper) | Paper menulis eksplisit `t_{s_l}` dan normalisasi dalam sesi. Resmi memakai satu waktu acuan (awal sesi target) untuk semua sesi di jendela, yang memasukkan info sesi sesudahnya | paper Eq. 1 |
| BL untuk skor akhir dan target `L_ACTR`: softmax atas semua lagu riwayat user di waktu awal sesi yang diprediksi; lagu yang belum pernah didengar = 0 | Default CLAUDE.md §7; sama dengan normalisasi resmi (softmax atas seluruh riwayat) | CLAUDE.md, `actr_weights.py` |
| `F`: lagu sesi sebelumnya dihitung unik, lagu sesi sekarang tidak; pasangan lagu dengan dirinya sendiri tidak dihitung | Persis kode resmi | `adjmat.py::build_sparse_adjacency_matrix` |
| `C = D^−1/2 F D^−1/2` dengan `D` dari jumlah di sumbu "sesi sebelumnya", `SPR_v = Σ_{v'∈s_{l−1}} C[v, v']` | Notasi paper (`C_{v'v}`, `D_ii = Σ_j F_ij`) terbalik terhadap maknanya; kode resmi konsisten dengan arti "v di sesi sekarang, v' di sesi sebelumnya". Untuk `F` simetris (contoh hitung tangan) hasilnya sama | `adjmat.py::normalize_adj`, `actr_weights.py` |
| `P_v` dalam sesi menjumlahkan semua lagu sesi sebelumnya, termasuk lagu yang sama | Eq. 3 paper. PISA resmi menolkan "diagonal" posisi (lagu ke-k vs lagu ke-k sesi sebelumnya), REACTA resmi tidak | paper Eq. 3, `net.py` |
| Sesi sebelumnya untuk `P` pada posisi pertama jendela = sesi itu sendiri | Resmi (`prev_in_seq_ids=None` → geser satu, posisi pertama memakai dirinya) | `pisa.py::_get_sess_representation` |

## PISA

| Keputusan | Alasan | Sumber |
|---|---|---|
| Normalisasi `w_v`: `a_v = Σ_c (relu(w_c)+ε)(relu(x_c)+ε)`, `w_v = a_v^0,5 / Σ a^0,5`; `w_c` awal 0,1 | Resmi (`flatten_actr: 0.5`). Contoh hitung tangan memakai pangkat 1 (bagi jumlah) | `pisa.py` |
| REACTA memakai embedding sesi PISA (bobot `w_BL, w_SPR, w_P` dipelajari) | Paper Sec. 3: REACTA dibangun di atas PISA (Eq. 5). REACTA resmi menimpa fungsi ini dengan jumlah tanpa bobot dan tanpa normalisasi; kami ikuti paper | `net.py::_get_sess_representation` |
| `m_long` = Σ BL·m_v atas 20 lagu riwayat dengan BL tertinggi, dihitung per posisi dari sesi 1..l saja | PISA (`num_favs: 20`). Resmi memakai satu `m_long` (waktu target) untuk semua posisi; kami hitung per posisi agar `m_{u,l}` hanya memakai `l` sesi pertama (paper Sec. 3.2) | `sampler_pisa.py`, paper |
| `β` = softmax 2 arah dari satu lapis dense atas `[m_long; m_short]` | Resmi; setara sigmoid atas selisih dua logit | `pisa.py::_long_short_fusion` |
| Transformer gaya SASRec: LayerNorm pada query, residual dari query ternormalisasi, FFN 128→128 ReLU, mask kausal; input dikali √d; posisi dipelajari | Resmi (`attention.py`, `input_scale: true`) | `attention.py`, `pisa.py` |
| `m_u = normalize(β m_short + (1−β) m_long + m_s_l)` (skip connection) | Resmi; paper tidak menyebut | `pisa.py` |
| Embedding lagu dilatih (inisialisasi SVD); regularisasi L2 tidak dipakai | Resmi membuat regularizer tapi tidak menambahkannya ke loss | `model.py`, `pisa.py` |
| Skor PISA = `m_u·m_v` | Resmi `PISA.predict` dengan `lbda_ls = 0` | `pisa.py` |
| Dropout 0, Adam β2 = 0,98 | Resmi | config, `model.py` |

## REACTA

| Keputusan | Alasan | Sumber |
|---|---|---|
| `f`: 1024 → 512 → 256 → 128, semua ReLU, lalu normalisasi L2 | Resmi (`hidden_dim: 512`); paper hanya menyebut "FFN 2 lapis" | `net.py::_audio_encoder` |
| `g`: 256 → 512 → 128 → 2, semua ReLU | Resmi | `net.py::_actr_predict_net` |
| Skor Eq. 7 versi paper (default): BL/SPR asli untuk lagu yang sudah didengar sebelum target, `g` untuk lagu baru | Paper Sec. 3.3 eksplisit. Resmi memakai `m_u·m_v + γ·(BL̂+SPR̂)` untuk semua lagu; tersedia sebagai `score_mode: official` dan dilaporkan terpisah | paper, `net.py::predict` |
| `L_PISA` memakai suku tambahan resmi: `λ[(1−0,9)·BPR(m_{u,l}) + 0,9·BPR(m_{s_{l+1}}) + 0,4·BPR(m_long)] + (1−λ)·regresi`; skor PISA dan skor REACTA mode resmi juga menambah `0,4·m_long·m_v` | Eq. 8 paper hanya menulis `BPR(m_{u,l})` + regresi, tetapi kode resmi (yang menghasilkan Tabel 1) memakai `lbda_pos: 0.9`, `lbda_ls: 0.4`. Uji 100 epoch, seed 2025, 1.000 user validasi: PISA-P val NDCG 5,73 → 8,61 (NDCG_Exp 1,55 → 2,50); REACTA-P 8,66 → 10,78 (NDCG_Exp 2,88 → 4,26). Rumus paper saja tetap bisa dipakai dengan `lbda_pos: 0`, `lbda_ls: 0` | `pisa.py::_create_loss`, `pisa.py::predict` |
| Semua Σ di Eq. 8 diimplementasikan sebagai rata-rata atas slot nyata (bukan padding); pasangan BPR = lagu positif ke-k vs negatif ke-k | Resmi memakai `reduce_mean` dan pasangan per slot. Resmi membagi loss regresi dua kali (rata-rata lalu dibagi jumlah), kami pakai rata-rata biasa | `pisa.py` |
| `L_ACTR` tidak me-mask lagu positif tanpa riwayat (target BL = 0); padding di-mask | Resmi tidak me-mask (BL = 0). Di data latih 2.749.539 dari 8.514.900 slot positif (32,3 %) tidak punya riwayat | `sampler_pisa.py`, `data/processed/stats.json` |
| Negatif latih: 10 per sesi, tidak boleh ada di riwayat latih user; negatif validasi: tidak boleh ada di sesi berikutnya | Resmi | `sampler_pisa.py` |
| Varian P: peluang ∝ popularitas^α, α = 0,2 (PISA) dan 0,5 (REACTA); lagu yang tak pernah didengar di data latih tidak pernah jadi negatif | Resmi (`neg_alpha`) | config resmi, `dataset.py` |
| Bobot loss awal: λ=0,9, β=0,6, γ=1,0, lr=0,001 | Resmi (`lbda_task`, `lbda_auenc`, `lbda_actrpred`) | `au2actr.json` |

## Training dan evaluasi

| Keputusan | Alasan | Sumber |
|---|---|---|
| Checkpoint terbaik = loss validasi terendah (1.000 user validasi), berhenti setelah 5 epoch tanpa perbaikan, maksimal 100 epoch | Resmi (`n_valid_users: 1000`, `epoch_tolerate: 5`) | `trainer.py` |
| ACT-R-BPR: BPR-MF (faktor lagu diinisialisasi SVD), dipilih dari NDCG validasi BPR murni; skor = softmax(BL+SPR) − softmax(−ctx·q_v), ctx = rata-rata faktor lagu sesi terakhir | Persis resmi | `actr_bpr.py`, `trainer.py` |
| ACT-R-Repeat: kandidat = lagu riwayat latih user, skor BL + SPR | Resmi | `actr.py` |
| Rep/Exp di metrik = lagu ada/tidak ada di riwayat latih user | Resmi (`user_tracks['train']`) | `ndcg.py`, `recall.py` |
| PopBias = rata-rata popularitas global (persen user yang pernah mendengar di data latih) lagu yang direkomendasikan | Paper menulis "median rank", kode resmi menghitung rata-rata ini | `pop.py` |
| Rata-rata metrik: per user dulu, lalu antar user; sesi dengan GT kosong (mis. tanpa lagu baru) dilewati | Resmi | `ndcg.py` |
| Evaluasi pada semua user test sampel (bukan 3.000 user × 5 kohort) | Sampel kecil; semua user dipakai | — |
| 3 run dengan seed berbeda untuk ± std | Default CLAUDE.md (paper: 5) | CLAUDE.md §7 |

## UI (Phase 8)

| Keputusan | Alasan | Sumber |
|---|---|---|
| UI ditulis ulang mengikuti DESIGN.md dari Pino (gelap, aksen ungu, Inter, ENERGY 2 / RHYTHM 2 / MOTION 2), menggantikan versi "draft without direction" | Pino memberi arah desain 2026-12-14 | DESIGN.md, docs/UI_NOTES.md |
| Sidik jari lagu dari embedding SVD m<sub>v</sub>: hue = sudut di bidang PCA-2 katalog, 16 sel = z-score rata-rata 16 kelompok dimensi | Pengganti cover tanpa mengarang gambar; lagu mirip punya warna mirip. Hanya tampilan, tidak dipakai model | `src/reacta/explain/fingerprint.py` |
| UI memakai `configs/app.yaml` (device cpu, checkpoint reacta_P_seed2025.pt) | REACTA-P model terbaik di NDCG dan NDCG_Exp (RESULTS.md); seed 2025 = seed pertama | RESULTS.md |
| Kolom t_k (unix detik) tidak ditampilkan untuk data nyata | t_s − t_k (detik) dan hari sudah memuat informasi yang sama dan muat di layar HP | keputusan tampilan |

## Rekonstruksi `src/reacta/data/` (2026-12-12)

| Keputusan | Alasan | Sumber |
|---|---|---|
| Paket `src/reacta/data/` ditulis ulang dari nol | Aturan `.gitignore` `data/` ikut mengabaikan `src/reacta/data/`, sehingga paket ini tidak pernah di-commit dan hilang bersama VPS. Aturan diganti `/data/` | — |
| Verifikasi: hasil `03_preprocess.py` baru dibandingkan dengan `data/processed` lama: semua array identik (float ≤ 1,2e-7), kecuali urutan `fav_ids` untuk lagu dengan BL seri (`fav_bl` sama, `m_long` tidak berubah). Evaluasi ulang test: PISA-U NDCG 5,895 (lama 5,895), ACT-R-Repeat NDCG 13,123 (lama 13,124) | Memastikan checkpoint lama tetap valid dengan kode baru | `outputs/results/` |
| `inspect_archive.py` dan `extract_sample.py` tidak bisa diuji ulang dengan arsip (arsip tidak ada di mesin ini); hash sampling dicek terhadap `events.parquet` | Arsip 9,8 GB tidak tersedia lokal | — |

## Nama samaran di UI

| Keputusan | Alasan | Sumber |
|---|---|---|
| UI menampilkan judul lagu dan nama user **fiktif** di samping ID asli (`app/aliases.py`, `configs/app.yaml: aliases`). Nama dibuat dari daftar kata, deterministik dari ID + seed, unik di 50.000 lagu dan 9.786 user. Bisa dimatikan lewat tombol "Tampilkan nama samaran" atau `aliases.enabled: false` | Permintaan Pino (2026-12-15) supaya presentasi tidak menyebut "user 422, lagu 13001". Sengaja nama fiktif, bukan judul lagu asli, karena ID Deezer tidak bisa dipetakan ke lagu sebenarnya. Model, trace, JSON unduhan, dan metrik tetap memakai ID | Pino, sesi 2026-12-15 |
