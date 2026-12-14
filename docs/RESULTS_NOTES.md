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
