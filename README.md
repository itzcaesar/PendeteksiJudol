# Deteksi promosi judi online di komentar YouTube

Buka **[pipeline.ipynb](pipeline.ipynb)** untuk presentasi. Metode dikunci pada commit `e695e0f` dengan tag `metode-v1`. Gunakan [panduan per baris](#panduan-per-baris) untuk belajar kodenya.

**[Panduan hosting labelling di VPS](labelling/README.md)** · [Lembar uji berisi 2.152 komentar tanpa jawaban](labelling/lembar_uji.csv)

Untuk menjalankan labelling, cukup gunakan folder [labelling/](labelling/) dari branch `main`. Kode dan lembar awal tersedia untuk umum. Login, draf, jawaban dan data penelitian asli tetap terpisah. Untuk melihat hasil penelitian, buka keluaran notebook yang sudah tersimpan. Menjalankan ulang penelitian memerlukan [empat CSV lokal](#data-dan-file-proyek).

> **F1 gabungan 88,04% pada 18.901 komentar validasi berlabel AI.**
>
> Logistic Regression menemukan 92 dari 103 promosi (recall 89,32%). Dari 106 komentar yang ditandai, 92 cocok dengan label promosi (precision 86,79%). Uji akhir menunggu labelling manusia atas 2.152 komentar.

## Urutan singkat untuk menjelaskan hasil

| Buka | Yang ditunjukkan | Kalimat untuk presentasi |
|---|---|---|
| Sel 11 | [Confusion matrix](#cara-membaca-hasil) | “Dari 103 promosi menurut AI, model menemukan 92. Ada 11 yang lolos dan 14 komentar biasa yang ikut ditandai.” |
| Sel 10 | [F1 fold 1 dan 5](#mengapa-f1-fold-1-dan-5-masih-di-bawah-80) | “Delapan dari 11 promosi yang lolos berasal dari dua fold ini. Jumlah promosi di setiap fold juga berbeda.” |
| Sel 12 | [Analisis 11 komentar](#analisis-11-komentar-yang-lolos) | “Di nomor 3, penulis bilang tidak semua pemain bangkrut. Nomor 11 menawarkan tautan tanpa menuliskannya. Dua contoh ini menunjukkan mengapa konteks penting.” |
| Sel 19 | [Alasan mengunci metode](#mengapa-metode-dikunci) | “Kami berhenti menyetel fitur karena sudah membaca kasus yang lolos. Berikutnya kami menguji metode yang sama dengan label manusia.” |

## Mengapa metode dikunci?

Kami sudah memeriksa kesalahan validasi saat merancang fitur. Jika kami terus menambah aturan untuk kasus yang sama, skor validasi bisa naik tanpa ada bukti bahwa model lebih akurat pada video baru. Risiko ini disebut *overfitting terhadap data validasi*. Memisahkan video dan memilih C di dalam data latih membantu mencegah kebocoran saat training. Keduanya tidak menghapus pengaruh keputusan yang kita buat setelah membaca hasil validasi.

**Keputusan untuk uji akhir.** Pertahankan Logistic Regression, TF-IDF, 19 fitur numerik, penyaringan data, pembagian berdasarkan kelompok video, sampling, bobot kelas, cara memilih C dan ambang 0,5 dari versi `e695e0f`. Nilai C tetap dipilih di bagian latih sesuai sel 08. Metode yang sama dipakai di semua fold. Jangan menambah aturan khusus untuk 11 komentar ini atau mengubah label agar F1 naik.

Tag Git menandai versi kode. CSV berada di komputer lokal. Untuk mengulang validasi ini, pertahankan data sumber dan label pengembangan yang sama. Lembar menu 5 yang sudah lengkap otomatis mengganti sebagian label saat notebook dijalankan ulang. Simpan perubahan tersebut untuk eksperimen terpisah. [Menu 6](#labelling-uji-oleh-temanmu) tetap digunakan untuk uji akhir.

## Dari mana datanya?

Kami mencari **promosi judi online** di komentar publik YouTube. Ajakan, penawaran dan testimoni yang mempromosikan layanan masuk kelas 1. Kritik, peringatan, keluhan dan percakapan tanpa bukti promosi masuk kelas 0. Sebuah komentar bisa menyebut situs karena penulisnya ingin situs itu diblokir.

Kami memakai `yt-dlp` untuk mencari video dan `Pengunduh` dari [src/scraping.py](src/scraping.py) untuk membaca komentar publik beserta balasannya. Satu baris mewakili satu komentar. Kolom `asal` mencatat kelompok sumber dan `split` memisahkan pengembangan dari uji.

| Sumber pengembangan | Video | Teks unik berlabel | Lolos pembersihan | Promosi menurut AI |
|---|---:|---:|---:|---:|
| Kumpulan awal | 41 | 8.463 | 7.882 | 12 |
| Pencarian umum, termasuk olahraga, musik dan podcast | 85 | 2.979 | 2.844 | 3 |
| Unggahan kanal hiburan, teknologi, berita dan gim | 88 | 2.986 | 2.772 | 21 |
| Pencarian khusus berita, pengalaman dan edukasi tentang judi | 48 | 5.760 | 5.403 | 67 |
| **Dasar untuk validasi** | **262** | **20.188** | **18.901** | **103** |
| Tambahan khusus training | 443 | 4.827 | 4.773 | 178 |
| Teks biasa pilihan khusus training | 18 | 20 | 20 | 10 |
| **Kandidat sebelum sampling** | **723** | **25.035** | **23.694** | **291** |

### Mengapa hanya menambahkan 20 komentar?

Kali ini kami mencari promosi yang ditulis tanpa huruf hias. Kami membandingkan pengakuan kerugian, peringatan dan penggunaan kata seperti *gacor* dalam gim atau sepak bola dengan komentar yang benar-benar mengajak atau merekomendasikan layanan.

| Langkah | Hasil |
|---|---:|
| Video baru yang menghasilkan komentar | 99 |
| Komentar dan balasan yang berhasil dibaca | 14.279 |
| Kandidat tulisan biasa yang dibaca Qwen dalam dua putaran | 990 |
| Dipilih setelah diperiksa oleh Codex | 20 |
| Dugaan promosi dengan huruf biasa | 10 dari 10 video |
| Pembanding tanpa promosi | 10 |

Pencarian meliputi berita, pengalaman pribadi, edukasi, olahraga dan gim. Kami membaca urutan populer dan terbaru, maksimal 140 komentar per urutan pada pencarian pertama dan 85 pada pencarian kedua. Dari 178 video dengan catatan pengambilan, 79 tidak menghasilkan komentar. Tujuh dari 99 video yang menghasilkan komentar hanya terbaca sebagian. Pengambilan dihentikan karena respons YouTube berulang kali tidak dapat dibaca.

Kami melewati video dan akun yang sudah ada, menyaring salinan, memeriksa karakter sebelum normalisasi dan mencari kandidat dari pola nama, istilah judi, transaksi serta ajakan. Simbol dan emoji masih bisa ada, tetapi huruf dan angka pada sampel baru adalah karakter ASCII biasa. Semua contoh baru bernilai nol pada fitur huruf hias. Satu nama yang ditulis renggang tetap bisa termasuk tulisan biasa.

Dari 990 kandidat, putaran pertama Qwen menandai 120 sebagai D atau E. Banyak komentar membicarakan kerugian. Kami memeriksa konteks komentar yang akan disimpan, mencari ajakan atau rekomendasi, membatasi paling banyak dua komentar per video, dan memilih 10 contoh per kelas. Pada 20 komentar yang disimpan, putaran pertama menandai 9 promosi. Codex menambahkan 3 dan mencabut 2. Alasan tiap perubahan tercatat di CSV. **Semua keputusan ini masih berasal dari AI.** Tidak ada 970 kandidat sisanya yang ditambahkan sebagai label negatif. Hasil ini tidak mengukur seberapa sering iklan muncul di YouTube.

<details>
<summary>Riwayat pengumpulan data sebelumnya</summary>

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

</details>

### Mengapa model demo memakai 3.386 komentar?

Dari 23.694 kandidat, 291 berlabel promosi dan 23.403 lainnya berlabel bukan promosi. Proporsi awal 1,23%. Dari 291 promosi, 126 tidak memiliki huruf hias yang terdeteksi. Semua 291 tetap dipakai untuk model demo.

| Kelompok yang dipilih di sel 07 | Jumlah |
|---|---:|
| Seluruh dugaan promosi dari 94 video | 291 |
| Komentar lain yang berpotensi tertukar dengan promosi atau sudah diperiksa pada sampel terbaru | 2.026 |
| Sampel acak sekitar 5% dari sisa komentar biasa | 1.069 |
| **Total untuk training model demo dari 610 video** | **3.386** |

Ini disebut *undersampling*. Rasionya berubah dari sekitar satu promosi per 80 komentar lain menjadi satu per 11. Angka 5% adalah pilihan praktis agar latihan tetap kecil. Kami mempertahankan komentar dengan pola nama, huruf hias, nama campuran disertai ajakan, ajakan transaksi, dua kata kunci atau lebih dan 20 contoh terbaru. Kriteria itu menentukan apakah sebuah baris latih tetap dipakai, tanpa menentukan nilai prediksi.

**Mengapa masih ada bobot?** Bila hanya 5 dari 100 percakapan biasa diambil, tiap contoh acak mewakili 20 percakapan. Kolom `wakil` menyimpan jumlah tersebut. Kolom ini hanya dipakai untuk menghitung bobot saat training. Pengaturan terpisah mengurangi dominasi satu video yang penuh iklan. Sampling bisa menghilangkan informasi, jadi dampaknya diukur pada video validasi yang sama.

## Cara menjelaskan metode

“Untuk setiap komentar, kami hitung ciri gaya tulisan dan isi teks. Logistic Regression menggabungkan semua ciri itu menjadi satu skor. Jika skornya mencapai 0,5, komentar ditandai untuk ditinjau manusia. Kami menguji kemampuan model pada video yang tidak dipakai saat melatihnya.”

1. **Siapkan data.** Pisahkan video pengembangan dari video uji, lalu bersihkan data. Qwen memberi label awal untuk pengembangan. Codex meninjau kandidat dan mencatat koreksi beserta alasannya. Temanmu memberi label pada komentar uji secara independen.
2. **Baca satu komentar dengan dua cara.** Hitung 19 fitur numerik dan representasikan kata serta potongan karakter dengan TF-IDF. Satu komentar tetap menjadi satu baris.
3. **Latih satu jenis model.** Logistic Regression cocok untuk klasifikasi dua kelas. Koefisiennya bisa ditelusuri sampai ke kontribusi masing-masing fitur. Regularisasi L2 membatasi bobot yang terlalu besar. Hanya data latih yang menentukan kosakata, skala, bobot dan nilai C.
4. **Nilai hasil dengan satu ukuran utama.** Setiap komentar dasar diprediksi tepat satu kali saat video asalnya disisihkan. Gabungkan kelima hasil validasi lalu hitung F1. Sampel tambahan hanya masuk bagian latih. Pembagian internal mengikuti aturan yang sama untuk memilih kekuatan regularisasi.
5. **Gunakan model untuk demo.** Setelah validasi, ambil sampel dari kumpulan pengembangan dan latih ulang pipeline. Setiap komentar baru mendapat satu skor dan satu keputusan. Tidak ada aturan tambahan yang menimpa prediksinya.

## Mengapa teks dinormalisasi?

Bandingkan dua baris buatan di sel 04. Saat membaca teks, Python menyamakan bentuk Unicode yang sepadan dengan NFKC dan kode mengubahnya menjadi huruf kecil. Teks asli tetap tersedia untuk mengenali cara penulisan. [Dokumentasi Unicode Python](https://docs.python.org/3/library/unicodedata.html#unicodedata.normalize)

| Teks asli | Masukan TF-IDF | Panjang huruf hias |
|---|---|---:|
| DORA77 bikin cerah | dora77 bikin cerah | 0 |
| 𝘿𝙊𝙍𝘼𝟳𝟳 bikin cerah | dora77 bikin cerah | 6 |

Tanpa penyamaan ejaan, dua tulisan itu bisa menghasilkan potongan kata atau karakter yang berbeda. Kalau hanya menyimpan hasil normalisasi, kita kehilangan informasi bahwa tulisan kedua memakai huruf hias. Panjang hias tetap dipakai karena sebagian iklan tidak memuat kata ajakan yang jelas. Untuk pola nama, kami menambahkan informasi apakah komentar juga berisi ajakan, peringatan atau sekadar menyebut nama. Standardisasi angka di sel 07 bertujuan menyamakan skala antarfitur.

**Apakah model hanya mengandalkan huruf hias?** Dalam 20 pengacakan per fitur, F1 turun rata-rata 29,97 poin persentase saat *Huruf hias* diacak, 10,13 poin saat *Pola promosi singkat* diacak, 8,46 poin untuk *Nama khas* dan 6,67 poin untuk *Merek dan ajakan langsung*. Huruf hias masih paling berpengaruh, walaupun model bisa menemukan 37 dari 46 promosi saat fitur tersebut bernilai nol.

**Mengapa ada batang negatif?** Saat *Kata kunci* diacak, F1 naik rata-rata 0,40 poin. Beberapa komentar bisa menyebut kata judi untuk mengkritik iklan. Nilai yang kecil atau negatif juga bisa terjadi karena fitur lain membawa informasi serupa. Kita perlu melatih ulang model untuk mengetahui dampak menghapus suatu fitur.

## Cara membaca hasil

| Acuan AI | Prediksi bukan promosi | Prediksi promosi |
|---|---:|---:|
| Bukan promosi | 18.784 benar (TN) | 14 salah ditandai (FP) |
| Promosi | 11 terlewat (FN) | 92 ditemukan (TP) |

**F1 = 2 × TP / (2 × TP + FP + FN) = 184 / 209 = 88,04%.** Precision 86,79% berarti 92 dari 106 komentar yang ditandai cocok dengan label promosi. Recall 89,32% berarti 92 dari 103 promosi ditemukan.

### Mengapa accuracy mencapai 99%?

Kelas sangat timpang. Hanya 103 dari 18.901 komentar validasi berlabel promosi, sekitar 0,54%. Accuracy menjawab berapa banyak komentar **dari kedua kelas** yang diprediksi dengan benar.

- Model benar pada 18.784 komentar biasa dan 92 promosi. Accuracy = 18.876 / 18.901 = **99,87%**.
- Jika semua ditebak biasa, accuracy sudah 18.798 / 18.901 = **99,46%**. Semua promosi terlewat, jadi recall promosi dan F1 sama-sama 0%.
- Selisihnya 0,41 poin persentase, dihitung sebelum pembulatan. Karena itu, gunakan F1 gabungan sebagai hasil utama dan periksa jenis kesalahannya di sel 12.

| Fitur huruf hias | Promosi ditemukan | Terlewat | Salah ditandai | Recall |
|---|---:|---:|---:|---:|
| Nilai di atas nol | 55 dari 57 | 2 | 3 | 96,49% |
| Nilai nol | 37 dari 46 | 9 | 11 | 80,43% |

### Mengapa F1 fold 1 dan 5 masih di bawah 80%?

Dari 11 komentar berlabel promosi yang lolos, **8 berasal dari dua fold ini**. F1 menggabungkan *precision* dan *recall*. Di fold 1, precision tepat 80% tetapi recall lebih rendah. Di fold 5, keduanya di bawah 80%. Precision menjawab “Dari yang ditandai, berapa yang benar?” Recall menjawab “Dari semua promosi, berapa yang ditemukan?”

| Fold | Ditemukan (TP) | Salah ditandai (FP) | Terlewat (FN) | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 2 | 3 | 8/10 = 80,00% | 8/11 = 72,73% | **76,19%** |
| 5 | 11 | 3 | 5 | 11/14 = 78,57% | 11/16 = 68,75% | **73,33%** |

**Fold 1 · Pujian bercampur dengan kata negatif.** Ketiga promosi yang lolos memicu fitur *Peringatan*. Contohnya, “nggak semua orang bangkrut” dilanjutkan dengan cerita tentang kemenangan. Pola kata mengenali *bangkrut*, tetapi tidak menangkap arti *nggak semua* dalam fitur itu. Dua komentar lain salah ditandai, termasuk pembahasan seri ponsel yang namanya mengandung angka.

**Fold 5 · Cerita dan tawaran tersamar.** Kelima komentar yang lolos tidak memicu fitur *Nama khas*. Dua testimoni bercerita tentang teman, satu nama dipecah dengan spasi, satu komentar memakai kode dan singkatan, dan satu menawarkan tautan lewat pesan pribadi. Dibandingkan versi sebelumnya, salah deteksi turun dari 15 menjadi 3, tetapi jumlah promosi yang ditemukan juga turun dari 14 menjadi 11.

**Cara menghitungnya.** Gunakan F1 = 2 × TP / (2 × TP + FP + FN). Fold 1 menghasilkan 16 / (16 + 2 + 3) = **76,19%**. Fold 5 menghasilkan 22 / (22 + 3 + 5) = **73,33%**. Komentar biasa yang dikenali dengan benar (TN) tidak masuk rumus ini.

**Mengapa F1 gabungan bisa lebih tinggi?** Sel 11 menghitung F1 dari total lima fold, yaitu 2 × 92 / (2 × 92 + 14 + 11) = 184 / 209 = **88,04%**. Fold 3 sendiri menyumbang 43 temuan dari 44 promosi. Pada fold 1, satu promosi mewakili 1/11 atau 9,09 poin persentase recall. Pada fold 3, satu promosi hanya mewakili 1/44 atau 2,27 poin.

<details>
<summary>Riwayat perbaikan dari versi 5418e26 ke versi yang dikunci</summary>

**Fold 1 pada versi lama.** Hanya satu dari 11 promosi memicu fitur huruf hias. Pada versi sebelumnya model menemukan 6, melewatkan 5 dan salah menandai 2 komentar. Recall hanya 6/11 = 54,55%. Dua kesalahan berasal dari cara membaca bahasa sehari-hari. Kata *temani* ikut terbaca sebagai *teman* dan *habis mampir* dianggap peringatan. Tiga kasus lain mencampur pujian dengan kata bernada negatif, cerita pribadi atau pernyataan yang menyangkal kerugian.

**Fold 5 pada versi lama.** Model menemukan 14 dari 16 promosi tetapi juga menandai 15 komentar biasa. Precision hanya 14/29 = 48,28%. Sebelas dari 15 kesalahan itu memicu fitur lama *Cerita tentang orang lain*, misalnya saat penulis membahas teman yang susah berhenti bermain.

**Apa yang kami periksa?** Di sampel latih fold 5, hanya 4 dari 177 komentar yang memicu kolom cerita berlabel promosi. Meskipun begitu, setelah memperhitungkan fitur lain dan bobot kelas, model lama memberi kolom itu bobot positif. Ketika kami menghitung ulang skor dengan kontribusi kolom tersebut dibuat nol tanpa melatih ulang, 8 dari 11 salah deteksi tadi turun di bawah ambang, tetapi 2 promosi yang tadinya dikenali juga ikut turun. Pemeriksaan ini hanya untuk memahami perilaku model lama. Kami tidak memakai skor yang diubah untuk menghitung F1.

**Perbaikan di sel 04.** Kami membuang kolom cerita. Sebutan seperti *teman* tetap membantu membaca konteks ajakan. Kami juga membedakan *teman* dari *temani* dan mengenali beberapa penggunaan *habis* sebagai penanda waktu. Saat membaca nama dan klaim kemenangan, model mendapat informasi dari pola nama tersamar dan variasi ejaan seperti *JP* atau *jepe*. Model tetap **Logistic Regression**, dengan ambang 0,5 untuk semua komentar.

**Hasil setelah perbaikan.** Fold 1 menemukan 8 dari 11 promosi (recall 72,73%). Fold 5 menandai 14 komentar. Sebanyak 11 cocok dengan label promosi (precision 78,57%). Jumlah salah deteksi di fold 5 berubah dari 15 ke 3. F1 fold 1 naik dari 63,16% ke 76,19% dan F1 fold 5 naik dari 62,22% ke 73,33%. Sebelas komentar biasa yang sebelumnya memicu fitur cerita kini tidak lagi ditandai. Namun, model melewatkan tiga promosi tambahan di fold 5, termasuk dua testimoni yang berbentuk cerita. Recall fold 5 turun dari 87,50% menjadi 68,75%.

</details>

### Analisis 11 komentar yang lolos

Label AI menandai 103 promosi. Model menemukan 92 dan melewatkan 11. **Sebelas kesalahan ini disebut false negative (FN)** dan berasal dari 9 video. Skor di bawah 0,5 masuk kelas biasa. Setiap skor berasal dari validasi saat video asal komentar disisihkan dari training. Ringkasan ini menyamarkan akun dan nama layanan. Nomor 1–11 mengikuti urutan fold. Kolom terakhir berisi dugaan berdasarkan isi teks dan fitur yang aktif.

| No. | Fold | Isi komentar | Skor | Petunjuk yang sulit dibaca |
|---:|---:|---|---:|---|
| 1 | 1 | Mengaku kembali percaya setelah mengenal suatu layanan | 0,032 | Kata *hancur* memicu peringatan. Kalimatnya justru memuji layanan itu. |
| 2 | 1 | Bercerita tentang setoran kecil dan hasil mingguan | 0,011 | Ada kata *kalah*. Ceritanya juga melebihi batas 25 kata untuk fitur promosi singkat. |
| 3 | 1 | Teman membeli motor dari hasil kemenangan | 0,032 | Penulis menyangkal bahwa semua pemain bangkrut. Kata *bangkrut* tetap terbaca sebagai peringatan. |
| 4 | 2 | Menyarankan taruhan bola saat membandingkannya dengan slot | 0,010 | Tidak ada nama layanan. Maksudnya bisa berupa pendapat atau ajakan. |
| 5 | 3 | Menyebut nama layanan dan nominal lima ribu | 0,056 | Fitur *Nama khas* aktif, tetapi tidak ada tawaran yang jelas. |
| 6 | 4 | Mengaku modal kecil berubah menjadi uang lebih banyak | 0,303 | Nama terpecah dan satuan uang disingkat. Ada petunjuk ajakan, tetapi skor tetap rendah. |
| 7 | 5 | Mengaku menang jutaan dan membagikan kode | 0,010 | Singkatan dan angka pengganti huruf menyamarkan rujukan. |
| 8 | 5 | Membahas risiko judi lalu menyebut jackpot teman | 0,318 | Ada pembahasan risiko sekaligus klaim kemenangan. Maksudnya perlu diperiksa manusia. |
| 9 | 5 | Mengaku temannya kaya setelah sering bermain | 0,267 | Ada huruf hias, tetapi cerita tentang teman tidak terbaca sebagai ajakan langsung. |
| 10 | 5 | Memuji hasil besar dari suatu layanan | 0,206 | Nama dipisah dengan spasi. Fitur *Merek dan ajakan langsung* aktif, sedangkan *Nama khas* tidak. |
| 11 | 5 | Menawarkan tautan judi lewat pesan pribadi | 0,009 | Penulis menawarkan tautan tanpa menuliskan URL. |

**Pola yang berulang.** Sembilan komentar memiliki nilai *Huruf hias* nol. Hanya nomor 8 dan 9 yang memicu fitur itu. Fitur *Pola promosi singkat* tidak aktif pada satu pun dari 11 kasus. Ini membantu menjelaskan kesulitan model. Setiap keputusan tetap berasal dari gabungan seluruh fitur.

**Seberapa yakin kita pada labelnya?** Nomor 8 awalnya masuk kategori B, pembahasan judi tanpa promosi. Audit AI mengubahnya menjadi promosi karena nama layanan dikaitkan dengan kemenangan. Karena kedua tafsir masuk akal, kami tetap menghitungnya sesuai label yang sudah ditetapkan dan mencatat keraguan ini.

**Mengapa tidak menurunkan ambang?** Skor tertinggi di tabel hanya 0,318 dan tujuh skor di bawah 0,1. Menurunkan ambang dari 0,5 ke 0,4 tetap melewatkan semuanya. Kesebelas komentar ini juga lolos pada tiga pembagian video tambahan. Kami memakai hasil ini untuk menjelaskan keterbatasan model dan mempertahankan ambang 0,5.

Nomor 1–5, 7 dan 11 juga lolos di versi `5418e26`. Nomor 6, 8, 9 dan 10 sebelumnya terdeteksi. Angka ini menunjukkan bahwa perubahan fitur bisa memperbaiki sebagian kesalahan sekaligus memunculkan kesalahan lain. Ketiga pembagian tambahan memakai ulang data pengembangan. Rinciannya ada di [pemeriksaan stabilitas](#apakah-hasilnya-lebih-stabil).

<details>
<summary>Verifikasi 11 kasus dari prediksi yang sudah ada</summary>

Setelah sel 12, jalankan potongan ini di sel kosong untuk menghitung ulang kasus yang terlewat. Kolom *Acuan* berisi label AI. Hasilnya berurutan sesuai tabel di atas. Tidak ada teks asli atau ID yang ditampilkan.

```python
for nomor_fold, bagian in enumerate(hasil_fold, start=1):
    lolos = bagian.Acuan.eq(1) & bagian.Prediksi.eq(0)
    for skor in bagian.loc[lolos, "Skor"]:
        print(f"Fold {nomor_fold} · {skor:.3f}".replace(".", ","))
```

Semua 11 kasus masuk sampel tinjauan pengembangan di menu 5. Jika kelak ditinjau, berikan lembar yang diacak tanpa skor atau saran model. Peninjau sebaiknya membaca semua contoh yang dipilih, termasuk prediksi yang benar. Pisahkan tinjauan itu dari labelling uji di menu 6.

</details>

### Recall promosi tanpa huruf hias

Pada kelompok dengan nilai *Huruf hias* nol, model menemukan **37 dari 46 promosi (80,43%)**, sebelumnya 34 dari 46 (73,91%). Lima yang tadinya lolos kini terdeteksi. Dua yang sebelumnya terdeteksi kini lolos. Salah deteksi turun dari 19 menjadi 11. Pada kelompok dengan huruf hias, sebelumnya semua 57 promosi ditemukan. Kini dua terlewat.

| Fold | Ditemukan | Terlewat | Total promosi dengan nilai huruf hias nol |
|---|---:|---:|---:|
| 1 | 7 | 3 | 10 |
| 2 | 9 | 1 | 10 |
| 3 | 4 | 1 | 5 |
| 4 | 12 | 1 | 13 |
| 5 | 5 | 3 | 8 |

**Seberapa kuat hasilnya?** Satu komentar saja mengubah recall kelompok ini sebesar 2,17 poin persentase. Untuk melewati 80%, model perlu menemukan minimal 37 dari 46 promosi. Angka ini dihitung dari seluruh kelompok, termasuk komentar yang sulit.

**Kalau hanya menghitung huruf dan angka biasa?** Nol pada fitur *Huruf hias* bisa juga berarti hiasan tidak dikenali. Sebagai pemeriksaan tambahan, kami membatasi huruf serta digit desimal ke ASCII (A–Z, a–z dan 0–9). Emoji dan tanda baca tetap boleh ada. Model menemukan 35 dari 44 promosi (79,55%), sebelumnya 32. Salah deteksi turun dari 18 menjadi 10. Angka 80,43% merujuk pada definisi utama di sel 12.

<details>
<summary>Hitung sendiri temuan tanpa huruf hias per fold</summary>

Jalankan potongan ini setelah sel 12. Setiap tabel dalam `hasil_fold` hanya berisi prediksi untuk video validasi. Bandingkan hasilnya dengan rincian per fold di sel 12.

```python
for nomor, bagian in enumerate(hasil_fold, start=1):
    tanpa_hias = bagian.Komentar.map(panjang_hias).eq(0)
    promosi = bagian[tanpa_hias & bagian.Acuan.eq(1)]
    print("Fold", nomor, "·", promosi.Prediksi.sum(), "dari", len(promosi))
```

</details>

<details>
<summary>Periksa hitungan 44 promosi bertulisan biasa di notebook</summary>

Setelah menjalankan sel 12, kode berikut bisa dicoba di sel kosong. Data yang dipakai hanya prediksi validasi yang sudah ada. Tidak ada training ulang. Hasil ini adalah bagian dari 46 promosi dengan nilai huruf hias nol.

```python
def tulisan_biasa(teks):
    return all(c.isascii() for c in teks if c.isalpha() or c.isdecimal())

polos = ~ada_hias & hasil_cv.Komentar.map(tulisan_biasa)
promosi_polos = hasil_cv[polos & hasil_cv.Acuan.eq(1)]
print(promosi_polos.Prediksi.sum(), "dari", len(promosi_polos))
```

</details>

<details>
<summary>Riwayat audit 14 kasus lama, termasuk 7 yang masih lolos</summary>

Keempat belas komentar ini dipilih pada audit terdahulu karena pernah lolos. Jumlah yang ditemukan naik dari 5 ke 7. Untuk seluruh 22 kasus awal, jumlahnya naik dari 13 ke 15. Ini hanya penelusuran kasus, bukan sampel uji terpisah. Nomor mengikuti daftar awal 22 kasus. Kolom sebelumnya memakai versi `5418e26`. Ringkasan tidak menyertakan nama, akun atau tautan. Kolom terakhir adalah skor validasi dari model yang tidak dilatih pada video asal komentar. Cetak tebal menandai skor minimal 0,5. Tanda † menunjukkan contoh dengan maksud yang paling meragukan dan perlu diperiksa manusia.

| No. | Fold | Isi ringkas | Mengapa sulit dikenali | Sebelumnya | Sekarang |
|---:|---:|---|---|---:|---:|
| 1 | 1 | Menawarkan server dengan klaim pencairan cepat. | Penulis mengulang huruf saat menjanjikan hasil. Fitur kata kunci lama tidak aktif. | **0,785** | **0,770** |
| 2† | 1 | Mengaku kembali percaya setelah mengenal suatu nama. | Ada pujian yang samar dan kata *hancur*. Nama saja belum memastikan jenis layanan. | 0,039 | 0,032 |
| 3† | 1 | Mengaku senang setelah mengunjungi nama dalam tagar. | Ungkapan *habis mampir* bisa berarti setelah berkunjung. Kata *habis* juga bisa menyatakan kerugian. | 0,042 | **0,976** |
| 4† | 1 | Bercerita tentang setoran, taruhan dan hasil mingguan. | Ada cerita kalah sekaligus klaim mendapat uang. Bisa berupa pengalaman pribadi. | 0,004 | 0,011 |
| 5† | 1 | Bercerita tentang teman yang membeli kendaraan dari uang kemenangan. | Klaim sukses disertai kata *bangkrut* yang disangkal dan cerita tentang teman. | 0,095 | 0,032 |
| 6 | 2 | Memuji nama berangka dan ingin terus bermain. | Nama memadukan huruf dan angka. Kata *ketagihan* dapat dibaca sebagai pujian atau peringatan. | 0,116 | **0,813** |
| 8 | 2 | Mengajak mengunjungi layanan dan mengambil promo. | Versi lama melewatkan ajakan yang disertai nama dengan campuran huruf besar dan kecil. Tidak ada istilah transaksi. | **0,693** | **0,751** |
| 10 | 2 | Menjanjikan kemenangan dengan nama yang terpisah spasi. | Nama memakai angka pengganti huruf dan tiga digit yang dipisah spasi. | **0,814** | **0,815** |
| 11† | 2 | Menganjurkan satu jenis taruhan dibanding yang lain. | Membandingkan dua jenis taruhan tanpa menyebut layanan. Bisa berupa pendapat. | 0,006 | 0,010 |
| 12† | 3 | Menyebut nominal kecil dan nama layanan. | Ada nama dan nominal kecil. Tidak ada imbauan langsung untuk bermain. | 0,109 | 0,056 |
| 13† | 3 | Mengundang orang bergabung ke komunitas gim. | Undangan komunitas gim belum membuktikan unsur taruhan. Peninjau perlu memastikan maksudnya. | **0,733** | **0,734** |
| 19 | 5 | Menyarankan permainan dan memberikan kode rujukan. | Singkatan dan angka menyamarkan kode rujukan. Tidak ada URL atau nama situs yang jelas. | 0,006 | 0,010 |
| 20 | 5 | Memuji sebuah nama dan mengaku menang. | Nama memakai campuran kapital dan tiga digit terpisah dengan jarak berbeda. Kata kemenangan tetap terlihat. | **0,921** | **0,940** |
| 22 | 5 | Menawarkan pengiriman tautan judi lewat pesan pribadi. | Ada tawaran lewat pesan pribadi, tetapi tidak ada alamat web dalam teks. | 0,005 | 0,009 |

Semua kasus ini tersedia untuk tinjauan pengembangan di menu 5. Sebaiknya peninjau membaca teks aslinya tanpa melihat tabel atau skor prediksi. Penilai data uji tetap bekerja terpisah melalui menu 6.

</details>

### Apa yang diperbaiki?

- **Ketimpangan kelas.** Pengambilan sampel hanya dilakukan di bagian latih setelah kelompok video dibagi. Di tiap fold, TF-IDF dan StandardScaler hanya dipelajari dari sampel latih. Label dan jumlah komentar validasi tetap utuh.
- **Kemiripan isi.** Setelah menghapus sapaan @akun, kami membandingkan teks tanpa spasi dan simbol. Untuk kunci minimal 24 karakter, kami membandingkan potongan lima karakter dengan cosine similarity. Komentar pengembangan yang skornya mencapai 0,90 terhadap teks uji atau teks terdahulu yang dipertahankan akan disisihkan.
- **Akun.** Satu akun hanya dipertahankan di satu video pengembangan. Kami menggunakan nama akun sebagaimana tercatat karena ID kanal penulis tidak tersedia untuk seluruh data awal. Komentar dari akun yang muncul di bagian uji disisihkan dari pengembangan. Setelah penyaringan tidak ada ID komentar, akun yang dikenali, video atau teks bersih yang sama di kedua bagian. Akun berbeda milik orang yang sama masih mungkin lolos.
- **Kemiripan iklan antarvideo.** Sebanyak 262 video dasar membentuk 249 kelompok berdasarkan jejak nama. Video tambahan tidak ikut menentukan pembagian dasar. Jika video mana pun memiliki jejak yang terdeteksi di bagian validasi, seluruh video itu dikeluarkan dari training pada fold tersebut. Hanya isi komentar yang menjadi masukan model.
- **Konteks.** Kata *teman* membantu memeriksa ajakan langsung. Pola nama yang lebih luas dari jejak merek diperiksa bersama dorongan, janji, transaksi, testimoni atau klaim hasil. Batas 25 kata hanya berlaku pada satu fitur. Semua komentar tetap mendapat satu skor dari model.
- **Overfitting.** Regularisasi L2 membatasi besarnya koefisien. Kosakata TF-IDF dan skala angka dipelajari ulang di setiap bagian latih. Kami memilih C dari tiga nilai berdasarkan rata-rata F1 tiga fold internal. Rumus bobot tetap memakai akar kuadrat rasio kelas yang dihitung dari bagian latih. Ambang tetap 0,5.

### Mengapa jumlah data di confusion matrix berbeda dari training?

Kumpulan dasar berisi **18.901 komentar** setelah pemeriksaan ulang. Sampel baru dipilih karena lebih mungkin memuat iklan, jadi memakainya dalam validasi dapat mengubah tingkat kesulitan. Di setiap fold, kami melatih model pada bagian dasar yang diizinkan ditambah contoh baru yang tidak beririsan. Model demo di sel 15 memakai **3.386 komentar** yang terpilih di sel 07.

Contohnya, fold 3 memuat 44 promosi dari satu kelompok video. Fold 2 hanya memuat 12 promosi dari tujuh kelompok. Fitur huruf hias muncul pada 39 dari 44 promosi di fold 3, tetapi hanya 2 dari 12 di fold 2 dan 1 dari 11 di fold 1. Perbedaan gaya antarvideo dan sedikitnya promosi membuat F1 sensitif terhadap beberapa kesalahan. Lihat rincian per fold di sel 10.

### Bagaimana kami memisahkan data uji?

Kami menyisihkan 2.152 komentar dari 10 video untuk labelling manusia. Fungsi [saring_merek](src/cleaning.py#L119-L124) memeriksa seluruh data pengembangan. Fungsi [jejak_kampanye](src/cleaning.py#L160-L168) juga mencari nama yang menempel pada kata lain, ditulis dengan jarak atau memakai karakter yang menyerupai huruf Latin. Dua video baru dikeluarkan seluruhnya karena terdeteksi berbagi pola dengan teks uji. Pemeriksaan yang lebih ketat juga menyisihkan satu komentar lama karena nama situsnya menempel pada kata lain. Audit menemukan satu nama yang ditulis dengan kapitalisasi berbeda di dua fold. [jejak_lengkap](src/cleaning.py#L149-L157) memperluas pemeriksaan variasi kapital, angka sisipan dan aksara Cherokee. Kami mengeluarkan seluruh video latih yang berbagi pola terdeteksi dengan validasi pada fold itu. Pemeriksaan ini juga bisa mengeluarkan video yang hanya menyebut grup musik atau seri ponsel yang sama. Kunci ini hanya dipakai untuk pemisahan.

Teks uji dipakai untuk memeriksa irisan. Kami tidak memakai jawaban uji untuk training, pemilihan fitur atau penyetelan model. Setelah penyaringan, tidak ditemukan irisan ID, akun yang dikenali, video, teks bersih atau jejak nama yang terdeteksi. Pemeriksaan yang sama pada lima fold luar dan 15 fold internal juga lolos. Pola yang sangat berbeda masih bisa lolos dan nama umum bisa keliru dianggap merek.

### Apakah hasilnya lebih stabil?

**Kestabilan pada pembagian yang sama.** Simpangan baku F1 turun dari 12,91 menjadi **8,41 poin persentase**. F1 terendah naik dari 62,22% ke 73,33%. F1 tertinggi tetap 93,48%. F1 gabungan naik dari 82,35% menjadi **88,04%**. Skor gabungan dihitung dari semua prediksi validasi, sehingga nilainya bisa berbeda dari rata-rata lima F1.

| Fold | Promosi | Ditemukan | Salah ditandai | Terlewat | F1 dulu | F1 kini |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 11 | 8 | 2 | 3 | 63,16% | 76,19% |
| 2 | 12 | 11 | 2 | 1 | 83,33% | 88,00% |
| 3 | 44 | 43 | 5 | 1 | 93,48% | 93,48% |
| 4 | 20 | 19 | 2 | 1 | 87,80% | 92,68% |
| 5 | 16 | 11 | 3 | 5 | 62,22% | 73,33% |

Dalam gabungan fold 2, 3 dan 4, model menemukan 73 dari 76 promosi. Sebelumnya 71 promosi ditemukan. Salah deteksi turun dari 10 ke 9. Hasil lebih merata, tetapi dua fold masih di bawah 80%. Nilai validasi belum cukup untuk menyatakan overfitting sudah teratasi.

<details>
<summary>Pemeriksaan tambahan dengan pembagian video lain</summary>

Kami membandingkan versi sebelumnya (`5418e26`) dan versi sekarang. Pada setiap pembagian, urutan ID validasi dan daftar ID sampel latih sama untuk kedua versi. Label, definisi huruf hias, pembobotan kelas, pilihan C dan ambang 0,5 tetap. C dipilih ulang di dalam data latih setiap fold. Kami mengubah fitur secara bersamaan sehingga pengaruh masing-masing perubahan belum bisa dipisahkan.

| Pembagian luar | F1 dulu → kini | Recall dulu → kini | Promosi dengan nilai huruf hias nol yang ditemukan, dari 46 | Simpangan baku F1 (poin) |
|---|---:|---:|---:|---:|
| Utama, seed 42–51 | 82,35% → 88,04% | 88,35% → 89,32% | 34 → 37 | 12,91 → 8,41 |
| Seed 142–151 | 80,18% → 86,54% | 86,41% → 87,38% | 33 → 35 | 11,52 → 9,39 |
| Seed 242–251 | 81,65% → 85,71% | 86,41% → 87,38% | 32 → 35 | 14,07 → 9,81 |
| GroupKFold, seed 2026 | 81,65% → 88,46% | 86,41% → 89,32% | 32 → 37 | 14,79 → 10,12 |

Ketiga pembagian tambahan juga menghasilkan F1 gabungan yang lebih tinggi dan simpangan baku lebih rendah. Pada dua pembagian, recall tanpa huruf hias hanya 35/46 (76,09%). Pada satu pembagian lain, hasilnya 37/46 (80,43%). Target di atas 80% tercapai pada pembagian utama dan satu dari tiga pemeriksaan tambahan. Karena datanya sama, ketiga pemeriksaan ini tidak menggantikan pengujian akhir.

Pada tiga baris pertama kami memakai StratifiedGroupKFold. Dari sepuluh seed per baris, pembagian dipilih berdasarkan keseimbangan jumlah dua kelas, sebelum melihat prediksi. Baris terakhir memakai GroupKFold dengan lima fold dan pengacakan aktif. Pembagian internal tetap mengikuti sel 08. Semua pemeriksaan menggunakan data pengembangan yang sama. Untuk presentasi, pakai satu F1 gabungan dari pembagian utama yang sudah ditetapkan sejak awal.

</details>

Kami memeriksa kesalahan dan mencoba beberapa rancangan fitur pada data pengembangan. Pada putaran ini kami mempertahankan ukuran sampel, bobot dan pembagian utama. Saat pola nama yang lebih luas dipakai tanpa memeriksa petunjuk tawaran, lebih banyak penyebutan nama biasa ikut ditandai. Karena itu kami membatasi pemakaiannya dalam fitur promosi singkat. Hasil ini bersifat eksploratif. *Nested cross-validation* memisahkan pemilihan C dari evaluasi tiap fold luar, tetapi tidak menghapus pengaruh keputusan desain yang sudah dibuat dengan melihat data pengembangan. Uji akhir terhadap manusia tetap diperlukan untuk mengetahui kinerja pada label independen.

Analisis 11 kasus di atas berlaku untuk label pengembangan versi `e695e0f`. Setelah uji manusia selesai, laporkan hasil uji di **sel 19** sebagai hasil utama. Sebutkan sumber label setiap kali mengutip angka.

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
| 5 | Tinjauan pengembangan untuk eksperimen berikutnya. Lembar ini memuat 1.070 komentar tanpa jawaban LLM. |
| 6 | Khusus temanmu. Beri label manual untuk 2.152 komentar uji. Jawaban otomatis masuk draf. |
| Q | Keluar. |

## Urutan presentasi

| Buka sel | Tunjukkan |
|---|---|
| 01–03 | Masalah, sumber komentar dan siapa yang memberi label. |
| 04–07 | Dua tulisan dengan ejaan sama, tabel 23.694 baris dan sampel 3.386 baris, TF-IDF dan satu Logistic Regression. |
| 08–10 | Pemisahan video, jumlah kelompok yang memuat promosi, dan alasan F1 tiap fold berbeda. |
| 11–12 | Satu confusion matrix, F1 gabungan dan kesalahan yang terjadi. |
| 13–14 | Pengaruh fitur dan keterbatasan saat hiasan tidak terdeteksi. |
| 15–17 | Coba contoh offline atau tempel URL YouTube di `TAUTAN` lalu tekan Shift + Enter. |
| 18–19 | Status uji akhir, hasil utama dan kesimpulan yang bisa dipertanggungjawabkan. |

Coba “Jangan main slot gacor” dan “main di pulau777 auto maxwin” di sel 15. Bandingkan skor serta prediksinya. Keduanya contoh buatan untuk menjelaskan cara kerja model. Contoh ini tidak ikut menghitung F1.

## Data dan file proyek

Folder `data/` tidak diunggah ke Git. Jika pemilik memindahkan penelitian ke komputer lain, salin empat CSV ini secara privat. Lembar publik memakai ID pengganti dan menyamarkan sebutan akun serta tautan. Lembar ini hanya dipakai untuk labelling. Jangan menyalinnya sebagai pengganti berkas uji asli untuk notebook.

| Berkas | Isi dan kegunaan |
|---|---|
| `data/comments.csv` | 28.110 komentar sumber. `cid` dan `video_id` menyimpan rujukan asal, `text` memuat komentar dan `split` memisahkan pengembangan dari uji. `asal` dan `kanal` mencatat cara pengambilan dan nama atau ID kanal untuk data tambahan. Kolom akun dipakai untuk penyaringan. |
| `data/review.csv` | Sampel tinjauan pengembangan sebanyak 1.070 komentar. Jawaban yang sudah disimpan akan ditandai `checked = 1`. |
| `data/labelling_ai.csv` | Hasil untuk 25.035 ID pengembangan. Berisi kategori awal, jawaban pemeriksaan kedua, versi kedua prompt, prioritas, label awal, label hasil audit dan alasan perubahan. Target diambil dari `label_audit`, lalu ditimpa per ID jika tinjauan manusia sudah lengkap. Kolom audit tidak masuk ke fitur. |
| `data/test.csv` | 2.152 komentar dari 10 video untuk labelling manual. Kolomnya `cid`, `text`, `label` dan `checked`. Tidak ada prediksi atau saran LLM. |

Pembersihan dilakukan di memori. Sebanyak 28.110 baris sumber menjadi 28.092 setelah pembersihan awal. Deduplikasi membuang 905 salinan. Tersisa 2.152 komentar uji dan 25.035 komentar pengembangan. Dari bagian pengembangan, 809 disisihkan karena akun, 514 karena kemiripan teks atau teks tanpa huruf, dan 18 karena pola nama yang sama dengan uji. Tersisa **23.694 kandidat** dari 22.027 nama akun, terdiri dari 18.661 komentar utama dan 5.033 balasan.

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
| [labelling/README.md](labelling/README.md) dan [labelling/lembar_uji.csv](labelling/lembar_uji.csv) | Panduan hosting privat, lembar awal tanpa jawaban, cara mengembalikan hasil ke komputer pemilik. |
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
| A | Percakapan biasa atau topik lain | 19.418 | 0 |
| B | Membahas judi tanpa promosi | 4.817 | 0 |
| C | Dugaan merek dengan bukti promosi belum cukup | 216 | 0 |
| D | Promosi langsung | 382 | 1 |
| E | Dugaan promosi terselubung | 202 | 1 |

**Pemeriksaan kedua.** Pada 25.035 teks pengembangan, Qwen memberi 3.088 jawaban C, 40 jawaban E dan tidak ada D. Perbedaan antara dua putaran memperlihatkan pengaruh instruksi. Kami memakai perbedaan ini untuk memilih kandidat pemeriksaan, tanpa otomatis mengganti label.

**Audit oleh Codex.** Pada 4.827 baris tambahan yang disimpan, putaran pertama menandai 342 promosi. Codex memeriksa kandidat dari kedua putaran, tulisan berhias dan pola nama. Cerita kekalahan dan permintaan pemblokiran sering keliru dianggap iklan. Beberapa rekomendasi dengan nama tersamar justru terlewat. Audit menambahkan 54 dan mencabut 214, sehingga tersisa 182 dugaan promosi sebelum pembersihan akhir. Angka pada tabel di bawah mencakup semua sumber.

| Perubahan dari label pertama | Jumlah |
|---|---:|
| Tetap 0 | 24.363 |
| Dari 0 ke 1 | 88 |
| Dari 1 ke 0 | 342 |
| Tetap 1 | 242 |

`label_ai` menyimpan jawaban pertama, `cek_kedua` menyimpan kategori kedua, dan `label_audit` menyimpan target setelah pemeriksaan AI. Setiap perubahan memiliki `alasan_audit`. Sebelum penyaringan terdapat 330 dugaan promosi. Setelah pemisahan akun tersisa 317 dan setelah penyaringan teks tersisa 309. Pemeriksaan pola nama menyisakan 291. Angka ini masih bisa berubah jika manusia menemukan salah label.

Ini **supervised learning** dengan label otomatis yang bisa keliru, sering disebut *weak supervision*. LLM membantu menyiapkan jawaban. Hanya Logistic Regression yang dilatih untuk memprediksi komentar baru. Notebook membaca CSV yang sudah jadi dan bisa dijalankan tanpa LLM.

### Apakah valid jika data latih diberi label LLM dan data uji diberi label manusia?

Ya, sebagai rancangan untuk mengukur apakah model yang belajar dari label otomatis dapat mengenali promosi menurut manusia. Penggunaan LLM sebagai pemberi label data latih sudah diteliti dalam [Want To Reduce Labeling Cost? GPT-3 Can Help](https://arxiv.org/abs/2108.13487). Hasil studi tersebut tidak menjamin bahwa label Qwen untuk komentar YouTube Indonesia sudah tepat.

1. **Selama pengembangan**, gunakan validasi per video untuk memeriksa kesesuaian dengan label LLM. Bandingkan sampel tinjauan dengan keputusan manusia untuk menemukan salah label. Sampel ini sengaja memperbanyak kasus mencurigakan sehingga persentase kesepakatan mentahnya tidak mewakili semua komentar.
2. **Sebelum pengujian**, tetapkan definisi promosi, model, fitur, C, pembobotan dan ambang. Jangan gunakan label uji untuk mengubah prompt atau mempelajari fitur. Prinsip pemisahan ini dijelaskan dalam [panduan data leakage scikit-learn](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage).
3. **Saat pengujian**, penilai hanya membaca komentar uji dan pedoman. Laporkan jumlah promosi, confusion matrix, precision, recall dan F1 menurut penilai itu. Jika hanya ada satu penilai, akui bahwa kesepakatan antarpenilai belum diukur. Bila memungkinkan, minta penilai kedua memeriksa sampel tanpa melihat jawaban pertama dan sepakati cara menyelesaikan perbedaan terlebih dahulu.
4. **Batas klaim.** Data uji berasal dari kumpulan video yang pernah ditinjau dalam pengembangan proyek sebelumnya. Walau tidak dipakai untuk training ini, klaim tentang video yang sepenuhnya baru lebih kuat jika kelak diuji lagi pada video yang baru dikumpulkan.

### Tinjauan pengembangan oleh pemilik proyek

Menu 5 mengacak **1.070 komentar**. Sebanyak 870 kasus prioritas mencakup semua promosi dari kedua putaran, seluruh koreksi dan kategori ragu dari putaran pertama. Tambahan 100 komentar dipilih dari kasus ragu lainnya dan 100 dari kategori yang tersisa dengan seed 42. Semua dugaan promosi hasil audit ikut diperiksa. Jika ada draf atau jawaban kosong, notebook tetap memakai label AI. Setelah pemeriksaan selesai, hanya jawaban pada ID yang ditinjau yang berubah. Penyaringan akun dan teks tetap berlaku.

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

Kedua prompt dapat dijalankan ulang, tetapi 430 keputusan koreksi memerlukan pemeriksaan isi komentar tersendiri. Untuk mereproduksi angka penelitian, gunakan `labelling_ai.csv` yang sudah diaudit. Putaran pertama menyimpan progres setiap 200 komentar. Menjalankan ulang perintah saat terputus akan melanjutkan file sementara jika sumber dan urutan ID cocok. Program menolak menimpa draf atau jawaban manusia pada lembar tinjauan. Jangan mengganti dataset atau prompt saat review sedang berjalan.

</details>

## Labelling uji oleh temanmu

**Melalui VPS.** Ikuti [panduan hosting](labelling/README.md) dan berikan alamat HTTPS serta akses privat kepada satu teman. Draf dan CSV disimpan di VPS. Setelah labelling selesai, unduh hasil sebagai `data/hasil-vps.csv` dan jalankan `python labelling/labelling.py --impor data/hasil-vps.csv` di komputer pemilik. Impor memindahkan jawaban ke ID asli sambil mempertahankan teks untuk evaluasi. Catat dalam laporan bahwa penilai melihat salinan dengan sebutan akun dan tautan yang disamarkan. Hindari mengisi lembar lokal dan VPS secara bersamaan.

**Secara lokal dengan data asli.** Gunakan langkah berikut jika pemilik memilih labelling langsung pada lembar asli.

1. Di komputer yang sama pilih **menu 6**. Untuk komputer lain, cukup berikan folder [labelling/](labelling/) dan `data/test.csv` dengan susunan yang sama. Jalankan `python -m pip install pandas` sekali, lalu `python labelling/labelling.py`. Jangan sertakan jawaban AI, skor model, notebook atau hasil tinjauan.
2. Baca setiap komentar secara mandiri. Tekan **1** jika mempromosikan judi atau **0** jika berupa kritik, peringatan atau percakapan biasa. **S** untuk melewati dan **Ctrl + Z** untuk mengurungkan. Acuan utamanya adalah makna komentar.
3. Indikator menunjukkan bagian per 50 jawaban. Ada 43 bagian berisi 50 komentar dan satu bagian terakhir berisi 2 komentar. Pilih **Simpan draf & keluar** kapan saja. Buka lagi di folder yang sama. Tinjau kembali yang dilewati.
4. Setelah yakin, pilih **Simpan label ke CSV**. Sesudah semua 2.152 jawaban dikonfirmasi, kembalikan `data/test.csv` dan letakkan di folder data proyek. Draf saja belum dapat dipakai untuk evaluasi.
5. Setelah seluruh label uji dikonfirmasi dan tersimpan, ubah `UJI_AKHIR` di sel 18 menjadi `True` dan jalankan notebook dari awal. Sel 19 menampilkan hasil akhir terhadap label manusia. Hindari menyetel model berdasarkan hasil uji yang sama.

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
| 20–22 | Tandai ID dari kedua pengambilan tambahan. Penanda dipakai untuk membagi data dan tidak masuk ke fitur. |
| 23–24 | Tampilkan jumlah komentar, jumlah promosi dan proporsinya di kumpulan dasar dan tambahan. |
| 25–26 | Ambil label 1 dan hitung frekuensi promosi per video. |
| 27–29 | Periksa sumber label, jumlah baris dan keberadaan kedua kelas. |
| 30–32 | Hitung sebaran dan proporsi promosi. Rata-rata label biner sama dengan proporsi label 1. |
| 34 | Susun jumlah kelas 0 dan 1 dalam urutan tetap. |
| 35–38 | Buat grafik horizontal, beri angka dan ruang di ujung batang. |
| 39–42 | Cantumkan sumber label, hilangkan sumbu yang tidak perlu lalu tampilkan grafik. |

</details>

<details>
<summary>Sel 04 · Baca gaya tulisan dan konteks dalam 19 fitur</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Cari minimal tiga huruf diikuti dua atau tiga digit, dengan paling banyak satu spasi. |
| 4–5 | Rapikan masukan TF-IDF tanpa sapaan akun. |
| 7–15 | Cari istilah untuk ajakan, pujian, manfaat atau testimoni. Kehadiran kata hanya petunjuk. |
| 16–20 | Cari ungkapan peringatan dan dampak negatif. |
| 21–22 | Cari ungkapan yang membahas nama dan token campuran berisi setidaknya tiga huruf dan satu angka dengan panjang minimal lima karakter. |
| 24–25 | Kenali alamat web dan rentang simbol yang diperlakukan sebagai emoji. |
| 27–30 | Ambil potongan huruf, angka atau tanda dolar. Di fungsi ini penggantian dipakai untuk mencari istilah. |
| 32–33 | Pertahankan kata yang terdapat dalam daftar, termasuk pengulangan. |
| 35 | Tentukan rentang kode Unicode yang dianggap hiasan. |
| 37–40 | Hitung simbol hias. Kembalikan 0 jika jumlahnya mencapai 80% dari banyak huruf. Ini perkiraan gaya tulisan. |
| 41–42 | Cari deretan hias dan digit setelah merapatkan spasi. Ambil panjang maksimum atau 0 bila kosong. |
| 44–45 | Siapkan pola untuk dorongan bermain dan istilah transaksi atau hadiah. |
| 47–51 | Kenali nama berakhiran angka, angka sisipan dan pola akhiran yang juga diperiksa saat memisahkan kampanye. |
| 52–56 | Kenali kritik dan keluhan seperti permintaan memblokir situs atau kemenangan yang tidak dibayar. |
| 57–60 | Kenali klaim hasil seperti kemenangan atau pencairan. |
| 62–65 | Cari tiga digit yang ditulis terpisah setelah sebuah kata. Terapkan penggantian karakter pada awal nama, lalu gabungkan ketiga digit. |
| 66–70 | Samakan bentuk Unicode, hilangkan tanda gabung dan satukan bagian nama yang sengaja dieja terpisah. |
| 72–75 | Siapkan teks untuk membaca konteks. Bedakan peringatan dari ungkapan seperti *jangan ragu*. |
| 76–79 | Periksa penggunaan *habis* sebagai penanda waktu, lalu cari petunjuk keluhan dan peringatan. |
| 80–82 | Cari sebutan tentang orang lain. Batasi akhiran agar *temani* tidak ikut terbaca sebagai *teman*. |
| 84–87 | Periksa campuran aksara, kapital dan simbol yang mengapit kata. |
| 88–90 | Periksa pola nama, cara penulisan yang menonjol dan batas 25 kata. |
| 92–95 | Ringkas pengulangan huruf untuk mencari klaim hasil. Cari ajakan dan petunjuk seperti *main di*. |
| 96–99 | Periksa transaksi, klaim hasil dalam dua bentuk ejaan, jaminan dan tawaran umum. |
| 100–103 | Cari testimoni pendek, nama disertai promosi dan iming-iming setelah deposit. Di sini jejak merek juga diperiksa bersama petunjuk tawaran. |
| 104–106 | Periksa apakah komentar mengandung kritik, peringatan atau cerita. Jika ada, penanda `langsung` dan fitur promosi singkat bernilai nol. |
| 107–112 | Kembalikan penanda `langsung` dan empat indikator. Cerita hanya dipakai untuk membaca konteks. |
| 114–120 | Tetapkan urutan 19 fitur angka. |
| 122–125 | Buang sapaan akun, lalu siapkan teks asli dan versi huruf kecil untuk pemeriksaan pola. |
| 126–128 | Ukur panjang teks dan hitung kapital serta digit. |
| 129–133 | Kenali huruf hias, jejak merek dan token campuran. Rapatkan spasi sebelum angka yang ditulis terpisah untuk pembacaan token campuran. |
| 134–136 | Periksa apakah kata ajakan, peringatan atau pembahasan nama muncul dalam komentar. |
| 137–138 | Baca empat fitur konteks. Tandai ajakan langsung jika kata ajakan muncul tanpa petunjuk kritik, peringatan atau cerita yang dikenali. |
| 139–142 | Masukkan panjang hias. Hitung juga nama berangka dan kata kunci. |
| 143–147 | Hitung dua rasio, banyaknya emoji, panjang teks dan keberadaan URL. |
| 148 | Catat merek bersama ajakan langsung, ajakan langsung itu sendiri dan peringatan. |
| 149–151 | Periksa interaksi nama campuran dengan ajakan, nama dengan peringatan dan penyebutan nama tanpa kata ajakan. |
| 152–153 | Cek apakah ada dorongan dan istilah transaksi tanpa kata peringatan yang dikenali. Tambahkan empat fitur konteks. |
| 155–156 | Jalankan fungsi per komentar dan susun hasil menjadi matriks. |
| 158–164 | Siapkan contoh buatan. Bandingkan penyebutan, promosi, larangan dan dorongan untuk deposit. |
| 165 | Bentuk tabel dengan satu kolom untuk setiap fitur. |
| 166–168 | Sisipkan dua bentuk teks dan balik baris dengan kolom supaya mudah dibandingkan. |

</details>

<details>
<summary>Sel 05 · Susun tabel fitur dari komentar yang lolos pembersihan</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1 | Buat satu baris per komentar menggunakan fungsi fitur yang sama dengan pipeline. |
| 2 | Tambahkan kolom jawaban untuk diperlihatkan. Saat training, teks dan jawaban diberikan terpisah. |
| 3 | Periksa syarat 500 baris serta keunikan ID dan teks. |
| 4–5 | Cetak ukuran tabel dan tampilkan lima contoh. Pembulatan hanya untuk tampilan. |
| 6–8 | Tandai komentar yang harus disimpan jika masuk bagian latih. Cek pola nama. |
| 9–12 | Periksa huruf hias, nama campuran dan ajakan, ajakan transaksi atau sedikitnya dua kata kunci. |
| 13–14 | Pertahankan sampel terbaru yang sudah diperiksa satu per satu. Penanda ini tidak dipakai saat prediksi. |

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
<summary>Sel 07 · Pilih sampel latih dan bangun Logistic Regression</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–2 | Gunakan pembersih yang sama pada kedua TF-IDF. min_df=2 menyaring istilah yang hanya muncul pada satu komentar latih. sublinear_tf mengurangi pengaruh pengulangan. |
| 3–5 | Satukan potongan 2–5 karakter dalam batas kata dan 1–2 kata berurutan. |
| 6–7 | Hitung 19 fitur dari teks yang bentuk hurufnya masih tersedia. Standardisasi tiap kolom memakai statistik data latih. |
| 8–9 | Buat satu Logistic Regression dan batasi pencarian koefisien hingga 2.000 iterasi. |
| 11–14 | Simpan semua promosi dan contoh prioritas, lalu ambil kumpulan komentar lainnya. |
| 15–17 | Komentar yang pasti masuk sampel hanya mewakili dirinya sendiri. Mulai daftar dari kelompok ini. |
| 18–20 | Pilih sekitar 5% komentar sisanya di tiap sumber dengan seed 42. Ambil setidaknya satu bila kelompok ada. |
| 21–23 | Hitung jumlah komentar yang diwakili tiap contoh acak. Satukan sampel dan urutkan berdasarkan indeks semula. |
| 25–28 | Hitung rasio kelas dari bagian latih dasar sebelum sampling dengan bantuan kolom wakil. |
| 29–32 | Mulai dari bobot wakil. Hitung kelas positif dan video asalnya per sumber. |
| 33–36 | Lewati sumber tanpa promosi. Kurangi bobot per contoh jika satu video menyumbang banyak promosi. |
| 37–39 | Bagi jumlah bobot kelas 0 dengan akar rasio kelas. Sebarkan hasilnya ke komentar promosi sesuai bobot per video. |
| 40 | Samakan jumlah seluruh bobot dengan jumlah komentar latih sebelum sampling agar kekuatan regularisasi bisa dibandingkan. |
| 42–44 | Lihat ukuran sampel untuk demo. Saat validasi fungsi dipanggil ulang di bagian latih masing-masing. |

</details>

<details>
<summary>Sel 08 · Pisahkan video dan pilih kekuatan regularisasi</summary>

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
| 62–65 | Buat maksimal tiga fold internal. Jika tidak memungkinkan, gunakan C 0,01. |
| 66–69 | Siapkan tiga pilihan C. Ambil data latih serta validasi di setiap fold internal. |
| 70–73 | Pastikan video, pola nama, ID dan teks bersih terpisah. Jangan gunakan sampel tambahan untuk validasi. |
| 74–78 | Ambil sampel latih, pelajari kosakata, IDF dan skala dari sampel itu. Terapkan ke validasi. |
| 79–82 | Hitung bobot dari data latih sekali saja. Latih Logistic Regression dengan masing-masing nilai C. |
| 83–85 | Hitung skor dan simpan F1 internal. |
| 86–87 | Pilih rata-rata F1 tertinggi. Jika seri, ambil C terkecil. |
| 89–91 | Hentikan training jika hanya ada satu kelas atau ada ID di luar pengembangan. |
| 92–95 | Pilih C dengan validasi internal. Ambil sampel dan siapkan model. |
| 96–97 | Latih pipeline dengan bobot setiap contoh dan kembalikan hasil training. |
| 99–100 | Susun pembagian luar untuk menilai komentar dasar pada video yang disisihkan. |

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
| 9–11 | Latih model, ambil ulang sampel yang sama dengan seed tetap dan periksa pemisahan ID. |
| 12–13 | Prediksi pada seluruh validasi dan masukkan jawaban acuan. |
| 14–15 | Hitung F1 latih dan validasi secara terpisah untuk setiap fold luar. |
| 16–19 | Ambil FP, FN dan TP. Catat jumlah sampel yang dipakai untuk training, kelompok positif dan pengaturan yang terpilih. |
| 20–22 | Simpan model, prediksi dan rincian untuk analisis fitur. |
| 24–26 | Gabungkan prediksi validasi. Pastikan setiap baris dasar masuk validasi tepat sekali dan tidak ada baris tambahan yang ikut dinilai. |
| 27–30 | Tampilkan tabel dengan kelompok positif, kesalahan dan skor per fold. |
| 31–32 | Ukur beda F1 latih dan validasi dengan nilai absolut agar selisih bertanda berlawanan tidak saling menghapus. |
| 33–35 | Laporkan nilai terendah, tertinggi dan simpangan baku lima F1 validasi. ddof=0 berarti pembagi varians sama dengan jumlah fold yang diamati. |
| 36–38 | Tunjukkan fold yang melewatkan seluruh promosi. |
| 39–45 | Gambar F1 latih dan validasi berdampingan, beri keterangan dan tampilkan. |
| 46–47 | Beri tahu jika kelompok belum cukup untuk validasi. |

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
| 11–13 | Tunjukkan accuracy jika semua komentar diprediksi biasa dan selisihnya terhadap model. |
| 15–17 | Tandai komentar yang memiliki deretan hias terdeteksi. |
| 18–19 | Pisahkan baris yang memiliki nilai positif dan nilai nol untuk ukuran ini. |
| 20–21 | Buat dua penanda per baris, yaitu apakah labelnya promosi dan apakah model menandainya. |
| 22–24 | Operator & mengharuskan kedua syarat benar. Tanda ~ membalik syarat. Hitung TP, FN dan FP per kelompok. |
| 25–27 | Masukkan jumlah per kelompok ke tabel. |
| 28–29 | Hitung dan tampilkan recall tiap kelompok. Jika tidak ada promosi, recall tidak terdefinisi. |

</details>

<details>
<summary>Sel 13 · Hitung kontribusi tiap kelompok fitur</summary>

| Baris | Yang dilakukan kode |
|---|---|
| 1–4 | Ambil pemroses dan regresi terlatih, ubah teks ke matriks, lalu baca koefisien kelas promosi. |
| 5–6 | Hitung batas kelompok karakter, kata dan 19 kolom terakhir. |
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
| 1–2 | Latih pipeline untuk demo dengan sampel dari data pengembangan. Tidak ada komentar uji yang ikut training. |
| 4–5 | Catat asal label pada model dan siapkan kalimat yang bisa kamu ganti. |
| 6–7 | Perlihatkan C, ambang dan prediksi contoh. Contoh buatan ini tidak masuk pengukuran F1. |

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
| 3–7 | Selama uji belum tersedia, tampilkan sumber label, ukuran sampel validasi dasar, F1 gabungan, precision, recall dan jumlah kesalahan validasi. |
| 8–10 | Jika ada promosi tanpa hiasan yang terdeteksi, laporkan jumlah yang ditemukan dan recall. |
| 11–13 | Jelaskan status uji atau ketiadaan hasil bila validasi belum dapat dihitung. |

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
| [135–139](src/cleaning.py#L135-L139) | Cari bentuk nama berakhiran angka atau akhiran kata tertentu, tanpa membedakan kapitalisasi. |
| [142–146](src/cleaning.py#L142-L146) | Bersihkan sapaan akun dan tanda gabung Unicode. Abaikan istilah umum yang menyerupai nama. |
| [149–151](src/cleaning.py#L149-L151) | Bentuk kunci untuk membandingkan nama antarkomentar. |
| [152–157](src/cleaning.py#L152-L157) | Periksa juga variasi kapitalisasi, angka sisipan dan aksara Cherokee. Gunakan kunci ini hanya untuk memisahkan data. |
| [160–163](src/cleaning.py#L160-L163) | Cari pola nama yang cukup panjang dan memiliki akhiran tertentu untuk diperiksa lagi. |
| [164–168](src/cleaning.py#L164-L168) | Cari juga bentuk yang menempel pada kata lain. Gabungkan jejak asli dan hasil pencarian tanpa memberi label. |
| [171–176](src/cleaning.py#L171-L176) | Muat scraping.csv jika sudah ada. Tambahkan komentar baru ke daftar yang akan dibersihkan. |
| [177–180](src/cleaning.py#L177-L180) | Hentikan bila belum ada data. Gabungkan hasil serta buang ID atau teks yang berulang. |
| [181–185](src/cleaning.py#L181-L185) | Buat folder bila perlu. Tulis file sementara, ganti scraping.csv setelah penulisan selesai dan laporkan jumlah unik. |
| [188–192](src/cleaning.py#L188-L192) | Saat dijalankan langsung, bersihkan ulang scraping.csv dan beri tahu jika belum ada komentar. |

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
| [1–15](labelling/labelling.py#L1-L15) | Siapkan server lokal, pengelola berkas, pembaca tabel, pemeriksaan versi, kunci akses dan pembuka browser. |
| [18–22](labelling/labelling.py#L18-L22) | Pilih lembar review atau test dan baca CSV sebagai teks. |
| [23–28](labelling/labelling.py#L23-L28) | Periksa nama kolom, ID, status checked dan label yang sudah dikonfirmasi. |
| [30–38](labelling/labelling.py#L30-L38) | Jika komentar sumber tersedia, cocokkan ID dan teks berdasarkan pembagian video. Kembalikan lembar dan jalurnya. |
| [41–48](labelling/labelling.py#L41-L48) | Buat sesi, tentukan nama draf, catat versi isi awal dan mulai nomor langkah dari nol. |
| [49–53](labelling/labelling.py#L49-L53) | Petakan ID ke nomor baris dan siapkan daftar jawaban, komentar tertunda serta riwayat. Pulihkan jika ada draf. |
| [55–56](labelling/labelling.py#L55-L56) | Baca isi draf bila tersedia. |
| [58–63](labelling/labelling.py#L58-L63) | Periksa kecocokan versi CSV agar jawaban lama tidak diterapkan pada lembar yang berbeda. |
| [64–72](labelling/labelling.py#L64-L72) | Pulihkan jawaban dan riwayat. Tolak ID ganda, ID asing atau label yang tidak valid. |
| [74–76](labelling/labelling.py#L74-L76) | Temukan komentar berikutnya yang belum dijawab dan belum dilewati. |
| [78–86](labelling/labelling.py#L78-L86) | Siapkan data untuk browser berupa jenis lembar, nama file, progres dan jumlah draf. |
| [87–92](labelling/labelling.py#L87-L92) | Sertakan nomor komentar, teks, izin untuk mengurungkan dan nomor langkah saat ini. |
| [94–97](labelling/labelling.py#L94-L97) | Batalkan penyimpanan jika draf atau CSV telah diedit sesi lain. |
| [99–108](labelling/labelling.py#L99-L108) | Periksa versi, rangkai draf JSON, tulis sementara dan ganti draf sebelumnya. |
| [109–112](labelling/labelling.py#L109-L112) | Buang draf yang sudah kosong dan perbarui status sesi. |
| [114–119](labelling/labelling.py#L114-L119) | Salin tabel lalu masukkan setiap jawaban berdasarkan ID dan ubah checked menjadi 1. |
| [120–124](labelling/labelling.py#L120-L124) | Tulis CSV sementara, periksa versi lagi, terapkan CSV lalu hapus draf yang sudah diterapkan. |
| [126–134](labelling/labelling.py#L126-L134) | Tolak klik lama. Tangani keluar atau penyimpanan final terlebih dahulu. |
| [136–140](labelling/labelling.py#L136-L140) | Salin status agar perubahan baru diterapkan setelah penyimpanan berhasil. |
| [141–146](labelling/labelling.py#L141-L146) | Batalkan aksi terakhir sesuai jenisnya. |
| [147–149](labelling/labelling.py#L147-L149) | Tampilkan lagi komentar yang dilewati bila daftar utama sudah habis. |
| [150–159](labelling/labelling.py#L150-L159) | Simpan pilihan, catat riwayat, tolak perintah asing, simpan draf lalu naikkan nomor langkah. |
| [162–170](labelling/labelling.py#L162-L170) | Buat penangan permintaan dan siapkan respons dalam format yang sesuai. |
| [171–177](labelling/labelling.py#L171-L177) | Tetapkan jenis isi dan header browser, nonaktifkan cache lalu kirim respons. |
| [179–190](labelling/labelling.py#L179-L190) | Kirim HTML, CSS, JavaScript atau satu komentar melalui GET. Jalur lain ditolak. |
| [191–197](labelling/labelling.py#L191-L197) | Periksa jalur, Host, Origin dan tipe isi sebelum menerima aksi. |
| [198–204](labelling/labelling.py#L198-L204) | Batasi ukuran permintaan dan proses aksi satu per satu. |
| [205–214](labelling/labelling.py#L205-L214) | Pertahankan layanan VPS setelah keluar atau konfirmasi. Di komputer lokal, hentikan server saat sesi selesai. |
| [215–220](labelling/labelling.py#L215-L220) | Laporkan kesalahan format, konflik data, atau kegagalan menyimpan. |
| [223–231](labelling/labelling.py#L223-L231) | Cocokkan ID dan isi lembar kerja dengan 2.152 komentar pada salinan publik. |
| [234–243](labelling/labelling.py#L234-L243) | Tolak impor yang belum lengkap atau yang berisiko menimpa progres lokal. |
| [244–253](labelling/labelling.py#L244-L253) | Pasangkan ID pengganti dengan ID asli lalu simpan jawaban ke CSV secara aman. |
| [256–265](labelling/labelling.py#L256-L265) | Batasi mode VPS ke lembar uji. Pilih folder kerja dan port loopback sesuai mode. |
| [266–276](labelling/labelling.py#L266-L276) | Tetapkan domain yang diizinkan dan buka browser hanya pada mode lokal. |
| [279–285](labelling/labelling.py#L279-L285) | Baca argumen untuk mode lokal, VPS atau impor. |
| [286–297](labelling/labelling.py#L286-L297) | Jalankan mode yang dipilih dan tangani kesalahan atau interupsi. |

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
| [3](.gitattributes#L3) | Gunakan LF pada lembar publik supaya pemeriksaan SHA-256 sama di Windows dan Linux. |

</details>

<details>
<summary>.gitignore</summary>

| Baris | Yang dilakukan kode |
|---|---|
| [1–4](.gitignore#L1-L4) | Abaikan cache Python, lingkungan virtual dan salinan otomatis Jupyter. |
| [5–7](.gitignore#L5-L7) | Hindari memasukkan pengaturan lokal dan kode akses ke Git. |
| [8–10](.gitignore#L8-L10) | Abaikan draf labelling, file sementara dan arsip lokal. |
| [11–14](.gitignore#L11-L14) | Abaikan folder data, CSV hasil dan salinannya. Hanya lembar publik tanpa jawaban yang disertakan. |
| [15–17](.gitignore#L15-L17) | Abaikan arsip ZIP dan berkas kunci lokal. |

</details>
