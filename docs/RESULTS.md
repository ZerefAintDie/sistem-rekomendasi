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
| ACT-R-BPR | 3 | 13.50 ± 0.02 | 12.98 ± 0.02 | 14.29 ± 0.03 | 15.67 ± 0.04 | 3.86 ± 0.00 | 5.02 ± 0.00 | 12.74 ± 0.17 | 11.88 ± 0.03 |
| PISA-U | 3 | 5.90 ± 0.00 | 5.63 ± 0.01 | 6.76 ± 0.00 | 7.57 ± 0.02 | 1.52 ± 0.00 | 2.10 ± 0.01 | 0.93 ± 0.02 | 23.25 ± 0.06 |
| PISA-P | 3 | 8.11 ± 0.01 | 7.70 ± 0.00 | 8.95 ± 0.01 | 9.90 ± 0.01 | 2.39 ± 0.00 | 3.23 ± 0.01 | 4.34 ± 0.01 | 18.07 ± 0.06 |
| REACTA-U | 3 | 6.55 ± 0.03 | 6.23 ± 0.01 | 7.28 ± 0.05 | 8.12 ± 0.05 | 1.99 ± 0.02 | 2.67 ± 0.03 | -0.54 ± 0.38 | 22.16 ± 0.14 |
| REACTA-U (skor resmi) | 3 | 6.31 ± 0.03 | 6.02 ± 0.03 | 7.16 ± 0.04 | 8.01 ± 0.03 | 1.73 ± 0.02 | 2.37 ± 0.03 | 1.06 ± 0.13 | 22.87 ± 0.15 |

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

- Urutan NDCG_Exp terbaik per keluarga: REACTA-U 1.99 > PISA-P 2.39 > ACT-R-BPR 3.86 > ACT-R-Repeat 0.00 → tidak terpenuhi.
- Urutan Recall_Exp (REACTA-U 2.67, PISA-P 3.23, ACT-R-BPR 5.02, ACT-R-Repeat 0.00) → tidak terpenuhi.
- RepBias paling dekat 0: REACTA-U (-0.54) → REACTA.
- REACTA-U vs PISA-U: NDCG_Exp 1.99 vs 1.52, NDCG 6.55 vs 5.90.
