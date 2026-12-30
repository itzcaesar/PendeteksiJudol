# Deteksi promosi judi online di komentar YouTube

Buka **[pipeline.ipynb](pipeline.ipynb)** untuk presentasi. Sel 03 menjelaskan jumlah data, sel 08–10 menunjukkan [cara memisahkan training dan validasi](#bagaimana-kami-memisahkan-data-uji), sel 11 menampilkan confusion matrix dan sel 19 merangkum hasil. Baca [panduan per baris](#panduan-per-baris) saat belajar.

> **Validasi sementara · F1 gabungan 71,49%**
>
> Dari 103 promosi menurut AI, model menemukan **79** dan melewatkan 24. Ada 39 komentar lain yang salah ditandai. Evaluasi ini memakai 18.901 komentar dasar. Uji akhir dengan 2.152 label manusia masih menunggu labelling.

## Dari mana datanya?

Kami mencari **promosi judi online** di komentar publik YouTube. Ajakan, penawaran dan testimoni yang mempromosikan layanan masuk kelas 1. Kritik, peringatan, keluhan dan percakapan tanpa bukti promosi masuk kelas 0. Sebuah komentar bisa menyebut situs karena penulisnya ingin situs itu diblokir.

Kami memakai `yt-dlp` untuk mencari video dan `Pengunduh` dari [src/scraping.py](src/scraping.py) untuk membaca komentar publik beserta balasannya. Satu baris mewakili satu komentar. Kolom `asal` mencatat kelompok sumber dan `split` memisahkan pengembangan dari uji.

| Sumber pengembangan | Video | Teks unik berlabel | Lolos untuk training | Promosi menurut AI |
|---|---:|---:|---:|---:|
| Kumpulan awal | 41 | 8.463 | 7.882 | 12 |
| Pencarian umum, termasuk olahraga, musik dan podcast | 85 | 2.979 | 2.844 | 3 |
| Unggahan kanal hiburan, teknologi, berita dan gim | 88 | 2.986 | 2.772 | 21 |
| Pencarian khusus berita, pengalaman dan edukasi tentang judi | 48 | 5.760 | 5.403 | 67 |
| **Dasar untuk validasi** | **262** | **20.188** | **18.901** | **103** |
| Tambahan khusus training | 443 | 4.827 | 4.773 | 178 |
| **Total untuk melatih model demo** | **705** | **25.015** | **23.674** | **281** |

**Kumpulan dasar.** Setelah 41 video pertama, kami mencoba 240 video lagi dan memperoleh komentar dari 221 video. Pencarian mengutamakan video berdurasi minimal dua menit dengan setidaknya 10.000 penayangan yang dilaporkan. Kami membaca hingga 140 komentar dan balasan terbaru per video. Untuk pencarian umum dan unggahan kanal, maksimal 40 dipilih acak dengan seed 42. Untuk pencarian khusus, kami mempertahankan hingga 140.

**Perluasan khusus training.** Kami mencoba 468 video lain tentang berita, pengalaman pribadi, edukasi judi, hiburan, olahraga dan gim. Semua video dari kumpulan sebelumnya dilewati. Dari 445 video, kami memperoleh 46.557 komentar dan balasan publik. Pada delapan video, sebagian proses pengambilan terhenti. Hanya komentar yang berhasil dibaca yang dihitung.

| Tahap perluasan | Jumlah komentar |
|---|---:|
| Terkumpul dari 445 video, termasuk balasan | 46.557 |
| Dipilih untuk dua putaran labelling dengan Qwen | 4.856 |
| Tersimpan setelah mengeluarkan 29 komentar dari dua video yang berbagi pola nama dengan uji | 4.827 |
| Lolos pembersihan akhir dari 443 video dan 237 kanal | 4.773 |
| Di antaranya berlabel promosi dari 60 video dan 51 kanal | 178 |

**Cara mengambil sampel.** Kami membaca komentar populer dan terbaru, lalu menggabungkannya berdasarkan ID. Kami menyaring teks dan akun yang sudah muncul serta membatasi satu contoh per nama akun baru. Sebelum labelling, kami mengacak masing-masing gelombang dengan seed 42 dan mengambil maksimal 18 komentar per video.

- Maksimal 12 kandidat dari pola nama, tulisan berhias, angka, tautan, tagar atau istilah seperti *deposit* dan *jackpot*.
- Maksimal 4 kandidat lain dari istilah terkait dan campuran huruf dengan angka.
- Maksimal 2 komentar acak dari sisanya.

Penanda ini hanya menentukan teks yang akan dibaca LLM. Kritik dan percakapan biasa tetap disimpan. Tidak ada komentar buatan atau penggandaan promosi. Hasil per video bisa kurang dari batas karena komentar tidak tersedia atau tersaring.

<details>
<summary>Rincian empat gelombang scraping</summary>

Setiap pencarian mengambil maksimal 30 hasil awal. Video berdurasi kurang dari 90 detik dan video yang sudah pernah diambil dilewati. Maksimal lima video per kanal di setiap gelombang. Batas pembacaan berlaku terpisah untuk urutan populer dan terbaru.

| Topik utama | Video dicoba | Minimal tayangan | Batas tiap urutan | Komentar terkumpul |
|---|---:|---:|---:|---:|
| Edukasi, berita dan pengalaman terkait judi | 104 | 5.500 | 85 | 11.923 |
| Gim, pengalaman, olahraga dan podcast | 115 | 4.000 | 85 | 12.527 |
| Hiburan, olahraga, berita dan gim | 106 | 30.000 | 65 | 10.453 |
| Gim, sepak bola, berita dan cerita pribadi | 143 | 2.000 | 60 | 11.654 |

Kami mengambil sampel dari tiga gelombang pertama bersama-sama, lalu menyaring gelombang terakhir terhadap sampel itu. Pencarian ulang di YouTube dapat memberi urutan dan ketersediaan komentar yang berbeda. Untuk mengulang training, gunakan empat CSV lokal yang sama. Halaman video asal dapat ditelusuri lewat `video_id`.

</details>

**Mengapa memperbanyak video tentang judi?** Banyak komentar di video tersebut membahas kerugian, mengkritik bandar, atau meminta pemblokiran. Itu contoh penting bagi kelas 0. Penyebaran istilah judi di sini dipengaruhi pilihan topik. Proporsi promosi tidak mewakili seluruh YouTube. Komentar yang sudah dihapus atau dimoderasi juga bisa tidak terambil.

**Dampak pada class imbalance.** Di kumpulan dasar ada 103 promosi dan 18.798 komentar lain. Setelah perluasan ada 281 promosi dan 23.393 komentar lain. Perbandingannya berubah dari sekitar 1 banding 183 menjadi 1 banding 83. Video dengan contoh positif bertambah dari 24 menjadi 84. Kontribusi video terbesar turun dari 29/103 menjadi 29/281. Jumlah ini memakai [label AI setelah audit](#bagaimana-llm-memberi-label).

## Cara menjelaskan metode

“Untuk setiap komentar, kami hitung ciri gaya tulisan dan isi teks. Logistic Regression menggabungkan semua ciri itu menjadi satu skor. Jika skornya mencapai 0,5, komentar ditandai untuk ditinjau manusia. Kami menguji kemampuan model pada video yang tidak dipakai saat melatihnya.”

1. **Siapkan data.** Pisahkan video pengembangan dari video uji, lalu bersihkan data. Qwen memberi label awal untuk pengembangan. Codex meninjau kandidat dan mencatat koreksi beserta alasannya. Temanmu memberi label pada komentar uji secara independen.
2. **Baca satu komentar dengan dua cara.** Hitung 14 fitur numerik dan representasikan kata serta potongan karakter dengan TF-IDF. Satu komentar tetap menjadi satu baris.
3. **Latih satu jenis model.** Logistic Regression cocok untuk klasifikasi dua kelas. Koefisiennya bisa ditelusuri sampai ke kontribusi masing-masing fitur. Regularisasi L2 membatasi bobot yang terlalu besar. Hanya data latih yang menentukan kosakata, skala, bobot dan nilai C.
4. **Nilai hasil dengan satu ukuran utama.** Setiap komentar dasar diprediksi tepat satu kali saat video asalnya disisihkan. Gabungkan kelima hasil validasi lalu hitung F1. Sampel tambahan hanya masuk bagian latih. Pembagian internal mengikuti aturan yang sama untuk memilih regularisasi dan bobot kelas.
5. **Gunakan model untuk demo.** Setelah validasi, latih ulang pipeline dengan seluruh komentar pengembangan yang lolos penyaringan. Setiap komentar baru mendapat satu skor dan satu keputusan. Tidak ada aturan tambahan yang menimpa prediksinya.

## Mengapa teks dinormalisasi?

Bandingkan dua baris buatan di sel 04. Saat membaca teks, Python menyamakan bentuk Unicode yang sepadan dengan NFKC dan kode mengubahnya menjadi huruf kecil. Teks asli tetap tersedia untuk mengenali cara penulisan. [Dokumentasi Unicode Python](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize)

| Teks asli | Masukan TF-IDF | Panjang huruf hias |
|---|---|---:|
| DORA77 bikin cerah | dora77 bikin cerah | 0 |
| 𝘿𝙊𝙍𝘼𝟳𝟳 bikin cerah | dora77 bikin cerah | 6 |

Tanpa penyamaan ejaan, dua tulisan itu bisa menghasilkan potongan kata atau karakter yang berbeda. Kalau hanya menyimpan hasil normalisasi, kita kehilangan informasi bahwa tulisan kedua memakai huruf hias. Panjang hias tetap dipakai karena sebagian iklan tidak memuat kata ajakan yang jelas. Untuk pola nama, kami menambahkan informasi apakah komentar juga berisi ajakan, peringatan atau sekadar menyebut nama. Standardisasi angka di sel 07 bertujuan menyamakan skala antarfitur.

**Apakah model hanya mengandalkan huruf hias?** Saat ada hiasan yang terdeteksi, model menemukan 55 dari 57 promosi dan salah menandai 12 komentar lain. Tanpa hiasan yang terdeteksi, model menemukan 24 dari 46 promosi dan salah menandai 27 komentar lain. Perbandingan ini berasal dari sel 12.

**Fitur yang paling berpengaruh.** Di sel 14, mengacak *Merek dan ajakan* menurunkan F1 rata-rata 26,52 poin persentase. Mengacak *Huruf hias* menurunkannya 19,59 poin dan *Ajakan atau testimoni* 4,18 poin. Ini hasil 20 pengacakan terpisah pada validasi. Fitur-fitur ini saling berkaitan, jadi angka tersebut tidak bisa dijumlahkan menjadi persentase keputusan model.

## Cara membaca hasil

| Acuan AI | Prediksi bukan promosi | Prediksi promosi |
|---|---:|---:|
| Bukan promosi | 18.759 benar (TN) | 39 salah ditandai (FP) |
| Promosi | 24 terlewat (FN) | 79 ditemukan (TP) |

**F1 = 2 × TP / (2 × TP + FP + FN) = 158 / 221 = 71,49%.** Precision 66,95% berarti 79 dari 118 komentar yang ditandai cocok dengan label promosi. Recall 76,70% berarti 79 dari 103 dugaan promosi berhasil ditemukan. Accuracy mencapai 99,67%. Selalu menebak kelas 0 saja sudah menghasilkan accuracy 99,46%, meski semua promosi terlewat.

### Apa yang diperbaiki?

- **Ketimpangan kelas.** Proporsi promosi untuk model demo naik dari 0,54% ke 1,19%. Sel 07 menyesuaikan total bobot kelas per sumber menggunakan rasio dari bagian latih kumpulan dasar. Dengan cara ini, banyak iklan dari satu sumber berbagi pengaruh yang terbatas. Satu video yang penuh iklan juga diberi pengaruh lebih kecil per contoh. Validasi tetap memakai proporsi awal.
- **Kemiripan isi.** Setelah menghapus sapaan @akun, kami membandingkan teks tanpa spasi dan simbol. Untuk kunci minimal 24 karakter, kami membandingkan potongan lima karakter dengan cosine similarity. Komentar pengembangan yang skornya mencapai 0,90 terhadap teks uji atau teks terdahulu yang dipertahankan akan disisihkan.
- **Akun.** Satu akun hanya dipertahankan di satu video pengembangan. Kami menggunakan nama akun sebagaimana tercatat karena ID kanal penulis tidak tersedia untuk seluruh data awal. Komentar dari akun yang muncul di bagian uji disisihkan dari pengembangan. Setelah penyaringan tidak ada ID komentar, akun yang dikenali, video atau teks bersih yang sama di kedua bagian. Akun berbeda milik orang yang sama masih mungkin lolos.
- **Kemiripan iklan antarvideo.** Sebanyak 262 video dasar membentuk 249 kelompok berdasarkan jejak nama. Video tambahan tidak ikut menentukan pembagian dasar. Jika video mana pun memiliki jejak yang terdeteksi di bagian validasi, seluruh video itu dikeluarkan dari training pada fold tersebut. Hanya isi komentar yang menjadi masukan model.
- **Konteks.** Panjang hias tetap menjadi fitur tersendiri. Pola merek yang dulu menjadi fitur tersendiri kini dibaca bersama kata ajakan atau pujian. Kami menambahkan fitur untuk membedakan penyebutan nama dari peringatan dan ajakan. Bandingkan tiga contoh buatan di sel 04 yang menyebut DORA77. Isinya berupa penyebutan, permintaan pemblokiran, dan tawaran bonus. Sebuah ciri tidak langsung menetapkan kelas.
- **Overfitting.** Regularisasi L2 membatasi besarnya koefisien. Kosakata TF-IDF dan skala angka dipelajari ulang di setiap bagian latih. Dalam setiap fold luar, kami memilih C dan kekuatan bobot kelas berdasarkan rata-rata F1 tiga fold internal. Setiap fold internal mendapat pengaruh sama. Model bisa memakai pembobotan lebih ringan bila bobot besar membuat terlalu banyak komentar biasa ditandai. Ambang tetap 0,5.

### Mengapa jumlah data di confusion matrix berbeda dari training?

Kumpulan dasar berisi **18.901 komentar** setelah pemeriksaan ulang. Sampel baru dipilih karena lebih mungkin memuat iklan, jadi memakainya dalam validasi dapat mengubah tingkat kesulitan. Di setiap fold, kami melatih model pada bagian dasar yang diizinkan ditambah contoh baru yang tidak beririsan. Model demo di sel 15 kemudian memakai seluruh **23.674 komentar** pengembangan yang lolos.

Contohnya, fold 3 memuat 44 promosi dari satu kelompok video. Fold 2 hanya memuat 12 promosi dari tujuh kelompok. Fitur huruf hias muncul pada 39 dari 44 promosi di fold 3, tetapi hanya 2 dari 12 di fold 2 dan 1 dari 11 di fold 1. Perbedaan gaya antarvideo dan sedikitnya promosi membuat F1 sensitif terhadap beberapa kesalahan. Lihat rincian per fold di sel 10.

### Bagaimana kami memisahkan data uji?

Kami menyisihkan 2.152 komentar dari 10 video untuk labelling manusia. Fungsi [saring_merek](src/cleaning.py#L119-L124) memeriksa seluruh data pengembangan. Fungsi [jejak_kampanye](src/cleaning.py#L127-L143) juga mencari nama yang menempel pada kata lain, ditulis dengan jarak atau memakai karakter yang menyerupai huruf Latin. Dua video baru dikeluarkan seluruhnya karena terdeteksi berbagi pola dengan teks uji. Pemeriksaan yang lebih ketat juga menyisihkan satu komentar lama karena nama situsnya menempel pada kata lain. Kecocokan pola hanya dipakai untuk memisahkan data.

Teks uji dipakai untuk memeriksa irisan. Kami tidak memakai jawaban uji untuk training, pemilihan fitur atau penyetelan model. Setelah penyaringan, tidak ditemukan irisan ID, akun yang dikenali, video, teks bersih atau jejak nama yang terdeteksi. Pemeriksaan yang sama pada lima fold luar dan 15 fold internal juga lolos. Pola yang sangat berbeda masih bisa lolos dan nama umum bisa keliru dianggap merek.

### Apakah hasilnya lebih stabil?

Gunakan F1 gabungan dari sel 11 sebagai hasil utama. Tabel ini menunjukkan cara memeriksa pengaruh data tambahan. Kedua kondisi memakai Logistic Regression, ambang 0,5, label dasar dan urutan ID validasi yang sama. Penyetelan C dan kekuatan bobot dilakukan di tiga fold internal. Kami memeriksa juga bahwa ID data latih dasar pada tiap fold sama untuk kedua kondisi.

| Fold | Promosi di validasi | Kelompok positif | Tambahan latih | F1 tanpa tambahan | F1 dengan tambahan | TP | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 11 | 6 | 4.712 | 58,82% | 58,82% | 5 | 1 | 6 |
| 2 | 12 | 7 | 4.605 | 48,00% | 46,15% | 6 | 8 | 6 |
| 3 | 44 | 1 | 4.638 | 84,78% | 84,78% | 39 | 9 | 5 |
| 4 | 20 | 1 | 4.680 | 80,95% | 80,95% | 17 | 5 | 3 |
| 5 | 16 | 2 | 4.529 | 54,55% | 54,55% | 12 | 16 | 4 |

TP, FP dan FN merujuk pada hasil dengan penyesuaian bobot. Perbandingan di bawah menggunakan F1 dari gabungan seluruh prediksi validasi. Simpangan baku dan rentang dihitung dalam poin persentase.

| Kondisi training | F1 gabungan | F1 terendah | F1 tertinggi | Rentang | Simpangan baku | FP | FN |
|---|---:|---:|---:|---:|---:|---:|---:|
| Tanpa tambahan | 71,82% | 48,00% | 84,78% | 36,78 | 14,71 | 38 | 24 |
| Dengan tambahan dan bobot per sumber | 71,49% | 46,15% | 84,78% | 38,63 | 15,16 | 39 | 24 |

**Mengapa angka awalnya berubah?** Nilai 74,42% pada versi lama berasal dari penyaringan sebelumnya. Pemeriksaan nama yang menempel pada kata lain menyisihkan satu promosi lama dan mengubah pembagian fold. Sekarang kedua kondisi diuji pada 18.901 komentar yang sama, dengan penyaringan video yang sama.

**Mengapa bobot diatur per sumber?** Proporsi promosi di sampel baru adalah 3,73% dan di kumpulan dasar 0,54%. Sel 07 memakai rasio dari bagian latih dasar untuk mengatur total bobot promosi di setiap sumber. Tujuannya agar variasi tulisan bertambah tanpa membiarkan banyak iklan dari satu sumber mendominasi training.

**Ketimpangan kelas berkurang. F1 belum lebih stabil.** Pada pembagian utama, jumlah promosi yang ditemukan tetap 79 dari 103. Di fold 2, FP bertambah dari 7 menjadi 8, sedangkan TP dan FN tetap 6. Hitungan kesalahan di empat fold lain tidak berubah. Akibatnya F1 gabungan turun dari 71,82% menjadi **71,49%**. Simpangan baku antarfold naik dari 14,71 menjadi 15,16 poin persentase. Selisih kecil ini belum membuktikan bahwa data tambahan merugikan atau membantu model secara umum.

Masalah terbesar terlihat pada gaya tulisan. Dari 24 promosi yang terlewat, 22 tidak memiliki huruf hias yang terdeteksi. Dari 178 promosi tambahan, 108 memiliki huruf hias yang terdeteksi dan 70 tidak. Di fold 2, F1 latih 69,37% dan F1 validasi 46,15%. Di fold 3 justru F1 validasi lebih tinggi. Perbedaan proporsi kelas, gaya iklan dan topik membuat selisih skor ini tidak cukup untuk menyimpulkan bahwa overfitting sudah teratasi.

<details>
<summary>Hasil tiga pembagian tambahan dan cara mengulang perbandingan</summary>

Angka di kiri panah menunjukkan hasil tanpa sampel tambahan. Angka di kanan menunjukkan hasil setelah sampel tambahan masuk training dengan pembobotan per sumber. Kedua pengukuran pada setiap baris memakai pembagian yang sama.

| Pembagian | F1 gabungan | F1 terendah | Rentang (poin) | Simpangan baku (poin) |
|---|---:|---:|---:|---:|
| StratifiedGroupKFold 142–151 | 72,15% → 72,48% | 41,67% → 47,62% | 45,51 → 37,38 | 17,67 → 15,80 |
| StratifiedGroupKFold 242–251 | 72,81% → 73,49% | 40,00% → 50,00% | 47,18 → 37,18 | 18,39 → 16,53 |
| GroupKFold 2026 | 71,96% → 72,07% | 34,78% → 33,33% | 46,85 → 48,30 | 18,87 → 20,54 |

Dua pembagian tambahan menunjukkan F1 yang lebih merata. Pada pembagian tanpa stratifikasi, simpangan baku justru membesar. Secara keseluruhan, dua dari empat pembagian lebih stabil. Karena semuanya memakai komentar dasar yang sama, keempat hasil ini tidak independen. Kami tetap memakai pembagian utama untuk pelaporan, tanpa memilih hasil terbaik.

Untuk mereproduksi pembanding tanpa tambahan di salinan notebook, sisipkan `data = data.loc[~data.tambahan].copy()` setelah sel 08, lalu jalankan kembali `pembagian = bagi_video(data)` dan lanjutkan dari sel 09. Dengan satu sumber, rumus bobot setara dengan rumus lama. Jalankan kembali notebook asli dari awal untuk kembali ke hasil utama.

Untuk pemeriksaan tambahan, ubah hanya pembagian luar, pertahankan pembagian internal dan penyaringan video. Dua pemeriksaan pertama memakai rentang seed 142–151 dan 242–251 untuk memilih jumlah kelas paling merata. Pemeriksaan terakhir memakai GroupKFold dengan lima fold, shuffle aktif dan seed 2026. Ketiganya memakai ulang data pengembangan sehingga hasilnya saling berkaitan.

</details>

Kami memeriksa kesalahan dan mencoba beberapa rancangan fitur pada data pengembangan. Hasil ini bersifat eksploratif. *Nested cross-validation* memisahkan pemilihan C dan bobot kelas dari evaluasi tiap fold luar, tetapi tidak menghapus pengaruh keputusan desain yang sudah dibuat dengan melihat data pengembangan. Uji akhir terhadap manusia tetap diperlukan untuk mengetahui kinerja pada label independen.

Angka di sini berlaku sebelum tinjauan manusia. Jika ada koreksi di menu 5, jalankan notebook dari awal. Untuk presentasi gunakan **hasil terbaru sel 19** dan sebutkan sumber label.

## Mulai

Gunakan Python 3.12. Notebook sudah menyimpan grafik dan metrik, jadi kamu bisa langsung membuka hasil saat presentasi. Jalankan ulang sebelum presentasi jika ada perubahan data. Training berulang di setiap fold sehingga prosesnya memerlukan beberapa menit. Buka terminal di folder proyek. Perintah pertama cukup dijalankan sekali.

```sh
python -m pip install -r requirements.txt
python menu.py
```

| Menu | Kegunaan |
|---|---|
| 1 | Buka notebook di VS Code atau Jupyter. Pilih kernel Python yang sama lalu **Restart Kernel and Run All**. |
| 2–3 | Ambil komentar dari tautan atau cari video dengan kata kunci. Kosongkan batas untuk mengambil semua komentar yang dapat diakses. |
| 4 | Bersihkan ulang hasil scraping jika kamu mengubah isinya secara manual. |
| 5 | Tinjauan pengembangan opsional untuk pemilik proyek. Periksa 1.057 komentar tanpa melihat jawaban LLM. |
| 6 | Khusus temanmu. Beri label manual untuk 2.152 komentar uji. Jawaban otomatis masuk draf. |
| Q | Keluar. |

## Urutan presentasi

| Buka sel | Tunjukkan |
|---|---|
| 01–03 | Masalah, sumber komentar dan siapa yang memberi label. |
| 04–07 | Dua tulisan dengan ejaan sama, tabel 23.674 baris, TF-IDF dan satu Logistic Regression. |
| 08–10 | Pemisahan video, jumlah kelompok yang memuat promosi, dan alasan F1 tiap fold berbeda. |
| 11–12 | Satu confusion matrix, F1 gabungan dan kesalahan yang terjadi. |
| 13–14 | Pengaruh fitur dan keterbatasan saat hiasan tidak terdeteksi. |
| 15–17 | Coba contoh offline atau tempel URL YouTube di `TAUTAN` lalu tekan Shift + Enter. |
| 18–19 | Status uji akhir, hasil utama dan kesimpulan yang bisa dipertanggungjawabkan. |

Coba “Jangan main slot gacor” dan “main di pulau777 auto maxwin” di sel 15. Bandingkan skor serta prediksinya. Keduanya contoh buatan untuk menjelaskan cara kerja model. Contoh ini tidak ikut menghitung F1.

## Data dan file proyek

Folder `data/` tidak diunggah ke Git. Jika berpindah komputer, salin empat CSV ini bersama proyek.

| Berkas | Isi dan kegunaan |
|---|---|
| `data/comments.csv` | 28.090 komentar sumber. `cid` dan `video_id` menyimpan rujukan asal, `text` memuat komentar dan `split` memisahkan pengembangan dari uji. `asal` dan `kanal` mencatat cara pengambilan dan kanal untuk data tambahan. Kolom akun dipakai untuk penyaringan. |
| `data/review.csv` | Sampel tinjauan pengembangan sebanyak 1.057 komentar. Jawaban yang sudah disimpan akan ditandai `checked = 1`. |
| `data/labelling_ai.csv` | Hasil untuk 25.015 ID pengembangan. Berisi kategori awal, jawaban pemeriksaan kedua, versi kedua prompt, prioritas, label awal, label hasil audit dan alasan perubahan. Target diambil dari `label_audit`, lalu ditimpa per ID jika tinjauan manusia sudah lengkap. Kolom audit tidak masuk ke fitur. |
| `data/test.csv` | 2.152 komentar dari 10 video untuk labelling manual. Kolomnya `cid`, `text`, `label` dan `checked`. Tidak ada prediksi atau saran LLM. |

Pembersihan dilakukan di memori. Sebanyak 28.090 baris sumber menjadi 28.072 setelah pembersihan awal. Deduplikasi membuang 905 salinan. Tersisa 2.152 komentar uji dan 25.015 komentar pengembangan. Dari bagian pengembangan, 809 disisihkan karena akun, 514 karena kemiripan teks atau teks tanpa huruf, dan 18 karena pola nama yang sama dengan uji. Totalnya **23.674 komentar** dari 22.007 nama akun, terdiri dari 18.645 komentar utama dan 5.029 balasan.

Untuk mengecek sumber secara pribadi, gunakan `https://www.youtube.com/watch?v=VIDEO_ID&lc=CID` dengan kedua ID dari CSV. Komentar publik bisa berubah atau hilang. Jangan bagikan data akun, isi CSV atau label pengembangan kepada penilai uji.

| Bagian | Fungsi |
|---|---|
| [README.md](README.md) | Panduan penggunaan, hasil sementara dan catatan belajar. |
| [pipeline.ipynb](pipeline.ipynb) | Penelitian, training, validasi, grafik dan pemindaian komentar YouTube. |
| [menu.py](menu.py) | Menu terminal untuk membuka notebook, scraping dan labelling. |
| [src/scraping.py](src/scraping.py) | Mencari video YouTube dan mengambil komentar serta balasan. Dipakai menu 2–3 dan sel 17. |
| [src/cleaning.py](src/cleaning.py) | Membersihkan teks, memisahkan video dan menyaring salinan, akun serta pola nama yang sama. Dipakai pada menu 4 dan di notebook. |
| [src/labelling.py](src/labelling.py) | Menghasilkan label pengembangan lewat LLM lokal bila diminta, memeriksa sumber label, menyiapkan sampel tinjauan dan membaca lembar manual. |
| [labelling/labelling.py](labelling/labelling.py) | Menjalankan halaman labelling manual di menu 5–6 dan menyimpan draf atau label ke CSV. |
| [labelling.html](labelling/labelling.html), [labelling.css](labelling/labelling.css), [labelling.js](labelling/labelling.js) | Struktur halaman, tema gelap dan aksi tombol untuk labelling. |
| [requirements.txt](requirements.txt), [.gitignore](.gitignore), [.gitattributes](.gitattributes) | Dependensi Python, pengecualian Git dan format akhir baris. |

Notebook memproses fitur, model dan hasil pemindaian di memori. Menu 2–4 memakai satu berkas `data/scraping.csv`. Sesudah mengambil komentar, `scraping.py` memanggil `bersihkan_hasil()` dari `cleaning.py`. Pilihan 4 memanggil fungsi yang sama tanpa menghubungi YouTube. Hasil beberapa sesi digabung, lalu ID dan teks berulang disaring. Data tersebut tidak masuk training otomatis. YouTube bisa membatasi komentar atau balasan yang dapat dibaca.

### Menjalankan tiap bagian dari folder proyek

| Perintah Python | Hasil |
|---|---|
| `python src/scraping.py --url "TAUTAN_VIDEO" --batas 100` | Ganti TAUTAN_VIDEO dengan URL YouTube. Ambil maksimal 100 komentar dan perbarui scraping.csv. |
| `python src/cleaning.py` | Bersihkan ulang scraping.csv yang sudah ada. |
| `python src/labelling.py` | Periksa sumber label yang aktif dan jumlah komentar siap latih tanpa mengubah jawaban. |

Untuk **memberi label**, gunakan `python menu.py` dan pilih 5 atau 6. Pada komputer temanmu, jalankan `python labelling/labelling.py` untuk langsung membuka data uji.

## Bagaimana LLM memberi label?

Kami mempertahankan label awal dan memproses tambahan data secara lokal menggunakan [Qwen3-4B-Instruct-2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507), [GGUF Q4_K_M dari Unsloth](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/tree/a06e946bb6b655725eafa393f4a9745d460374c9) dan [llama.cpp b9000](https://github.com/ggml-org/llama.cpp/releases/tag/b9000). Lihat [prompt dan contoh](src/labelling.py#L16-L53). Setiap permintaan hanya berisi pedoman tetap dan satu komentar pengembangan. Nama akun dari kolom author, ID, label lama dan skor model tidak disertakan. Penanda versi prompt pertama adalah `0ca39502caee` dan yang kedua `5d98caabd2fe`.

**Putaran pertama** menghasilkan kategori berikut.

| Kategori | Arti | Jumlah | Label |
|---|---|---:|---:|
| A | Percakapan biasa atau topik lain | 19.416 | 0 |
| B | Membahas judi tanpa promosi | 4.811 | 0 |
| C | Dugaan merek dengan bukti promosi belum cukup | 213 | 0 |
| D | Promosi langsung | 375 | 1 |
| E | Dugaan promosi terselubung | 200 | 1 |

**Pemeriksaan kedua.** Pada 25.015 teks pengembangan, Qwen memberi 3.073 jawaban C, 40 jawaban E dan tidak ada D. Perbedaan antara dua putaran memperlihatkan pengaruh instruksi. Kami memakai perbedaan ini untuk memilih kandidat pemeriksaan, tanpa otomatis mengganti label.

**Audit oleh Codex.** Pada 4.827 baris tambahan yang disimpan, putaran pertama menandai 342 promosi. Codex memeriksa kandidat dari kedua putaran, tulisan berhias dan pola nama. Cerita kekalahan dan permintaan pemblokiran sering keliru dianggap iklan. Beberapa rekomendasi dengan nama tersamar justru terlewat. Audit menambahkan 54 dan mencabut 214, sehingga tersisa 182 dugaan promosi sebelum pembersihan akhir. Angka pada tabel di bawah mencakup semua sumber.

| Perubahan dari label pertama | Jumlah |
|---|---:|
| Tetap 0 | 24.355 |
| Dari 0 ke 1 | 85 |
| Dari 1 ke 0 | 340 |
| Tetap 1 | 235 |

`label_ai` menyimpan jawaban pertama, `cek_kedua` menyimpan kategori kedua, dan `label_audit` menyimpan target setelah pemeriksaan AI. Setiap perubahan memiliki `alasan_audit`. Sebelum penyaringan terdapat 320 dugaan promosi. Setelah pemisahan akun tersisa 307 dan setelah penyaringan teks tersisa 299. Pemeriksaan pola nama menyisakan 281. Angka ini masih bisa berubah jika manusia menemukan salah label.

Ini **supervised learning** dengan label otomatis yang bisa keliru, sering disebut *weak supervision*. LLM membantu menyiapkan jawaban. Hanya Logistic Regression yang dilatih untuk memprediksi komentar baru. Notebook membaca CSV yang sudah jadi dan bisa dijalankan tanpa LLM.

### Apakah valid jika data latih diberi label LLM dan data uji diberi label manusia?

Ya, sebagai rancangan untuk mengukur apakah model yang belajar dari label otomatis dapat mengenali promosi menurut manusia. Penggunaan LLM sebagai pemberi label data latih sudah diteliti dalam [Want To Reduce Labeling Cost? GPT-3 Can Help](https://arxiv.org/abs/2108.13487). Hasil studi tersebut tidak menjamin bahwa label Qwen untuk komentar YouTube Indonesia sudah tepat.

1. **Selama pengembangan**, gunakan validasi per video untuk memeriksa kesesuaian dengan label LLM. Bandingkan sampel tinjauan dengan keputusan manusia untuk menemukan salah label. Sampel ini sengaja memperbanyak kasus mencurigakan sehingga persentase kesepakatan mentahnya tidak mewakili semua komentar.
2. **Sebelum pengujian**, tetapkan definisi promosi, model, fitur, C, pembobotan dan ambang. Jangan gunakan label uji untuk mengubah prompt atau mempelajari fitur. Prinsip pemisahan ini dijelaskan dalam [panduan data leakage scikit-learn](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage).
3. **Saat pengujian**, penilai hanya membaca komentar uji dan pedoman. Laporkan jumlah promosi, confusion matrix, precision, recall dan F1 menurut penilai itu. Jika hanya ada satu penilai, akui bahwa kesepakatan antarpenilai belum diukur. Bila memungkinkan, minta penilai kedua memeriksa sampel tanpa melihat jawaban pertama dan sepakati cara menyelesaikan perbedaan terlebih dahulu.
4. **Batas klaim.** Data uji berasal dari kumpulan video yang pernah ditinjau dalam pengembangan proyek sebelumnya. Walau tidak dipakai untuk training ini, klaim tentang video yang sepenuhnya baru lebih kuat jika kelak diuji lagi pada video yang baru dikumpulkan.

### Tinjauan pengembangan oleh pemilik proyek

Menu 5 mengacak **1.057 komentar**. Sebanyak 857 kasus prioritas mencakup semua promosi dari kedua putaran, seluruh koreksi dan kategori ragu dari putaran pertama. Tambahan 100 komentar dipilih dari kasus ragu lainnya dan 100 dari kategori yang tersisa dengan seed 42. Semua dugaan promosi hasil audit ikut diperiksa. Jika ada draf atau jawaban kosong, notebook tetap memakai label AI. Setelah pemeriksaan selesai, hanya jawaban pada ID yang ditinjau yang berubah. Penyaringan akun dan teks tetap berlaku.

<details>
<summary>Membuat ulang label dengan LLM lokal bila diperlukan</summary>

Lewati langkah ini untuk presentasi. **Untuk mengulang eksperimen gunakan salinan proyek terpisah** dengan `comments.csv` dan `test.csv` di folder data. Program melindungi hasil audit serta draf yang sudah ada. Gunakan model, versi dan prompt yang sama. Perubahan perangkat keras atau versi bisa menghasilkan keputusan yang berbeda. Perintah berikut mengasumsikan llama-server tersedia di PATH dan berkas GGUF ada di folder terminal pertama. Sesuaikan lokasi model jika perlu.

```sh
llama-server -m Qwen3-4B-Instruct-2507-Q4_K_M.gguf -ngl 99 -c 16384 -np 12 --kv-unified -fa on -ctk q8_0 -ctv q8_0 -b 1024 -ub 512 --no-context-shift --host 127.0.0.1 --port 18943 --no-webui -cram 0 --alias Qwen3-4B-Instruct-2507-Q4_K_M
```

Di terminal kedua jalankan perintah ini dari folder proyek.

```sh
python src/labelling.py --buat-label --cek-ulang --siapkan-tinjauan
```

Kedua prompt dapat dijalankan ulang, tetapi 425 keputusan koreksi memerlukan pemeriksaan isi komentar tersendiri. Untuk mereproduksi angka penelitian, gunakan `labelling_ai.csv` yang sudah diaudit. Putaran pertama menyimpan progres setiap 200 komentar. Menjalankan ulang perintah saat terputus akan melanjutkan file sementara jika sumber dan urutan ID cocok. Program menolak menimpa draf atau jawaban manusia pada lembar tinjauan. Jangan mengganti dataset atau prompt saat review sedang berjalan.

</details>

## Labelling uji oleh temanmu

Alat bawaan berjalan di komputer lokal. Jika nanti dihosting sendiri, batasi akses ke teman yang memberi label, pisahkan folder data uji dari proyek utama dan pastikan draf serta CSV tersimpan di penyimpanan persisten. Jangan unggah folder proyek beserta label LLM untuk penilai.

1. Di komputer yang sama pilih **menu 6**. Untuk komputer lain, cukup berikan folder [labelling/](labelling/) dan `data/test.csv` dengan susunan yang sama. Jalankan `python -m pip install pandas` sekali, lalu `python labelling/labelling.py`. Jangan sertakan jawaban AI, skor model, notebook atau hasil tinjauan.
2. Baca setiap komentar secara mandiri. Tekan **1** jika mempromosikan judi atau **0** jika berupa kritik, peringatan atau percakapan biasa. **S** untuk melewati dan **Ctrl + Z** untuk mengurungkan. Acuan utamanya adalah makna komentar.
3. Indikator menunjukkan bagian per 50 jawaban. Ada 43 bagian berisi 50 komentar dan satu bagian terakhir berisi 2 komentar. Pilih **Simpan draf & keluar** kapan saja. Buka lagi di folder yang sama. Tinjau kembali yang dilewati.
4. Setelah yakin, pilih **Simpan label ke CSV**. Sesudah semua 2.152 jawaban dikonfirmasi, kembalikan `data/test.csv` dan letakkan di folder data proyek. Draf saja belum dapat dipakai untuk evaluasi.
5. Setelah metode dan threshold ditetapkan, ubah `UJI_AKHIR` di sel 18 menjadi `True` dan jalankan notebook dari awal. Sel 19 menampilkan hasil akhir terhadap label manusia. Hindari menyetel model berdasarkan hasil uji yang sama.

## Panduan per baris

Buka bagian yang ingin dipelajari. Nomor baris notebook dihitung mulai dari 1 di setiap **sel kode**, termasuk baris kosong. Untuk file lain, nomor dimulai dari atas file. Baris yang membentuk satu instruksi dibahas bersama. Klik rentang baris file untuk membuka sumbernya di GitHub.

`def` mendefinisikan fungsi. Indentasi menunjukkan isi fungsi, kondisi atau perulangan. `return` mengembalikan hasil. Tanda `=` menyimpan nilai dan `==` memeriksa kesamaan. Indeks Python dimulai dari 0. Tanda `#` mengawali komentar yang tidak dijalankan.

### Notebook

<details>
<summary>Sel 01 · Mulai dari pertanyaan penelitian</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1 | Muat regex untuk mencari pola. |
| 3–5 | Siapkan Matplotlib (grafik), NumPy (operasi angka) dan pandas (tabel). |
| 6–9 | Ambil pembuat TF-IDF, Logistic Regression, alat evaluasi dan pembagi fold berdasarkan kelompok. |
| 10–12 | Gabungkan fitur dengan FeatureUnion, bungkus fungsi sendiri dengan FunctionTransformer, samakan skala dengan StandardScaler dan batasi kerja prosesor. |
| 14 | Impor pengambilan komentar dan pembuat tautan dari src/scraping.py. |
| 15 | Impor pembersihan teks dan pembagian video dari src/cleaning.py. |
| 16 | Impor daftar istilah, tabel penggantian dan pemeriksa jejak merek dari src/cleaning.py. |
| 17 | Impor pemilih sumber label dan pemeriksa lembar dari src/labelling.py. |
| 19–20 | Ubah desimal ke persen dua angka dengan koma. |
| 22–23 | Tentukan dua warna grafik dan ambang prediksi 0,5. |
| 24–27 | Aktifkan grafik gelap, atur lebar kolom dan cetak ambang yang digunakan. |

</details>

<details>
<summary>Sel 02 · Telusuri asal dan pembersihan data</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1 | Terima empat tabel dari siapkan_data. Urutannya mentah, terisi, pengembangan dan uji. |
| 2–3 | Beri nama setiap tahap. |
| 4–7 | Buat satu baris ringkasan per tahap. len menghitung komentar dan nunique menghitung video berbeda. |
| 9–10 | Set membuang pengulangan. Operator & mencari irisan ID video, lalu irisan kunci teks. |
| 11 | Hentikan notebook bila salah satu irisan berisi data. |
| 12–14 | Hitung baris yang tersisih dengan mengurangi jumlah sebelum dan sesudah setiap tahap. Cetak dua irisan untuk memeriksa pemisahan. |
| 15–16 | Tampilkan jumlah komentar dan video menurut sumber. Setiap video memakai satu kategori pengambilan. |

</details>

<details>
<summary>Sel 03 · Periksa label dan ketimpangan kelas</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Baca label Qwen per ID dan hitung promosi putaran pertama. |
| 3–6 | Hitung berapa label berubah ke 1 atau ke 0. Keduanya dilaporkan sebelum menyaring duplikat. |
| 7 | Pilih label terbaru dan terapkan koreksi manusia hanya jika tinjauan lengkap. |
| 8–11 | Tunjukkan jumlah data sebelum dan sesudah penyaringan akun, salinan, teks tanpa huruf dan pola nama. |
| 12–16 | Pastikan akun tidak tersebar di beberapa video dan tidak muncul di uji. Cek juga ID serta video. |
| 17–19 | Pastikan tidak ada jejak nama terdeteksi yang sama di komentar latih dan uji. Pemeriksaan hanya menggunakan teks. |
| 20–22 | Tandai ID dari perluasan. Penanda dipakai untuk membagi data dan tidak masuk ke fitur. |
| 23–24 | Tampilkan jumlah komentar, jumlah promosi dan proporsinya di kumpulan dasar dan tambahan. |
| 25–26 | Ambil label 1 dan hitung frekuensi promosi per video. |
| 27–29 | Periksa sumber label, jumlah baris dan keberadaan kedua kelas. |
| 30–32 | Hitung sebaran dan proporsi promosi. Rata-rata label biner sama dengan proporsi label 1. |
| 34 | Susun jumlah kelas 0 dan 1 dalam urutan tetap. |
| 35–38 | Buat grafik horizontal, beri angka dan ruang di ujung batang. |
| 39–42 | Cantumkan sumber label, hilangkan sumbu yang tidak perlu lalu tampilkan grafik. |

</details>

<details>
<summary>Sel 04 · Baca gaya tulisan dan konteks dalam 14 fitur</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Cari minimal tiga huruf diikuti dua atau tiga digit, dengan paling banyak satu spasi. |
| 4–5 | Rapikan masukan TF-IDF tanpa sapaan akun. |
| 7–15 | Cari istilah untuk ajakan, pujian, manfaat atau testimoni. Kehadiran kata hanya petunjuk. |
| 16–20 | Cari ungkapan peringatan dan dampak negatif. |
| 21–22 | Cari ungkapan yang membahas nama dan token campuran berisi setidaknya tiga huruf dan satu angka dengan panjang minimal lima karakter. |
| 24–25 | Kenali alamat web dan rentang simbol yang diperlakukan sebagai emoji. |
| 27–30 | Ambil potongan huruf, angka atau tanda dolar. Terapkan penggantian hanya untuk pencarian istilah. |
| 32–33 | Pertahankan kata yang terdapat dalam daftar, termasuk pengulangan. |
| 35 | Tentukan rentang kode Unicode yang dianggap hiasan. |
| 37–40 | Hitung simbol hias. Kembalikan 0 jika jumlahnya mencapai 80% dari banyak huruf. Ini perkiraan gaya tulisan. |
| 41–42 | Cari deretan hias dan digit setelah merapatkan spasi. Ambil panjang maksimum atau 0 bila kosong. |
| 44–48 | Tentukan urutan 14 fitur numerik yang akan diperiksa. |
| 50–53 | Buang sapaan akun, lalu siapkan teks asli dan versi huruf kecil untuk pemeriksaan pola. |
| 54–56 | Ukur panjang teks dan hitung kapital serta digit. |
| 57–61 | Kenali huruf hias, jejak merek dan token campuran. Rapatkan spasi sebelum angka yang ditulis terpisah untuk pembacaan token campuran. |
| 62–64 | Periksa apakah kata ajakan, peringatan atau pembahasan nama muncul dalam komentar. |
| 65–68 | Masukkan panjang hias. Hitung juga nama berangka dan kata kunci. |
| 69–73 | Hitung dua rasio, banyaknya emoji, panjang teks dan keberadaan URL. |
| 74 | Gunakan kemunculan bersama merek dan ajakan. Simpan juga indikator ajakan serta peringatan. |
| 75–78 | Periksa interaksi nama campuran dengan ajakan, nama dengan peringatan dan penyebutan nama tanpa kata ajakan. |
| 80–81 | Jalankan fungsi per komentar dan susun hasil menjadi matriks. |
| 83–85 | Siapkan contoh buatan. Bandingkan tiga konteks yang memakai nama sama. |
| 86 | Bentuk tabel dengan satu kolom untuk setiap fitur. |
| 87–89 | Sisipkan dua bentuk teks dan balik baris dengan kolom supaya mudah dibandingkan. |

</details>

<details>
<summary>Sel 05 · Susun tabel fitur dari komentar yang lolos pembersihan</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1 | Buat satu baris per komentar menggunakan fungsi fitur yang sama dengan pipeline. |
| 2 | Tambahkan kolom jawaban untuk diperlihatkan. Saat training, teks dan jawaban diberikan terpisah. |
| 3 | Periksa syarat 500 baris serta keunikan ID dan teks. |
| 4–5 | Cetak ukuran tabel dan tampilkan lima contoh. Pembulatan hanya untuk tampilan. |

</details>

<details>
<summary>Sel 06 · Lihat bagaimana TF-IDF mengubah teks menjadi angka</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1 | Siapkan tiga kalimat buatan. |
| 2 | Ambil satu kata dan dua kata berurutan. |
| 3 | Pelajari kosakata contoh dan ubah tiga kalimat menjadi angka. Kosakata ini hanya untuk latihan. |
| 4–5 | Pasangkan nama kolom dengan istilah dan tampilkan lima potongan yang mudah dibandingkan. |

</details>

<details>
<summary>Sel 07 · Bangun pipeline dan pahami Logistic Regression</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Gunakan pembersih yang sama pada kedua TF-IDF. min_df=2 menyaring istilah yang hanya muncul pada satu komentar latih. sublinear_tf mengurangi pengaruh pengulangan. |
| 3–5 | Satukan potongan 2–5 karakter dalam batas kata dan 1–2 kata berurutan. |
| 6–7 | Hitung 14 fitur dari teks yang bentuk hurufnya masih tersedia. Standardisasi tiap kolom memakai statistik data latih. |
| 8–9 | Buat satu Logistic Regression dan batasi pencarian koefisien hingga 2.000 iterasi. |
| 11–14 | Hitung perbandingan kelas dari bagian latih kumpulan dasar. Label validasi tidak ikut dihitung. |
| 15–18 | Beri setiap baris bobot awal 1. Pisahkan dua sumber untuk menghitung bobot, lalu cari video yang memuat promosi. |
| 19–20 | Jika suatu sumber tidak memiliki promosi, biarkan bobotnya tetap 1 sebelum normalisasi. |
| 21–22 | Bagi 1 dengan akar jumlah promosi di video yang sama agar satu video tidak mendominasi. |
| 23–24 | Tentukan total bobot promosi tiap sumber dari jumlah negatif sumber itu dan rasio dasar. Makin besar pangkat, makin besar pengaruh kelas langka. |
| 25 | Bagikan total bobot positif kepada contoh dari sumber tersebut mengikuti bobot per video. |
| 26 | Samakan rata-rata bobot dengan 1 agar skala regularisasi sebanding. Kembalikan bobot sesuai urutan contoh. |

</details>

<details>
<summary>Sel 08 · Pisahkan video dan pilih regularisasi serta bobot kelas</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–5 | Awali dengan satu grup per video. Buka daftar jejak nama agar setiap nama menempati satu baris. |
| 6–11 | Satukan video dasar dengan jejak nama yang sama, termasuk kaitan tidak langsung melalui video lain. |
| 13–16 | Pertahankan pembagian kumpulan dasar. Video tambahan hanya boleh masuk bagian latih. |
| 17–20 | Periksa pola nama yang menempel pada kata lain, pastikan jejak terdeteksi tidak beririsan dengan uji dan simpan jejak pengembangan untuk membagi data. |
| 21–22 | Laporkan jumlah komentar dasar dan tambahan. |
| 24–25 | Ubah skor menjadi label dengan ambang tetap 0,5. |
| 27–30 | Hitung kelompok tiap kelas di kumpulan dasar. Hindari validasi jika hanya ada satu kelas. |
| 31–35 | Buat beberapa pembagian berdasarkan kelompok video dasar. Mulai dengan maksimal lima fold. |
| 36–40 | Pastikan kedua kelas ada di tiap fold lalu hitung variasi relatif jumlah masing-masing kelas. |
| 41–45 | Ambil pembagian dengan jumlah kelas paling merata. Skor prediksi tidak dilihat saat memilih. |
| 47–51 | Cari posisi komentar dasar untuk validasi. Gunakan indeks posisi agar kode juga bekerja di fold internal. |
| 52–56 | Kumpulkan nama yang terdeteksi di validasi. Keluarkan video validasi dan semua video lain yang berbagi jejak dari bagian latih. |
| 57–60 | Pastikan bagian dasar yang dipakai untuk training masih memiliki dua kelas lalu simpan pasangan indeks. |
| 62–65 | Buat maksimal tiga fold internal. Jika tidak memungkinkan, gunakan C 0,01 dan pangkat 0,5. |
| 66–69 | Siapkan sembilan pengaturan dan ambil data latih serta validasi di setiap fold internal. |
| 70–71 | Periksa pemisahan video, pola nama dan sampel tambahan. |
| 72–75 | Pelajari kosakata, IDF dan skala pada latih. Terapkan ke validasi tanpa mempelajarinya kembali. |
| 76–81 | Latih Logistic Regression untuk setiap pasangan pengaturan dan simpan F1 internal. |
| 82–83 | Pilih rata-rata F1 tertinggi. Jika seri, ambil pasangan pertama. |
| 85–87 | Hentikan training jika hanya ada satu kelas atau ada ID di luar pengembangan. |
| 88–93 | Gunakan C dan pembobotan yang dipilih, latih pipeline lalu simpan pangkat untuk laporan. |
| 95–96 | Susun pembagian luar untuk menilai komentar dasar pada video yang disisihkan. |

</details>

<details>
<summary>Sel 09 · Ubah skor menjadi keputusan</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Terima teks dengan model terlatih. Kolom indeks 1 dari predict_proba berisi skor promosi. |
| 3–5 | Susun tabel teks dan skor yang dibulatkan untuk dibaca. |
| 6–7 | Tentukan satu prediksi menggunakan skor sebelum pembulatan. Fungsi ini dipakai lagi pada demo dan uji akhir. |

</details>

<details>
<summary>Sel 10 · Ukur hasil pada video yang belum dilihat</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Siapkan daftar hasil dan batasi penggunaan prosesor. |
| 3–4 | Ambil indeks latih serta validasi dari pembagian luar. |
| 5–8 | Pastikan jejak nama, video, ID dan teks model terpisah. Sampel tambahan dilarang masuk validasi. |
| 9–11 | Latih pada bagian latih, prediksi pada bagian validasi, lalu tambahkan jawaban acuan untuk menghitung kesalahan. |
| 12–13 | Hitung F1 latih dan validasi secara terpisah untuk setiap fold luar. |
| 14–17 | Ambil FP, FN dan TP. Catat jumlah sampel tambahan yang dipakai untuk training, kelompok positif dan pengaturan yang terpilih. |
| 18–20 | Simpan model, prediksi dan rincian untuk analisis fitur. |
| 22–24 | Gabungkan prediksi validasi. Pastikan setiap baris dasar masuk validasi tepat sekali dan tidak ada baris tambahan yang ikut dinilai. |
| 25–28 | Tampilkan tabel dengan kelompok positif, kesalahan dan skor per fold. |
| 29–30 | Ukur beda F1 latih dan validasi dengan nilai absolut agar selisih bertanda berlawanan tidak saling menghapus. |
| 31–33 | Laporkan nilai terendah, tertinggi dan simpangan baku lima F1 validasi. ddof=0 berarti pembagi varians sama dengan jumlah fold yang diamati. |
| 34–36 | Tunjukkan fold yang melewatkan seluruh promosi. |
| 37–43 | Gambar F1 latih dan validasi berdampingan, beri keterangan dan tampilkan. |
| 44–45 | Beri tahu jika kelompok belum cukup untuk validasi. |

</details>

<details>
<summary>Sel 11 · Baca confusion matrix, precision, recall dan F1</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Buat confusion matrix dengan urutan kelas 0 lalu 1. Baca isinya dari kiri ke kanan sebagai TN, FP, FN dan TP. |
| 3–5 | Hitung precision, recall, F1 serta accuracy. Simpan juga empat jumlah kesalahan dan prediksi benar. |
| 7–10 | Evaluasi satu tabel prediksi dan bagi grafik menjadi dua panel. |
| 11–17 | Isi panel kiri dengan empat ukuran dari kumpulan prediksi yang sama. Tulis persen dan hilangkan bingkai. |
| 19–21 | Gambar matriks di panel kanan. Baris adalah acuan dan kolom adalah prediksi. |
| 22–26 | Tulis singkatan dan jumlah pada setiap kotak dengan warna yang tetap terbaca. |
| 27–30 | Beri nama sumbu dan judul, tampilkan gambar dan kembalikan hasil perhitungan. |
| 32–34 | Hitung F1 gabungan sekali dari seluruh prediksi validasi. Angka ini diteruskan ke sel 19. |

</details>

<details>
<summary>Sel 12 · Cari tahu jenis kesalahannya</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Ambil empat bilangan dari hasil sel 11. |
| 3–6 | Tunjukkan pembagian untuk precision bila ada prediksi positif. Tangani keadaan ketika tidak ada. |
| 7–9 | Substitusikan jumlah kasus ke rumus recall, F1 dan accuracy. |
| 11–13 | Tandai komentar yang memiliki deretan hias terdeteksi. |
| 14–15 | Pisahkan baris yang memiliki nilai positif dan nilai nol untuk ukuran ini. |
| 16–17 | Buat dua penanda per baris, yaitu apakah labelnya promosi dan apakah model menandainya. |
| 18–20 | Operator & mengharuskan kedua syarat benar. Tanda ~ membalik syarat. Hitung TP, FN dan FP per kelompok. |
| 21–24 | Masukkan jumlah per kelompok ke tabel lalu tampilkan. Tidak ada training baru di sini. |

</details>

<details>
<summary>Sel 13 · Hitung kontribusi tiap kelompok fitur</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–4 | Ambil pemroses dan regresi terlatih, ubah teks ke matriks, lalu baca koefisien kelas promosi. |
| 5–6 | Hitung batas kelompok karakter, kata dan 14 kolom terakhir. |
| 7–10 | Kalikan setiap kelompok TF-IDF dengan bobotnya. Operator @ menjumlahkan hasil kali per baris. |
| 11 | Kalikan setiap fitur angka yang sudah distandardisasi dengan koefisiennya. |
| 12–14 | Tambahkan intercept ke jumlah kontribusi. Periksa bahwa nilai z cocok dengan decision_function milik model. |
| 16–19 | Pasangkan setiap model fold dengan komentar yang disisihkan ketika melatihnya. Ambil kontribusi pada baris itu. |

</details>

<details>
<summary>Sel 14 · Feature importance berdasarkan perubahan F1</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–4 | Tetapkan 20 pengulangan, seed 42, batas z yang setara dengan ambang skor dan wadah hasil. |
| 5–8 | Pilih satu kelompok fitur dan siapkan daftar perubahan F1 untuk tiap pengulangan. |
| 9–12 | Kurangi kontribusi awal dari z, lalu tambahkan kembali nilai dari komentar acak dalam fold yang sama. Tentukan prediksi setelah pengacakan. |
| 13–14 | Hitung selisih terhadap F1 gabungan dan kalikan 100 untuk memperoleh poin persentase. |
| 15–16 | Simpan rata-rata perubahan dan simpangan baku tiap kelompok. |
| 18–21 | Urutkan kelompok menurut penurunan F1 terbesar dan siapkan grafik. |
| 22–25 | Gambar batang, garis variasi pengacakan, dan garis nol. |
| 26–30 | Tulis angka di sisi grafik dan tempatkan penurunan terbesar di atas. |
| 31–34 | Tampilkan grafik dan cetak fitur dengan penurunan terbesar. Nilai itu mengukur ketergantungan model. |

</details>

<details>
<summary>Sel 15 · Latih model demo dan coba satu kalimat</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Latih pipeline untuk demo dengan seluruh data pengembangan berlabel. |
| 4–5 | Catat asal label pada model dan siapkan kalimat yang bisa kamu ganti. |
| 6–7 | Perlihatkan C, pangkat, ambang dan prediksi contoh. Contoh buatan ini tidak masuk pengukuran F1. |

</details>

<details>
<summary>Sel 16 · Jelaskan satu prediksi secara rinci</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Ambil kontribusi satu komentar. Sigmoid mengubah z menjadi skor antara 0 dan 1. |
| 3–5 | Tampilkan komentar, intercept, z, skor dan keputusan pada ambang yang sama. |
| 6–7 | Urutkan berdasarkan besar pengaruh tanpa menghilangkan tandanya. Tampilkan tabel kontribusi. |

</details>

<details>
<summary>Sel 17 · Demo langsung dari tautan YouTube</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1 | Tempel URL di antara tanda kutip. Biarkan kosong untuk menjalankan notebook tanpa internet. |
| 3–6 | Jika tautan kosong, tampilkan petunjuk dan kembalikan tabel kosong. |
| 7–13 | Ambil komentar. Jika URL salah, termasuk video uji, atau datanya kosong, berhenti dengan aman. |
| 15–16 | Prediksi per 200 komentar dan gabungkan hasilnya dalam urutan semula. |
| 17–18 | Buat tautan ke setiap komentar lalu pilih prediksi kelas 1 untuk ditinjau. |
| 19–20 | Laporkan sumber label, jumlah komentar, balasan dan dugaan promosi. |
| 21–24 | Batasi tampilan ke sepuluh temuan pertama agar mudah dibaca. |
| 25–27 | Tampilkan teks komentar sebagai teks biasa. Hanya kolom tautan buatan program yang dijadikan tautan aktif. |
| 28–30 | Kembalikan seluruh tabel dan simpan sebagai hasil_pindai di memori. |

</details>

<details>
<summary>Sel 18 · Pisahkan validasi dari uji akhir</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Matikan uji akhir secara bawaan dan kosongkan hasil sebelumnya. |
| 4–5 | Jika uji ditutup, tampilkan petunjuk labelling manual. |
| 6–9 | Hanya ketika uji dibuka, periksa 2.152 ID, kelengkapan label, ketiadaan draf dan keberadaan dua kelas. |
| 10–14 | Pastikan ID terpisah, prediksi dengan model yang sudah dilatih, pasang label acuan manual dan hitung metrik tanpa training ulang. |

</details>

<details>
<summary>Sel 19 · Simpulkan hasil dan batas penelitian</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Jika uji manual selesai, laporkan hasil uji itu. |
| 3–6 | Selama uji belum tersedia, tampilkan sumber label, ukuran sampel validasi dasar, F1 gabungan dan jumlah kesalahan validasi. |
| 7–9 | Jika ada promosi tanpa hiasan yang terdeteksi, laporkan berapa yang ditemukan. |
| 10–12 | Jelaskan status uji atau ketiadaan hasil bila validasi belum dapat dihitung. |

</details>

### Program dan konfigurasi

<details>
<summary>menu.py</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–8](menu.py#L1-L8) | Muat pembaca CSV dan JSON, pengelola jalur dan peluncur program. Temukan folder proyek dari lokasi menu.py. |
| [11–14](menu.py#L11-L14) | Cari CSV sesuai pilihan. Beri status bila belum ada. |
| [15–17](menu.py#L15-L17) | Baca kolom checked. Hanya nilai 1 dihitung sebagai label yang sudah diterapkan. |
| [18–22](menu.py#L18-L22) | Cari draf yang namanya sesuai CSV dan tambahkan jumlah jawaban serta komentar yang dilewati. |
| [25–28](menu.py#L25-L28) | Cari VS Code lalu buka pipeline.ipynb dari folder proyek. |
| [29–33](menu.py#L29-L33) | Jika perlu, buka JupyterLab atau berikan petunjuk membuka notebook. |
| [36–40](menu.py#L36-L40) | Menu 4 langsung membuka fungsi cleaning untuk memproses ulang CSV. |
| [42](menu.py#L42) | Muat fungsi utama scraping hanya saat pengguna ingin mengambil komentar. |
| [43–47](menu.py#L43-L47) | Minta tautan atau kata kunci. Enter tanpa isian membatalkan. |
| [48–53](menu.py#L48-L53) | Minta jumlah video dan batas komentar. Kirim pengaturan ke fungsi utama. |
| [56–61](menu.py#L56-L61) | Ulangi tampilan menu dan tulis pilihan notebook. |
| [62–69](menu.py#L62-L69) | Tampilkan pilihan scraping, progres kedua lembar dan tombol keluar. |
| [70–74](menu.py#L70-L74) | Baca pilihan, keluar dengan Q atau 0, atau buka notebook dengan 1. |
| [75–81](menu.py#L75-L81) | Arahkan 2–4 ke scraping, 5 ke pengembangan dan 6 ke uji. Beri petunjuk bila input keliru. |
| [82–89](menu.py#L82-L89) | Tangani kesalahan dan penghentian dengan keyboard sebelum kembali ke menu. |
| [92–96](menu.py#L92-L96) | Mulai menu ketika berkas dijalankan langsung dan tutup dengan rapi saat input berakhir. |

</details>

<details>
<summary>src/scraping.py</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–8](src/scraping.py#L1-L8) | Siapkan pembaca argumen, pengolah URL, pandas dan pengunduh komentar publik. |
| [10–13](src/scraping.py#L10-L13) | Muat cleaning saat dipanggil dari notebook maupun saat berkas dijalankan langsung. |
| [16–24](src/scraping.py#L16-L24) | Kenali ID langsung atau pisah URL menjadi nama situs, jalur dan parameter. |
| [25–34](src/scraping.py#L25-L34) | Dukung tautan pendek, watch, Shorts, live dan embed. Periksa format ID sepanjang 11 karakter. |
| [37–42](src/scraping.py#L37-L42) | Buat pengunduh dengan batas waktu dan catatan halaman yang sudah diambil. |
| [44–52](src/scraping.py#L44-L52) | Cegah permintaan halaman berulang dan laporkan halaman yang gagal diambil. |
| [55–59](src/scraping.py#L55-L59) | Baca hanya ID video dan kolom split untuk mendapatkan daftar video uji. |
| [62–71](src/scraping.py#L62-L71) | Tolak video uji dan siapkan penghitung serta tempat menyimpan komentar unik. |
| [72–77](src/scraping.py#L72-L77) | Ambil komentar dari yang terbaru. Saring teks kosong serta ID ganda dan simpan status balasannya. |
| [78–85](src/scraping.py#L78-L85) | Hitung balasan, patuhi batas bila diminta dan tampilkan progres setiap 100 komentar. |
| [86–95](src/scraping.py#L86-L95) | Beri tahu jika hasil terputus, kosong atau kurang balasan. Tutup koneksi dan kembalikan tabel. |
| [98–99](src/scraping.py#L98-L99) | Susun URL YouTube dengan ID video dan ID komentar yang sudah dikodekan untuk URL. |
| [102–110](src/scraping.py#L102-L110) | Cari video memakai yt-dlp tanpa mengunduh videonya. Kembalikan ID yang tersedia atau pesan bila pencarian gagal. |
| [113–124](src/scraping.py#L113-L124) | Daftarkan pilihan scraping dan validasi jumlah video serta batas komentar. |
| [126–130](src/scraping.py#L126-L130) | Kumpulkan ID dari URL dan hasil pencarian. |
| [132–139](src/scraping.py#L132-L139) | Kumpulkan komentar satu kali per video, lewati video uji dan serahkan hasilnya ke cleaning.bersihkan_hasil. |
| [142–146](src/scraping.py#L142-L146) | Izinkan pemanggilan langsung dari Python dan tampilkan kesalahan tanpa keluaran panjang. |

</details>

<details>
<summary>src/cleaning.py</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–8](src/cleaning.py#L1-L8) | Siapkan pengolah jalur, pola teks, Unicode dan pandas. DATA mengarah ke folder data proyek. |
| [11–13](src/cleaning.py#L11-L13) | Buang empat jenis tanda tak terlihat dan spasi tepi. Pertahankan penghubung emoji U+200D. |
| [16–19](src/cleaning.py#L16-L19) | NFKC menyamakan bentuk karakter. Regex merapatkan tiga karakter tunggal atau lebih yang dipisahkan satu spasi. |
| [22–23](src/cleaning.py#L22-L23) | Ubah teks normal ke huruf kecil dan satukan spasi berulang. |
| [26–27](src/cleaning.py#L26-L27) | Baca CSV sebagai teks. ID dan jawaban kosong dipertahankan apa adanya. |
| [30–34](src/cleaning.py#L30-L34) | Tambah kunci pembanding pada salinan tabel. Saring kunci kosong dan ID kosong atau ganda. |
| [37–42](src/cleaning.py#L37-L42) | Muat komentar lalu pastikan pembagian hanya dev dan test serta setiap video berada di satu bagian. |
| [43–45](src/cleaning.py#L43-L45) | Pertahankan satu baris per teks. Jika muncul di dua bagian, simpan salinan uji dan sisihkan salinan pengembangan. |
| [46–49](src/cleaning.py#L46-L49) | Cocokkan daftar ID uji tanpa memuat labelnya, lalu kembalikan keempat tabel. |
| [52–54](src/cleaning.py#L52-L54) | Hapus sapaan akun dalam teks untuk pemeriksaan kemiripan dan masukan model. |
| [57–63](src/cleaning.py#L57-L63) | Samakan ejaan akun. Sisihkan penulis yang muncul di uji. Pertahankan satu video per penulis. |
| [66–73](src/cleaning.py#L66-L73) | Buat kunci yang mengabaikan sapaan akun, simbol dan spasi untuk menyaring salinan. |
| [75–78](src/cleaning.py#L75-L78) | Dahulukan teks uji. Buang kunci tanpa huruf dan kunci berulang. Cek kemiripan tambahan jika panjangnya minimal 24 karakter. |
| [79–82](src/cleaning.py#L79-L82) | Ubah potongan lima karakter menjadi indikator ada atau tidak ada. Representasi ini hanya untuk mencari duplikat. |
| [83–88](src/cleaning.py#L83-L88) | Hitung cosine similarity dalam kelompok 256 baris agar hemat memori. Lewati baris uji. |
| [89–92](src/cleaning.py#L89-L92) | Sisihkan teks yang mencapai kemiripan 0,90 dengan teks sebelumnya yang dipertahankan. Kembalikan bagian pengembangan saja. |
| [95–100](src/cleaning.py#L95-L100) | Tetapkan istilah umum serta karakter pengganti untuk membaca penyamaran seperti g4c0r. |
| [101–105](src/cleaning.py#L101-L105) | Kenali pola akhiran nama termasuk penggantian o dengan 0 atau i dengan 1. |
| [106–107](src/cleaning.py#L106-L107) | Siapkan tabel untuk huruf kapital kecil dan huruf dalam kotak. |
| [110–113](src/cleaning.py#L110-L113) | Hapus sapaan akun, samakan bentuk dan rapatkan potongan pendek. |
| [114–116](src/cleaning.py#L114-L116) | Kumpulkan nama yang cocok, samakan ejaan dan abaikan istilah umum dalam daftar. |
| [119–122](src/cleaning.py#L119-L122) | Kumpulkan semua jejak nama yang terdeteksi dari teks uji. Fungsi ini tidak menerima label uji. |
| [123–124](src/cleaning.py#L123-L124) | Hanya pertahankan komentar pengembangan yang tidak berbagi jejak itu. Atur ulang indeks tabel. |
| [127–132](src/cleaning.py#L127-L132) | Satukan huruf yang mirip, ubah angka penyamaran dan hilangkan pemisah. Samakan juga akhiran wln dan win. Kunci ini hanya untuk memeriksa irisan. |
| [135–138](src/cleaning.py#L135-L138) | Cari pola nama yang cukup panjang dan memiliki akhiran tertentu untuk diperiksa lagi. |
| [139–143](src/cleaning.py#L139-L143) | Cari juga bentuk yang menempel pada kata lain. Gabungkan jejak asli dan hasil pencarian tanpa memberi label. |
| [146–151](src/cleaning.py#L146-L151) | Muat scraping.csv jika sudah ada. Tambahkan komentar baru ke daftar yang akan dibersihkan. |
| [152–155](src/cleaning.py#L152-L155) | Hentikan bila belum ada data. Gabungkan hasil serta buang ID atau teks yang berulang. |
| [156–160](src/cleaning.py#L156-L160) | Buat folder bila perlu. Tulis file sementara, ganti scraping.csv setelah penulisan selesai dan laporkan jumlah unik. |
| [163–167](src/cleaning.py#L163-L167) | Saat dijalankan langsung, bersihkan ulang scraping.csv dan beri tahu jika belum ada komentar. |

</details>

<details>
<summary>src/labelling.py</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–13](src/labelling.py#L1-L13) | Siapkan pembaca argumen, eksekusi paralel, JSON, pemeriksaan versi, koneksi lokal, pandas dan alat cleaning. |
| [16–18](src/labelling.py#L16-L18) | Tentukan nama LLM dan instruksi untuk membaca komentar sebagai data. |
| [19–24](src/labelling.py#L19-L24) | Jelaskan arti A sampai E dan perbedaan antara promosi, kritik dan komentar biasa. |
| [25–33](src/labelling.py#L25-L33) | Berikan contoh buatan untuk setiap kategori. Tidak ada teks dari video uji dalam contoh. |
| [35–41](src/labelling.py#L35-L41) | Prompt kedua mencari dugaan promosi yang perlu dibaca lagi dengan memberi perhatian pada penyamaran. |
| [43–49](src/labelling.py#L43-L49) | Simpan makna lima kategori. |
| [52–53](src/labelling.py#L52-L53) | Tandai versi dengan nama model dan 12 karakter awal hash setiap prompt. |
| [56–59](src/labelling.py#L56-L59) | Bungkus satu teks dengan format percakapan Qwen dan pisahkan isi komentar dari instruksi. |
| [60–62](src/labelling.py#L60-L62) | Batasi jawaban ke satu kode A–E. Gunakan temperature 0 dan koneksi ke komputer sendiri. |
| [63–68](src/labelling.py#L63-L68) | Kirim satu permintaan, baca jawaban JSON dan tutup koneksi. |
| [69–76](src/labelling.py#L69-L76) | Tolak kegagalan server, alias model berbeda, jawaban di luar pilihan atau teks yang terpotong. |
| [79–80](src/labelling.py#L79-L80) | Ubah D dan E menjadi 1, lalu A, B dan C menjadi 0. |
| [83–88](src/labelling.py#L83-L88) | Periksa susunan kolom dengan atau tanpa audit. Utamakan kategori C, D dan E. |
| [89–95](src/labelling.py#L89-L95) | Periksa versi kedua, pilihan kategori, target biner dan alasan setiap perubahan. Sertakan koreksi dalam tinjauan. |
| [96–99](src/labelling.py#L96-L99) | Pastikan ID unik dan jawaban, sumber, kategori serta prioritas konsisten. |
| [102–108](src/labelling.py#L102-L108) | Cegah penggantian sampel setelah labelling manusia dimulai. |
| [111–121](src/labelling.py#L111-L121) | Ambil hanya ID dan teks pengembangan. Lindungi koreksi AI dan pekerjaan manusia. |
| [122–126](src/labelling.py#L122-L126) | Lanjutkan hasil yang belum selesai hanya jika daftar ID dan versi sumber masih cocok. |
| [128–135](src/labelling.py#L128-L135) | Kerjakan maksimal 12 permintaan lokal bersamaan. Pasangkan setiap jawaban dengan ID yang sesuai. Hanya teks satu komentar yang dikirim per permintaan. |
| [136–139](src/labelling.py#L136-L139) | Simpan progres per 200 komentar ke file sementara dan tampilkan jumlah yang selesai. |
| [140–144](src/labelling.py#L140-L144) | Periksa kelengkapan serta kategori sebelum memperbarui labelling_ai.csv. |
| [147–152](src/labelling.py#L147-L152) | Pastikan kolom, ID dan teks lembar manual sesuai dengan sumber. |
| [153–158](src/labelling.py#L153-L158) | Periksa status, draf dan label yang telah dikonfirmasi. |
| [161–165](src/labelling.py#L161-L165) | Tolak label LLM yang kurang, berlebih atau berasal dari versi lain. |
| [168–175](src/labelling.py#L168-L175) | Baca data pengembangan, tolak penggantian hasil audit dan periksa status lembar manual. |
| [176–182](src/labelling.py#L176-L182) | Minta satu jawaban per teks tanpa memberikan label pertama ke Qwen. Catat kandidat dan pertahankan target awal. |
| [183–188](src/labelling.py#L183-L188) | Validasi dan simpan kedua putaran dalam CSV yang sama. |
| [191–196](src/labelling.py#L191-L196) | Utamakan kategori C, D dan E putaran pertama, D dan E putaran kedua serta semua koreksi AI. Pisahkan sisa kasus ragu. |
| [197–201](src/labelling.py#L197-L201) | Tambahkan hingga 100 kasus ragu lainnya dan 100 komentar biasa secara acak dengan seed 42. |
| [204–208](src/labelling.py#L204-L208) | Pastikan lembar bisa diperbarui dan belum ada pekerjaan manual. |
| [209–214](src/labelling.py#L209-L214) | Acak sampel dan simpan review.csv tanpa saran jawaban. |
| [217–224](src/labelling.py#L217-L224) | Periksa pemisahan ID dan video, lalu pilih label AI terbaru. |
| [225–231](src/labelling.py#L225-L231) | Ganti label yang ditinjau hanya saat lembar cocok, lengkap dan tidak ada draf. |
| [233–236](src/labelling.py#L233-L236) | Saring akun lintas video, cocokkan label dengan ID, lalu saring komentar yang mirip. |
| [237](src/labelling.py#L237) | Sisihkan contoh pengembangan yang berbagi pola nama dengan teks uji. |
| [238–240](src/labelling.py#L238-L240) | Periksa minimum data dan kembalikan tabel berlabel. |
| [243–248](src/labelling.py#L243-L248) | Siapkan pilihan untuk memberi label awal, menjalankan prompt kedua atau membuat lembar tinjauan. |
| [249–255](src/labelling.py#L249-L255) | Lakukan langkah yang diminta sesuai urutan. |
| [256–261](src/labelling.py#L256-L261) | Jika tanpa opsi, tampilkan status data. Hentikan proses dengan pesan yang jelas bila ada masalah. |

</details>

<details>
<summary>labelling/labelling.py</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–13](labelling/labelling.py#L1-L13) | Siapkan server lokal, pengelola berkas, pembaca tabel, pemeriksaan versi, kunci akses dan pembuka browser. |
| [16–20](labelling/labelling.py#L16-L20) | Pilih lembar review atau test dan baca CSV sebagai teks. |
| [21–26](labelling/labelling.py#L21-L26) | Periksa nama kolom, ID, status checked dan label yang sudah dikonfirmasi. |
| [28–36](labelling/labelling.py#L28-L36) | Jika komentar sumber tersedia, cocokkan ID dan teks berdasarkan pembagian video. Kembalikan lembar dan jalurnya. |
| [39–46](labelling/labelling.py#L39-L46) | Buat sesi, tentukan nama draf, catat versi isi awal dan mulai nomor langkah dari nol. |
| [47–51](labelling/labelling.py#L47-L51) | Petakan ID ke nomor baris dan siapkan daftar jawaban, komentar tertunda serta riwayat. Pulihkan jika ada draf. |
| [53–54](labelling/labelling.py#L53-L54) | Baca isi draf bila tersedia. |
| [56–61](labelling/labelling.py#L56-L61) | Periksa kecocokan versi CSV agar jawaban lama tidak diterapkan pada lembar yang berbeda. |
| [62–70](labelling/labelling.py#L62-L70) | Pulihkan jawaban dan riwayat. Tolak ID ganda, ID asing atau label yang tidak valid. |
| [72–74](labelling/labelling.py#L72-L74) | Temukan komentar berikutnya yang belum dijawab dan belum dilewati. |
| [76–84](labelling/labelling.py#L76-L84) | Siapkan data untuk browser berupa jenis lembar, nama file, progres dan jumlah draf. |
| [85–90](labelling/labelling.py#L85-L90) | Sertakan nomor komentar, teks, izin untuk mengurungkan dan nomor langkah saat ini. |
| [92–95](labelling/labelling.py#L92-L95) | Batalkan penyimpanan jika draf atau CSV telah diedit sesi lain. |
| [97–106](labelling/labelling.py#L97-L106) | Periksa versi, rangkai draf JSON, tulis sementara dan ganti draf sebelumnya. |
| [107–110](labelling/labelling.py#L107-L110) | Buang draf yang sudah kosong dan perbarui status sesi. |
| [112–117](labelling/labelling.py#L112-L117) | Salin tabel lalu masukkan setiap jawaban berdasarkan ID dan ubah checked menjadi 1. |
| [118–122](labelling/labelling.py#L118-L122) | Tulis CSV sementara, periksa versi lagi, terapkan CSV lalu hapus draf yang sudah diterapkan. |
| [124–132](labelling/labelling.py#L124-L132) | Tolak klik lama. Tangani keluar atau penyimpanan final terlebih dahulu. |
| [134–138](labelling/labelling.py#L134-L138) | Salin status agar perubahan baru diterapkan setelah penyimpanan berhasil. |
| [139–144](labelling/labelling.py#L139-L144) | Batalkan aksi terakhir sesuai jenisnya. |
| [145–147](labelling/labelling.py#L145-L147) | Tampilkan lagi komentar yang dilewati bila daftar utama sudah habis. |
| [148–157](labelling/labelling.py#L148-L157) | Simpan pilihan, catat riwayat, tolak perintah asing, simpan draf lalu naikkan nomor langkah. |
| [160–168](labelling/labelling.py#L160-L168) | Buat penangan permintaan dan siapkan respons dalam format yang sesuai. |
| [169–175](labelling/labelling.py#L169-L175) | Tetapkan jenis isi dan header browser, nonaktifkan cache lalu kirim respons. |
| [177–188](labelling/labelling.py#L177-L188) | Kirim HTML, CSS, JavaScript atau satu komentar melalui GET. Jalur lain ditolak. |
| [189–197](labelling/labelling.py#L189-L197) | Batasi permintaan POST ke alamat lokal dan bentuk data yang diharapkan. Periksa ukuran pesan. |
| [198–206](labelling/labelling.py#L198-L206) | Baca aksi, jalankan satu per satu dan hentikan server saat sesi selesai. |
| [207–212](labelling/labelling.py#L207-L212) | Kirim pesan kesalahan untuk permintaan rusak, versi yang berubah atau masalah penyimpanan. |
| [215–223](labelling/labelling.py#L215-L223) | Buka satu sesi pada alamat 127.0.0.1 dengan port yang tersedia. Tampilkan petunjuk. |
| [224–226](labelling/labelling.py#L224-L226) | Buka browser bila diminta dan layani permintaan hingga sesi berakhir. |
| [229–236](labelling/labelling.py#L229-L236) | Jalankan sebagai program Python mandiri. Buka lembar uji secara bawaan dan tangani penghentian. |

</details>

<details>
<summary>labelling/labelling.js</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–2](labelling/labelling.js#L1-L2) | Siapkan fungsi pencari elemen halaman dan status sesi. |
| [4–9](labelling/labelling.js#L4-L9) | Tulis nama lembar, jumlah komentar, draf dan komentar yang dilewati. |
| [10–14](labelling/labelling.js#L10-L14) | Aktifkan tombol sesuai status dan perbarui progres. |
| [15–21](labelling/labelling.js#L15-L21) | Tampilkan progres per 50 jawaban termasuk draf dan sisa seluruh lembar. Pengguna bisa berhenti di tengah bagian. |
| [22–27](labelling/labelling.js#L22-L27) | Tentukan apakah kartu atau layar akhir ditampilkan serta apakah aksi bisa dibatalkan. |
| [28–31](labelling/labelling.js#L28-L31) | Masukkan komentar sebagai teks biasa, sesuaikan tampilan teks panjang dan kembali ke awal teks. |
| [32–35](labelling/labelling.js#L32-L35) | Beri tahu tindakan yang baru saja disimpan. |
| [36–43](labelling/labelling.js#L36-L43) | Saat daftar habis, tampilkan jumlah komentar tertunda atau ajakan menyimpan jawaban. |
| [45–49](labelling/labelling.js#L45-L49) | Cegah dua permintaan bersamaan dan bersihkan pesan galat sebelumnya. |
| [50–55](labelling/labelling.js#L50-L55) | Ambil komentar lewat GET atau kirim aksi dan nomor langkah lewat POST. Periksa respons. |
| [56–66](labelling/labelling.js#L56-L66) | Sesudah sesi ditutup, tampilkan pesan sesuai status draf atau CSV dan matikan tombol. |
| [67–78](labelling/labelling.js#L67-L78) | Jika masih berjalan, perbarui kartu. Jika gagal, tampilkan masalah lalu lepaskan penanda sibuk. |
| [79–84](labelling/labelling.js#L79-L84) | Hubungkan aksi tombol, pedoman dan tombol keluar. |
| [85–92](labelling/labelling.js#L85-L92) | Tampilkan dialog konfirmasi yang menyebut jumlah label dan tujuan file. Sediakan pilihan kembali. |
| [93–96](labelling/labelling.js#L93-L96) | Kirim perintah terapkan setelah konfirmasi. |
| [97–104](labelling/labelling.js#L97-L104) | Abaikan pintasan selama dialog terbuka atau sesi selesai. Ctrl + Z mengurungkan aksi. |
| [105–109](labelling/labelling.js#L105-L109) | Terjemahkan 0, 1 dan S menjadi aksi lalu ambil komentar pertama ketika halaman siap. |

</details>

<details>
<summary>labelling/labelling.html</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–8](labelling/labelling.html#L1-L8) | Tetapkan bahasa Indonesia, karakter UTF-8, ukuran layar, judul tab dan stylesheet. |
| [9–16](labelling/labelling.html#L9-L16) | Tampilkan nama aplikasi, ikon SVG, pedoman dan tombol keluar. |
| [17–24](labelling/labelling.html#L17-L24) | Sediakan judul, informasi lembar, progres dan tombol simpan. |
| [25](labelling/labelling.html#L25) | Sediakan teks untuk target per 50 komentar. |
| [26–31](labelling/labelling.html#L26-L31) | Siapkan kartu untuk nomor, isi komentar dan pertanyaan labelling. |
| [32–35](labelling/labelling.html#L32-L35) | Hubungkan dua tombol jawaban dengan aksi 0 dan 1. |
| [36–37](labelling/labelling.html#L36-L37) | Tempatkan pemberitahuan akhir dan tombol untuk meninjau yang dilewati. |
| [38–44](labelling/labelling.html#L38-L44) | Sediakan tombol urungkan, status penyimpanan, lewati dan pesan galat. |
| [45–51](labelling/labelling.html#L45-L51) | Jelaskan cara membaca komentar dan berikan contoh kedua kelas. |
| [52–56](labelling/labelling.html#L52-L56) | Jelaskan pilihan lewati, pemulihan draf dan sifat penyimpanan final. |
| [57–64](labelling/labelling.html#L57-L64) | Buat dialog konfirmasi dengan tombol kembali dan setuju. |
| [65–67](labelling/labelling.html#L65-L67) | Muat JavaScript setelah elemen halaman siap dan tutup dokumen. |

</details>

<details>
<summary>labelling/labelling.css</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–3](labelling/labelling.css#L1-L3) | Atur ukuran elemen, warna tema gelap dan tipografi. |
| [4–8](labelling/labelling.css#L4-L8) | Atur tombol, sorotan, fokus keyboard, kondisi nonaktif dan ikon. |
| [9–15](labelling/labelling.css#L9-L15) | Tata header, nama aplikasi dan kelompok tombol. |
| [16–23](labelling/labelling.css#L16-L23) | Batasi lebar isi dan tata judul, nomor serta teks pendukung. |
| [24–27](labelling/labelling.css#L24-L27) | Warnai indikator progres untuk browser yang berbeda. |
| [28–31](labelling/labelling.css#L28-L31) | Atur latar kartu, dialog, bayangan serta nomor komentar. |
| [32–34](labelling/labelling.css#L32-L34) | Atur isi komentar pendek atau panjang dan pertanyaan di bawahnya. |
| [35–41](labelling/labelling.css#L35-L41) | Tempatkan dua pilihan, ikon, warna per kelas dan petunjuk keyboard. |
| [42–47](labelling/labelling.css#L42-L47) | Tata status, pesan galat, layar akhir dan tombol konfirmasi. |
| [48–52](labelling/labelling.css#L48-L52) | Sesuaikan tombol keluar, ringkasan progres serta dialog simpan. |
| [53–59](labelling/labelling.css#L53-L59) | Tata latar dialog dan hierarki teks. Sembunyikan elemen yang belum aktif. |
| [60–61](labelling/labelling.css#L60-L61) | Atur tinggi tombol dan umpan balik saat ditekan. |
| [62–67](labelling/labelling.css#L62-L67) | Sesuaikan jarak dan sembunyikan petunjuk keyboard pada layar sempit. |
| [68–72](labelling/labelling.css#L68-L72) | Perkecil font dan ikon untuk layar ponsel yang lebih kecil lagi. |

</details>

<details>
<summary>requirements.txt</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–2](requirements.txt#L1-L2) | pandas membaca CSV dan NumPy menghitung matriks. |
| [3–5](requirements.txt#L3-L5) | scikit-learn melatih model, Matplotlib menggambar grafik dan threadpoolctl membatasi jumlah thread. |
| [6](requirements.txt#L6) | youtube-comment-downloader mengambil komentar dan balasan. |
| [7–8](requirements.txt#L7-L8) | ipykernel menjalankan Python di notebook. Jinja2 membantu pandas menampilkan tabel HTML. |
| [9](requirements.txt#L9) | yt-dlp mencari video dari kata kunci. |

</details>

<details>
<summary>.gitattributes</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1](.gitattributes#L1) | Gunakan deteksi otomatis berkas teks di Git. |
| [2](.gitattributes#L2) | Pertahankan akhir baris LF untuk notebook agar perbedaan antarversi mudah dibaca. |

</details>

<details>
<summary>.gitignore</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–4](.gitignore#L1-L4) | Abaikan cache Python, lingkungan virtual dan salinan otomatis Jupyter. |
| [5–7](.gitignore#L5-L7) | Hindari memasukkan pengaturan lokal dan kode akses ke Git. |
| [8–10](.gitignore#L8-L10) | Abaikan draf labelling, file sementara dan arsip lokal. |
| [11](.gitignore#L11) | Simpan seluruh data penelitian di komputer pemilik proyek. |

</details>
