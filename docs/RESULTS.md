# RESULTS: replikasi REACTA pada sampel Deezer

Dibuat otomatis oleh `scripts/05_evaluate.py`. Semua angka dalam persen, top-10, split `test`.

## Data

- User: 9,786 (dari 80,018 user sampel 2 %, filter ≥ 50 sesi)
- Sesi: 981,716; target test: 97,860; jendela latih: 28,383
- RepRatio-GT (test): 60.43 % (paper, data penuh: 83,79 %)

## Hasil (rata-rata ± std antar run)

| Model | Run | NDCG | Recall | NDCG_Rep | Recall_Rep | NDCG_Exp | Recall_Exp | RepBias | PopBias |
|---|---|---|---|---|---|---|---|---|---|
| ACT-R-Repeat | 1 | 13.12 ± 0.00 | 12.54 ± 0.00 | 17.90 ± 0.00 | 20.01 ± 0.00 | 0.00 ± 0.00 | 0.00 ± 0.00 | 39.57 ± 0.00 | 13.19 ± 0.00 |
| ACT-R-BPR | 3 | 13.50 ± 0.02 | 12.97 ± 0.02 | 14.29 ± 0.03 | 15.67 ± 0.04 | 3.87 ± 0.00 | 5.02 ± 0.00 | 12.74 ± 0.17 | 11.88 ± 0.03 |
| PISA-U | 3 | 5.90 ± 0.00 | 5.63 ± 0.01 | 6.76 ± 0.00 | 7.57 ± 0.02 | 1.52 ± 0.00 | 2.10 ± 0.01 | 0.93 ± 0.02 | 23.25 ± 0.06 |
| PISA-P | 3 | 8.11 ± 0.01 | 7.70 ± 0.00 | 8.95 ± 0.01 | 9.90 ± 0.01 | 2.39 ± 0.00 | 3.23 ± 0.01 | 4.34 ± 0.01 | 18.07 ± 0.06 |
| REACTA-U | 3 | 6.55 ± 0.03 | 6.23 ± 0.01 | 7.28 ± 0.05 | 8.12 ± 0.05 | 1.99 ± 0.02 | 2.67 ± 0.03 | -0.54 ± 0.38 | 22.16 ± 0.14 |
| REACTA-P | 3 | 10.37 ± 0.03 | 9.52 ± 0.02 | 10.70 ± 0.03 | 11.43 ± 0.03 | 3.98 ± 0.01 | 5.00 ± 0.00 | 1.48 ± 0.18 | 12.83 ± 0.08 |
| REACTA-U (skor resmi) | 3 | 6.31 ± 0.03 | 6.02 ± 0.03 | 7.16 ± 0.04 | 8.01 ± 0.03 | 1.73 ± 0.02 | 2.37 ± 0.03 | 1.06 ± 0.13 | 22.87 ± 0.15 |
| REACTA-P (skor resmi) | 3 | 10.40 ± 0.01 | 9.59 ± 0.00 | 11.01 ± 0.01 | 11.83 ± 0.01 | 3.58 ± 0.02 | 4.55 ± 0.01 | 4.74 ± 0.07 | 13.50 ± 0.08 |

## Angka paper (Tabel 1, data penuh, 5 run)

| Model | NDCG | Recall | NDCG_Rep | Recall_Rep | NDCG_Exp | Recall_Exp | RepBias | PopBias |
|---|---|---|---|---|---|---|---|---|
| ACT-R-Repeat | 10.74 | 10.34 | 11.70 | 11.90 | 0.00 | 0.00 | 16.21 | 28.05 |
| ACT-R-BPR | 7.41 | 6.92 | 7.26 | 7.07 | 1.78 | 2.59 | -21.28 | 6.46 |
| PISA-U | 8.34 | 7.72 | 8.39 | 8.26 | 2.01 | 2.89 | 1.87 | 27.88 |
| PISA-P | 8.88 | 8.19 | 8.86 | 8.68 | 2.36 | 3.34 | 1.48 | 25.54 |
| REACTA-U | 8.56 | 7.87 | 8.45 | 8.26 | 2.65 | 3.71 | 0.33 | 27.20 |
| REACTA-P | 9.35 | 8.57 | 9.10 | 8.89 | 3.30 | 4.52 | 0.09 | 23.96 |

## Cek arah yang diharapkan (CLAUDE.md §3.4)

- Urutan NDCG_Exp terbaik per keluarga: REACTA-P 3.98 > PISA-P 2.39 > ACT-R-BPR 3.87 > ACT-R-Repeat 0.00 → tidak terpenuhi.
- Urutan Recall_Exp (REACTA-P 5.00, PISA-P 3.23, ACT-R-BPR 5.02, ACT-R-Repeat 0.00) → tidak terpenuhi.
- RepBias paling dekat 0: REACTA-U (-0.54) → REACTA.
- REACTA-U vs PISA-U: NDCG_Exp 1.99 vs 1.52, NDCG 6.55 vs 5.90.
- REACTA-P vs PISA-P: NDCG_Exp 3.98 vs 2.39, NDCG 10.37 vs 8.11.

## Catatan perbedaan dengan paper

Ditulis tangan (bukan otomatis), ditempel ke RESULTS.md oleh `report.py`. Angka dari tabel di atas.

**Sesuai arah paper**

- REACTA-P lebih baik dari PISA-P di semua metrik akurasi: NDCG 10,37 vs 8,11; NDCG_Exp 3,98 vs 2,39; Recall_Exp 5,00 vs 3,23.
  Ini klaim utama paper: audio + prediktor ACT-R membantu lagu baru. REACTA-U vs PISA-U juga naik (NDCG_Exp 1,99 vs 1,52).
- Varian P lebih baik dari U, untuk PISA maupun REACTA (paper: sama).
- NDCG_Exp tertinggi dari semua model: REACTA-P (3,98). ACT-R-Repeat = 0 untuk eksplorasi.
- RepBias paling dekat 0 ada di keluarga REACTA (REACTA-U −0,54; REACTA-P 1,48). Di paper yang terdekat REACTA-P (0,09).
- PopBias REACTA-P (12,83) lebih rendah dari PISA-P (18,07): rekomendasi lebih sedikit bergantung pada lagu populer.

**Berbeda dari paper**

- Baseline ACT-R jauh lebih kuat dari di paper: ACT-R-Repeat NDCG 13,12 (paper 10,74), ACT-R-BPR 13,50 (paper 7,41).
  Akibatnya NDCG total tertinggi ada di baseline ACT-R, bukan REACTA-P, dan di eksplorasi ACT-R-BPR hampir menyamai
  REACTA-P (NDCG_Exp 3,87 vs 3,98; Recall_Exp 5,02 vs 5,00). Urutan yang diharapkan REACTA > PISA > ACT-R-BPR menjadi
  REACTA ≥ ACT-R-BPR > PISA.
- RepBias ACT-R-BPR +12,74 (paper −21,28): di data kita baseline ini condong ke lagu ulang, di paper condong ke lagu baru.
- Implementasi ACT-R-BPR mengikuti kode resmi (lihat DECISIONS.md), jadi perbedaan ini kemungkinan besar datang dari
  data, bukan kode. Dugaan (belum diuji): (1) sampel memakai minimal 50 sesi per user, resmi 300, sehingga riwayat
  pendek dan model berbasis embedding punya lebih sedikit data per user; (2) RepRatio-GT sampel 60,43 % vs 83,79 % di
  paper, komposisi target berbeda; (3) hanya ±2 % user, sehingga matriks C, popularitas, dan bobot model dihitung dari data lebih sedikit.

**Catatan training**

- REACTA-P: ketiga seed dan keempat konfigurasi grid punya epoch terbaik 99, yaitu epoch terakhir dari batas
  100. NDCG validasi belum berhenti naik saat training dihentikan.
  Batas 100 epoch sama dengan paper; model mungkin sedikit lebih baik dengan epoch lebih banyak.
- Grid REACTA-P mencatat 4 kombinasi (lr 0,001; λ 0,9; β ∈ {0,6; 1,0}; γ ∈ {0,6; 1,0}). Terbaik: β 1,0, γ 0,6
  (NDCG validasi 10,96). Grid paper jauh lebih besar.
- REACTA-P pertama kali gagal dilatih karena GPU kehabisan memori saat tiga rantai training berjalan paralel; dilatih
  ulang sendirian (2026-12-14).
- Std antar seed kecil (≤ 0,4), jadi selisih antar model di atas lebih besar dari variasi antar run, kecuali
  Recall_Exp REACTA-P vs ACT-R-BPR (5,00 vs 5,02) yang praktis seri.
