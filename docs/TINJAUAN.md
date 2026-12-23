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

Pada percobaan pertama, 35 dari 300 label AI masih meragukan dan tetap disertakan. Hanya 4 video yang menyumbang 22 contoh positif, dengan 17 contoh dari satu video. F1 gabungan sebesar 73,08% menghitung seluruh prediksi validasi sekaligus. Rata-rata F1 sebesar 56,59% memberi tiap fold bobot sama, termasuk fold yang hanya berisi satu contoh positif. F1 latih 100% pada ketiga fold menunjukkan risiko overfitting. Periksa lagi dengan lebih banyak contoh positif dari beragam video dan label manusia.

Daftar awal memprioritaskan dugaan promosi dan contoh sulit. Proporsi kelas pada sampel ini belum mewakili seluruh komentar YouTube. Daftar berikut diambil secara acak dari komentar yang belum dinilai. Video uji dari proyek awal pernah dianalisis dalam pengembangan terdahulu. Kumpulan ini tetap terpisah dari training saat ini, tetapi pengujian pada video yang benar-benar baru akan memberi bukti lebih kuat.

## Overfitting dan underfitting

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
3. Bandingkan tujuh metode, penghapusan fitur, dan variasi threshold hanya pada pengembangan. [Panduan pemilihan threshold](https://scikit-learn.org/stable/modules/classification_threshold.html) menjelaskan risiko menyetel ambang pada contoh yang sudah dipelajari model.
4. Setelah pilihan ditetapkan, menu 5 menyimpan model. Menu 7 mengukur model terpilih dan keputusan setelah aturan konteks terhadap label uji. Sel 21 menampilkan laporan yang sudah tersedia. Jika rancangan berubah setelah melihat hasil, lakukan evaluasi baru pada video lain.

Belum ada dasar untuk menyimpulkan tingkat overfitting, underfitting, atau F1 penelitian sebelum penilaian manusia tersedia. Pemeriksaan dengan data simulasi hanya memvalidasi cara program bekerja.
