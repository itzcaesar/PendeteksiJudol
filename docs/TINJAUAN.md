# Audit data dan evaluasi model

## Data leakage

Pemeriksaan ini dilakukan pada komentar lokal sebelum training. Data pengembangan memuat 8.465 teks unik dari 41 video. Sebanyak 2.152 komentar dari 10 video disisihkan untuk uji akhir. Daftar pertama memuat 300 komentar dari 39 video pengembangan.

| Pemeriksaan terhadap video uji | Seluruh pengembangan | Daftar pertama |
| --- | ---: | ---: |
| ID komentar sama | 0 | 0 |
| Video sama | 0 | 0 |
| Teks sama setelah normalisasi | 0 | 0 |
| Nama penulis yang muncul di kedua bagian | 74 | 5 |
| Tersisa setelah penyaringan tambahan, termasuk salinan dalam bagian pengembangan | 8.395 | 300 |

Nama penulis hanya dipakai untuk audit. Dua nama yang sama belum tentu mewakili akun yang sama. Pemisahan ini menjawab pertanyaan tentang **video berbeda**. Penelitian tentang penulis baru memerlukan pemisahan berdasarkan ID akun yang andal.

[Pengolah data](../src/data.py) memeriksa ID, video dan teks. Untuk mencari salinan yang sedikit diubah, program merapikan tanda baca dan spasi. Untuk teks sepanjang minimal 30 karakter, program membandingkan himpunan potongan 5 karakter dengan cosine similarity. Pada nilai minimal 0,90, teks pengembangan yang mirip dengan teks uji atau contoh sebelumnya disisihkan. Daftar uji dan jawaban asli tetap utuh.

Ambang tersebut merupakan pilihan praktis untuk penyaringan. Parafrasa bisa lolos dan dua ungkapan umum bisa dianggap sama. Penelitian [Lee dkk. tentang duplikasi teks](https://aclanthology.org/2022.acl-long.577/) menunjukkan alasan untuk memeriksa salinan dalam dataset teks. Hasil dan ambang dari penelitian lain tidak menentukan kinerja model ini.

## Sumber label

Menu 5 dan 7 hanya menggunakan label manusia yang sudah disimpan ke CSV dengan checked = 1. Percobaan sementara menggunakan label_ai di lembar terpisah. Jangan menunjukkan usulan AI kepada penilai sebelum ia selesai menilai. Jangan menyalin label AI menjadi jawaban manusia. Usulan AI bisa keliru membaca humor, testimoni tersirat, atau komentar yang hanya menyebut nama.

Pada percobaan pertama, 35 dari 300 label AI masih meragukan dan tetap disertakan. Hanya 4 video yang menyumbang 22 contoh positif, dengan 17 contoh dari satu video. Sebanyak 15 dari 22 label positif masih meragukan.

Daftar awal memprioritaskan dugaan promosi dan contoh sulit. Proporsi kelas pada sampel ini belum mewakili seluruh komentar YouTube. Daftar berikut diambil secara acak dari komentar yang belum dinilai. Video uji dari proyek awal pernah dianalisis dalam pengembangan terdahulu. Kumpulan ini tetap terpisah dari training saat ini, tetapi pengujian pada video yang benar-benar baru akan memberi bukti lebih kuat.

## Overfitting dan underfitting

### Hasil sementara dengan label AI

| Pengukuran | Model awal, C tetap 1 | Model dengan C pilihan | Aturan |
| --- | ---: | ---: | ---: |
| Rata-rata F1 latih pada 3 fold | 100,00% | 78,31% | Tanpa training |
| Rata-rata F1 validasi pada 3 fold | 56,59% | 86,22% | 84,64% |
| F1 gabungan dari 3 fold | 73,08% | 74,07% | 75,86% |
| F1 gabungan saat tiap video disisihkan bergantian | 42,86% | 75,47% | 75,86% |

F1 gabungan menghitung seluruh prediksi validasi sekaligus. Rata-rata F1 memberi tiap fold bobot sama. Fold kedua hanya berisi satu contoh positif. Menemukannya mengubah F1 fold ini dari 0% ke 100%. Itulah sebabnya rata-rata meningkat jauh lebih besar daripada F1 gabungan. Pada fold pertama, model baru masih mendapat F1 latih 100% dan F1 validasi 69,77%. Risiko overfitting masih ada.

Untuk pengukuran terakhir, jalankan `from audit import validasi_satu_video` lalu `validasi_satu_video(data_aktif)` setelah sel 10. Fungsi ini melatih ulang model untuk setiap video yang disisihkan. Banyak video tidak memiliki contoh positif sehingga prediksi digabung sebelum menghitung F1. Pengukuran ini memakai komentar pengembangan yang sama. Ia menunjukkan kepekaan terhadap pembagian data dan belum menggantikan uji independen.

### Mengapa hasilnya berbeda?

1. **TF-IDF saja.** Ketiga model mendapat F1 latih 100%. Pada validasi, Naive Bayes menghasilkan satu FP, sementara SVM dan Logistic Regression tidak menandai apa pun. Ketiganya punya TP nol. Normalisasi menyamakan bentuk huruf dan kapitalisasi. Pada fold pertama hanya 4 dari 67 kata unik di komentar positif validasi yang juga muncul di komentar positif latih. Ini petunjuk bahwa kosakata sulit diterapkan lintas video. Menambahkan sembilan fitur dari teks asli menaikkan F1 Naive Bayes menjadi 68,00%, SVM menjadi 73,08% dan Logistic Regression menjadi 73,08%.
2. **Aturan.** Aturan menandai 36 dari 8.465 komentar pengembangan. Seluruh 36 masuk sampel awal. AI menilai 22 positif dan 14 negatif dari kelompok ini. Sisanya, 264 komentar, semuanya diberi label negatif oleh AI. Dua ciri saja, huruf hias dan pola merek kapital, sudah menyamai F1 aturan. Mengeluarkan keduanya dan melatih ulang model menurunkan F1 model baru menjadi 10,26% di sel 40. Aturan konteks tidak mengubah kelas pada sampel ini. Sampel pilihan dan acuan AI membuat hasil tersebut sulit digeneralisasi.
3. **Regularisasi.** [Logistic Regression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html) memakai regularisasi L2. C yang lebih kecil memperkuat pembatasan bobot. Dalam [nested cross-validation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html), setiap fold luar memiliki pemilihan C sendiri dari video latih. Pilih rata-rata F1 internal tertinggi dari C sebesar 0,001, 0,01, 0,1 dan 1. Jika seri, pilih C terkecil. Jika dua fold internal tidak memungkinkan, gunakan 0,1. Untuk tiga fold luar, nilai C terpilih berturut-turut 0,01, 0,01 dan 0,001. Model demo yang dilatih ulang dengan semua 300 komentar memilih C sebesar 0,1.

Seluruh pengembangan ini sudah dipengaruhi pemeriksaan hasil sebelumnya. Pertahankan threshold 0,5 dan periksa kembali hasil dengan label manusia pada sampel acak serta video baru sebelum menarik kesimpulan.

Di [sel 13](BELAJAR_PIPELINE.html#sel-13), baca jumlah positif per fold sebelum menafsirkan selisih F1. Skor latih dihitung pada contoh yang dipelajari. Skor validasi dihitung pada kelompok video yang disisihkan. Tabel memakai model sebelum aturan konteks.

| Pola yang terlihat | Apa yang perlu diperiksa |
| --- | --- |
| F1 latih tinggi dan validasi jauh lebih rendah di beberapa fold | Kemungkinan overfitting. Periksa keragaman video, fitur yang terlalu spesifik, dan regularisasi. |
| F1 latih dan validasi sama-sama rendah | Kemungkinan underfitting. Tinjau pedoman label, cakupan fitur, jumlah contoh dan kesalahan per kelas. |
| Hasil berubah tajam antar-fold | Periksa jumlah positif per video dan contoh yang terlewat. Satu kesalahan bisa mengubah recall secara drastis pada kelompok kecil. |
| Keduanya tinggi | Periksa kembali duplikasi, independensi penilai dan cara sampel dipilih. Nilai tinggi saja belum cukup untuk membuktikan generalisasi. |

Di [sel 17](BELAJAR_PIPELINE.html#sel-17), model dilatih pada sekitar 50%, 75%, dan 100% video latih setiap fold. Video validasi tetap sama. Jumlah video dibulatkan ke atas. Subset yang kekurangan kelas dilewati dan grafik hanya menampilkan rata-rata fold yang bisa dibandingkan pada ketiga ukuran. Satu urutan pengambilan sampel per fold memberi gambaran awal. Pertimbangkan pengulangan sebelum menyimpulkan penyebab selisih. Lihat [panduan learning curve scikit-learn](https://scikit-learn.org/stable/modules/learning_curve.html).

## Memisahkan pengembangan dan uji akhir

1. [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/cross_validation.html#stratifiedgroupkfold) menjaga satu video tetap dalam satu kelompok. Program mencoba dua sampai lima fold dengan dua kelas per fold. Pemilihan pembagian memakai cakupan kelas, tanpa mencari skor terbaik.
2. Dalam setiap putaran, TF-IDF, StandardScaler, bobot video, dan model hanya mempelajari bagian latih. [Panduan pencegahan data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage) menjelaskan mengapa transformasi harus dipelajari di dalam fold.
3. Bandingkan sepuluh konfigurasi, penghapusan fitur, dan variasi threshold hanya pada pengembangan. [Panduan pemilihan threshold](https://scikit-learn.org/stable/modules/classification_threshold.html) menjelaskan risiko menyetel ambang pada contoh yang sudah dipelajari model.
4. Setelah pilihan ditetapkan, menu 5 menyimpan model. Menu 7 mengukur model terpilih dan keputusan setelah aturan konteks terhadap label uji. Sel 21 menampilkan laporan yang sudah tersedia. Jika rancangan berubah setelah melihat hasil, lakukan evaluasi baru pada video lain.

Belum ada dasar untuk menyimpulkan tingkat overfitting, underfitting, atau F1 penelitian sebelum penilaian manusia tersedia. Pemeriksaan dengan data simulasi hanya memvalidasi cara program bekerja.
