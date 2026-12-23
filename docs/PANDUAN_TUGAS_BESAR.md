# Panduan presentasi tugas besar

Buka [pipeline.ipynb](../pipeline.ipynb) dari folder utama. Pilih **Restart Kernel and Run All**. Nomor sel di bawah mengikuti [panduan belajar](BELAJAR_PIPELINE.html), termasuk sel berisi tulisan.

## Pembukaan

> Saya membuat sistem untuk menandai komentar yang diduga mempromosikan judi online. Tantangannya, satu kata bisa muncul dalam ajakan bermain maupun larangan. Saya menggabungkan pola tulisan dan kata-kata di dalam komentar, lalu memeriksa apakah aturan konteks membantu.

> Penilai manusia membaca komentar tanpa melihat prediksi. Saya memisahkan video agar model tidak melihat komentar dari video validasi saat belajar. Uji akhir memakai video yang disisihkan.

Jika label belum selesai, sebutkan tahap penelitian yang sudah dilakukan. Jangan mengutip hasil simulasi sebagai nilai penelitian.

## Alur presentasi

| Buka sel | Tunjukkan | Contoh penjelasan |
| --- | --- | --- |
| 4 dan 8 | Sumber dan pemisahan data | Dari 51 video, 41 masuk pengembangan dan 10 disisihkan untuk uji akhir. Saya juga mencari salinan komentar yang hanya berbeda tanda baca. |
| 7 | Fitur | TF-IDF membaca potongan karakter dan kata. Sembilan fitur tambahan membaca pola tulisan, misalnya huruf kapital, angka dan emoji. |
| 10 | Jumlah jawaban final | Hanya komentar pengembangan yang sudah dinilai manusia dan lolos penyaringan yang dipakai untuk training. |
| 13, 15 dan 17 | F1 dan learning curve | Saya membandingkan hasil pada contoh latih dengan hasil pada video validasi. Saya juga memeriksa pengaruh jumlah video latih. |
| 19 dan 40 | Perbandingan dan ablation study | Saya membandingkan tujuh metode, lalu melatih ulang model tanpa dua fitur untuk melihat pengaruhnya. |
| 23 dan 27 | Demo | Saya menunjukkan skor model, kontribusi setiap kelompok fitur, dan keputusan akhir setelah aturan konteks. |
| 21 dan 46 | Uji akhir | Saya menghitung jumlah promosi yang ditemukan dan yang terlewat pada video uji. |

## Tanya jawab

**Mengapa Logistic Regression?** Tugas ini memiliki dua kelas. Regresi logistik dapat memproses banyak fitur TF-IDF bernilai nol. Koefisiennya juga memudahkan saya menjelaskan satu prediksi.

**Apakah 300 komentar sudah cukup?** Jumlah itu merupakan daftar pertama. Kecukupannya bergantung pada jumlah contoh per kelas, keragaman video, dan kestabilan hasil validasi. Daftar pertama memprioritaskan dugaan promosi dan kasus sulit. Hasilnya tidak dapat digunakan untuk memperkirakan prevalensi promosi di YouTube.

**Apakah penilaian AI digunakan?** Usulan AI disimpan terpisah dari lembar manusia. Usulan tersebut tidak digunakan untuk training, penentuan threshold, atau perhitungan metrik penelitian.

**Bagaimana memeriksa data leakage?** Video, ID komentar dan teks diperiksa lintas kelompok. Kosakata dan skala fitur dipelajari ulang pada bagian latih setiap fold. Model tidak memakai nama penulis. Nama yang sama bisa muncul di beberapa video.

**Bagaimana membaca confusion matrix?** TP adalah promosi yang ditemukan, FP adalah salah tanda, FN adalah promosi yang terlewat dan TN adalah komentar bukan promosi yang tidak ditandai.

- Precision = TP / (TP + FP). Dari semua tanda positif, berapa yang sesuai dengan penilai?
- Recall = TP / (TP + FN). Dari semua promosi menurut penilai, berapa yang ditemukan?
- F1 = 2TP / (2TP + FP + FN). Ini merangkum precision dan recall.
- Accuracy = (TP + TN) / jumlah komentar. Periksa juga kelas positif agar kelas mayoritas tidak mendominasi kesimpulan.

**Apakah model sudah bebas overfitting dan underfitting?** Periksa F1 latih, F1 validasi, jumlah positif tiap fold dan learning curve. Sebutkan pola yang terlihat dan batasnya. [Catatan penelitian](TINJAUAN.md) menjelaskan hal yang bisa dan belum bisa disimpulkan.

## Sebelum tampil

Selesaikan urutan menu di [README](../README.md). Tampilkan hasil pengujian dari sel 21 hanya setelah rancangan ditetapkan dan menu 7 menghasilkan laporan. Bila hasilnya belum tersedia, tunjukkan progres penilaian di sel 10 dan jelaskan prosedurnya.
