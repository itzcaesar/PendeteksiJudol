# Panduan Tugas Besar Pendeteksi Judol

Mulai dari [petunjuk pelabelan dan training](../README.md). Buka [pipeline.ipynb](../pipeline.ipynb) dan pilih **Run All** setelah menyimpan jawaban. Gunakan sel 10 untuk jumlah data latih, 15 untuk validasi, 21 untuk uji akhir, 23 untuk demo, dan 46 untuk penutup. Angka lama di panduan ini adalah contoh latihan dari eksperimen label otomatis.

## 1. Pembukaan sekitar satu menit

> Saya membuat prototipe untuk menandai dugaan promosi judi online pada komentar YouTube berbahasa Indonesia. Tantangannya, nama merek bisa disamarkan dengan huruf hias, sementara kata yang sering muncul dalam promosi juga bisa muncul dalam peringatan.
>
> Saya mengolah 11.139 komentar dari 51 video. Setelah normalisasi dan penghapusan duplikat, ada 10.617 teks unik. Saya menggunakan 41 video untuk pengembangan dan menyisihkan 10 video untuk pengujian manusia.
>
> Pada percobaan awal, dua pola dalam teks sudah cukup untuk menebak semua label yang dibuat aturan. Karena itu saya mengganti acuan penelitian dengan penilaian manusia. Sekarang hanya komentar pengembangan yang sudah dinilai yang dipakai untuk melatih model.
>
> Saya membandingkan tujuh metode dengan validasi silang per video. Untuk uji akhir saya menyisihkan video lain. Penilai membaca komentarnya tanpa melihat prediksi model.

Jika penilaian belum selesai, sampaikan tahap yang sudah kamu capai. Setelah selesai, bacakan ringkasan sel 46. Gunakan baris **Uji akhir** untuk kesimpulan. Jangan menyebut hasil validasi sebagai hasil pengujian video terpisah.

### Cara menjelaskan fitur dalam 20 detik

> Saya mengubah komentar menjadi angka. TF-IDF karakter mengenali potongan tulisan, TF-IDF kata mengenali kata dan pasangan kata, lalu sembilan fitur buatan mengukur ciri seperti huruf kapital, angka, dan tautan. Logistic Regression belajar memberi bobot pada setiap ciri. Aturan konteks membantu ketika tulisan yang mencurigakan muncul dalam kalimat larangan.

Buka [latihan fitur di sel 7](BELAJAR_PIPELINE.html#sel-7). Bandingkan contoh 1 dan 2. Teks bersihnya sama, tetapi `caps_brand` dan `caps_ratio` berubah. Skor model turun dari 0,999966 menjadi 0,000047. Keduanya menghasilkan keputusan akhir 0 karena mengandung larangan.

## 2. Demo yang paling mudah dijelaskan

Buka [pipeline.ipynb](../pipeline.ipynb) di folder utama. Tampilkan bagian 4 untuk confusion matrix, bagian 5 untuk tujuh metode, dan bagian 6 untuk demo. Gunakan [menu terminal](../menu.py) dengan perintah `python menu.py` jika ingin beralih dari notebook. Pilihan 8 membuka metrik dan 9 menerima komentar bebas. Tekan Enter pada kolom komentar untuk enam contoh.

### Latihan dengan contoh lama dari label otomatis

Untuk presentasi, sesuaikan jawaban dan angka berikut dengan hasil manual di notebook. Pada data manual, periksa kembali fold, fitur, dan nilai threshold yang berpengaruh.

Gunakan nomor sel di [panduan belajar](BELAJAR_PIPELINE.html). Nomor ini menghitung sel teks dan kode dari atas. Angka dalam kurung siku di Jupyter hanya menunjukkan urutan eksekusi kode.

| Pertanyaan | Sel yang dibuka | Contoh jawaban |
| --- | --- | --- |
| Mengapa hasil tiap fold bisa berbeda? | [34](BELAJAR_PIPELINE.html#sel-34) | Hanya 6 dari 41 video yang memiliki komentar positif menurut aturan. Dua video saja menyumbang 29 dari 36 contoh positif. |
| Apa yang dibaca model? | [36](BELAJAR_PIPELINE.html#sel-36) | Model membaca angka yang mewakili potongan karakter, kata, dan sembilan ciri tambahan. Saya bisa menunjukkan nilai sebelum dan sesudah StandardScaler. |
| Bagaimana memastikan pemisahan data? | [38](BELAJAR_PIPELINE.html#sel-38) | Pada tiap putaran, saya memeriksa bahwa video latih dan validasi terpisah. Setiap komentar mendapat satu prediksi dari model yang belum pernah melihat video asalnya. |
| Dari mana angka di confusion matrix berasal? | [40](BELAJAR_PIPELINE.html#sel-40) | Saya menggabungkan prediksi validasi dari lima putaran lalu mencocokkannya dengan label otomatis. Keempat hitungannya sama dengan laporan tersimpan. |
| Mengapa dua komentar lain ikut ditandai? | [42](BELAJAR_PIPELINE.html#sel-42) | Pada kasus pertama, huruf hias paling menaikkan skor di antara sembilan fitur buatan. Pada kasus kedua, pengaruh terbesar berasal dari emoji. Keduanya masih perlu diperiksa manusia. |
| Mengapa threshold tidak dinaikkan saja? | [44](BELAJAR_PIPELINE.html#sel-44) | Pada ambang 0,98, jumlah false positive turun dari dua menjadi satu. Namun, empat komentar positif terlewat dan F1 turun dari 97,30% ke 92,75%. |

Akhiri dengan [ringkasan di sel 46](BELAJAR_PIPELINE.html#sel-46). Sebutkan sumber label saat membacakan angka. Jika kamu memakai dataset baru, ambil hasil dari notebook yang sudah dijalankan ulang.

### Demo dari terminal

Jalankan dari PowerShell di folder proyek. Demo bisa berjalan tanpa internet.

```powershell
python src/judol.py "lagunya bagus"
python src/jelaskan.py "Jangan coba judi di PULAUWIN" "main di pulau777 auto maxwin"
python src/jelaskan.py
```

Perintah pertama menampilkan prediksi singkat. Perintah kedua menunjukkan dua keputusan yang diubah oleh konteks. Perintah ketiga menjelaskan keenam contoh berikut.

| Komentar buatan | Skor mentah | Kelas model | Keputusan akhir | Alasan |
| --- | ---: | ---: | ---: | --- |
| lagunya enak banget | 0,000043 | 0 | 0 | Mengikuti model. |
| 𝘿𝙊𝙍𝘼𝟳𝟳 bikin hari ini cerah | ≈ 1 | 1 | 1 | Ciri hias dan pola kapital sangat kuat. |
| jangan main slot gacor, uangmu bisa habis | 0,001674 | 0 | 0 | Terdapat larangan berjudi. |
| Jangan coba judi di PULAUWIN | 0,999966 | 1 | 0 | Nama kapital menaikkan skor, tetapi kalimat melarang. |
| main di pulau777 auto maxwin | 0,000112 | 0 | 1 | Ada nama berangka dan istilah spesifik. |
| situs resmi kampus ada bonus beasiswa | 0,001674 | 0 | 0 | Dua kata umum belum cukup sebagai bukti. |

**Cara menjawab kalau dosen menunjuk angka 0,999966 tetapi hasilnya 0**

> Angka itu keluaran regresi logistik. Nama kapital membuat model memberi skor tinggi. Sesudah itu, sistem memeriksa konteks dan menemukan frasa “jangan coba judi”. Karena itu keputusan akhirnya 0. Saya menampilkan dua tahap ini supaya pemeriksa bisa melihat kapan aturan memengaruhi hasil.

Contoh demo dipilih untuk menjelaskan perilaku sistem. Jangan menghitung kinerja penelitian dari keenam contoh tersebut.

### Dari bobot menjadi skor

Gunakan “jangan main slot gacor, uangmu bisa habis”. Tunjukkan kolom kontribusi di `jelaskan.py`.

1. `slot` dan `gacor` menghasilkan dua kemunculan kata kunci. Nilai mentah fitur belum langsung dikalikan bobot.
2. `StandardScaler` mengurangi nilai dengan rata-rata data latih lalu membaginya dengan simpangan baku. Nilai asli nol pun bisa mempunyai kontribusi setelah langkah ini.
3. Regresi logistik menghitung `z = konstanta + Σ(bobot × nilai fitur)`. Konstanta sekitar −9,9481. Fitur kata kunci menyumbang sekitar +3,6510. Setelah semua kontribusi disertakan, z sekitar −6,3910.
4. Fungsi sigmoid `1 / (1 + exp(−z))` menghasilkan skor 0,001674. Ambang 0,5 setara dengan z sebesar nol. Kelas model 0, dan aturan konteks juga memilih 0.
5. Skor belum diuji kalibrasinya terhadap keputusan manusia. Angka mendekati satu masih bisa keliru, seperti pada contoh nama kapital tadi.

## 3. Jelaskan alur proyek dari awal

Istilah teknis yang perlu diingat adalah *text preprocessing* untuk membersihkan teks, *feature extraction* untuk mengubahnya menjadi angka, *training* untuk mempelajari bobot, dan *cross-validation* untuk mengukur hasil pada video yang tidak dilihat model saat training. Dalam kode, `data_latih` dan `validasi` menunjukkan dua bagian yang dipakai di setiap fold.

| Tahap | Penjelasan lisan |
| --- | --- |
| [scrape.py](../src/scrape.py) | “Saya memakai yt-dlp untuk mencari ID video dan pengunduh komentar untuk mengambil komentar terbaru. ID komentar yang pernah disimpan dilewati. Sumber yang sudah dicadangkan untuk uji juga dilewati.” |
| [judol.py](../src/judol.py) | “Saya menormalkan Unicode dengan NFKC, menyatukan rangkaian huruf terpisah dan mengecilkan huruf. Contohnya 𝘿𝙊𝙍𝘼𝟳𝟳 menjadi dora77. Saya tetap menyimpan teks asli agar ciri kapital dan dekorasi tidak hilang.” |
| [label.py](../src/label.py) dan [data.py](../src/data.py) | “Saya memberi label awal melalui aturan. Ini disebut weak supervision karena label tersebut dapat salah. Saya mengelompokkan komentar menurut video dan memeriksa duplikat dari teks bersih.” |
| [review.py](../src/review.py) | “Daftar awal memprioritaskan kasus sulit dan dugaan positif. Daftar tambahan dipilih secara acak dari komentar yang belum dinilai.” |
| [nilai.py](../src/nilai.py) | “Pemeriksa melihat teks tanpa label otomatis atau skor. Jawaban pengembangan dan uji disimpan terpisah.” |
| [train.py](../src/train.py) | “Saya melatih Logistic Regression dengan TF-IDF dan sembilan ciri tambahan. Saya memakai label manusia, menyeimbangkan kelas dan membagi pengaruh contoh positif antarvideo.” |
| [evaluate.py](../src/evaluate.py) | “Saya memisahkan validasi silang pengembangan dari uji akhir. Keduanya memakai label manusia. Aturan menjadi salah satu metode yang dibandingkan.” |
| [pipeline.ipynb](../pipeline.ipynb) dan [jelaskan.py](../src/jelaskan.py) | “Notebook menampilkan distribusi, korelasi, grafik dan prediksi. Skrip demo memperlihatkan perhitungan satu keputusan.” |

### Mengapa jumlah komentar terus berubah?

| Langkah | Jumlah | Penjelasan |
| --- | ---: | --- |
| ID komentar unik | 11.139 | Bersumber dari 51 video. |
| Teks tidak kosong | 11.133 | Enam komentar kosong dikeluarkan. |
| Teks unik persis | 10.659 | Sebanyak 474 pengulangan dihapus. |
| Teks unik setelah normalisasi | 10.617 | Ada 42 variasi tambahan yang menjadi setara setelah normalisasi. |
| Pengembangan | 8.465 | Berasal dari 41 video. Ada 36 label positif otomatis dan 8.429 negatif. |
| Data uji | 2.152 | Berasal dari 10 video. Hasil penilaian belum tersedia. |

Kolom `auto_label` menyimpan label aturan. Hanya `label` dari baris dengan `checked=1` yang digunakan untuk training. `split` menunjukkan peran video. Jika teks bersih yang sama muncul pada kedua kelompok video, sistem hanya mempertahankannya di bagian uji.

## 4. Apa yang dipelajari model?

### Aturan awal dan aturan konteks

- Pola larangan atau dampak buruk yang muncul bersama istilah judi atau pola merek bisa menghasilkan 0. Contohnya “jangan main slot gacor”.
- Istilah spesifik seperti `maxwin` bersama pola nama berangka atau kata kunci berbeda bisa menghasilkan 1. Pengulangan satu kata dan pasangan kata umum saja tidak cukup.
- Jika konteks belum menentukan keputusan, aturan awal melihat bagian hias sepanjang minimal lima karakter dan pola nama kapital. Salah satu cukup. Teks hampir seluruhnya berhias mendapat pengecualian untuk perhitungan panjang bagian hias.
- Untuk prediksi akhir, sistem mengikuti skor model apabila aturan konteks tidak memberi keputusan. Ini berbeda dari cara membuat label awal. Kata yang disamarkan, sindiran, dan ucapan yang dikutip masih bisa mengecoh aturan.

### Tiga kelompok masukan

1. **TF-IDF karakter** memotong kata menjadi potongan sepanjang 2–5 karakter, termasuk batas kata. Contoh potongan dari `gacor` adalah `ga`, `gac`, dan `acor`. Sebagian potongan masih bisa cocok ketika ejaan berubah.
2. **TF-IDF kata** memakai satu kata dan pasangan kata berurutan. Dari “slot gacor” muncul `slot`, `gacor`, dan `slot gacor` jika memenuhi syarat kosakata.
3. **Sembilan fitur buatan** menangkap pola yang dipilih oleh pembuat sistem. Beberapa dihitung pada teks asli agar kapital dan dekorasi tetap terlihat.

TF mengukur frekuensi dalam komentar. IDF mengurangi pengaruh potongan yang umum di banyak komentar. `sublinear_tf=True` memakai `1 + ln(jumlah)` untuk kemunculan positif agar pengulangan tidak mendominasi. `min_df=2` mensyaratkan kemunculan pada minimal dua dokumen latih. Kosakata, IDF, dan skala fitur dipelajari ulang dalam setiap fold pelatihan.

| Nama fitur | Nilai yang diukur | Polanya juga digunakan aturan? |
| --- | --- | --- |
| `fancy` | Panjang rangkaian hias terpanjang, termasuk angka terkait, tanpa menghitung spasi | Ya |
| `brand_num` | Jumlah pola sedikitnya tiga huruf diikuti 2–3 angka, dengan spasi opsional | Ya |
| `keywords` | Jumlah kemunculan kata kunci, termasuk beberapa penyamaran seperti `g4c0r` | Ya |
| `caps_ratio` | Jumlah huruf kapital dibagi panjang teks | Tidak |
| `digit_ratio` | Jumlah digit dibagi panjang teks | Tidak |
| `emoji` | Jumlah karakter yang cocok dengan pola emoji | Tidak |
| `length` | Panjang teks asli dalam karakter Python | Tidak |
| `url` | Ada atau tidaknya pola tautan tertentu | Tidak |
| `caps_brand` | Jumlah pola merek kapital yang cocok setelah normalisasi tanpa mengubah kapital | Ya |

Penggantian angka seperti `4 → a` dilakukan saat memeriksa kata kunci dan konteks. `clean("g4c0r")` tetap menghasilkan `g4c0r`. Semua sembilan fitur masuk ke model utama. Empat di antaranya juga dipakai untuk membuat label.


`FeatureUnion` menggabungkan 58.648 fitur karakter, 18.262 fitur kata dan 9 fitur buatan. Model saat ini memiliki **76.919 kolom**. Sebagian besar nilainya nol untuk satu komentar. Jumlah fitur berubah jika kosakata latih berubah. Identitas pengguna, jumlah suka dan waktu tidak menjadi fitur. ID video dipakai untuk pembagian dan pembobotan.

### Dua jenis bobot

- `class_weight="balanced"` membuat kesalahan pada kelas yang jarang lebih berpengaruh selama pelatihan.
- Pada data pengembangan, 36 positif tersebar di enam video dengan jumlah 17, 12, 4, 1, 1, 1. Bobot tambahan memberi masing-masing video total bobot positif `36/6 = 6`. Pada video dengan 17 positif, satu komentar memperoleh `6/17`. Pada video dengan satu positif, komentar tersebut mendapat 6. Bobot negatif tambahan tetap 1. Hitungan diulangi hanya dari bagian latih setiap fold.

Ini mengurangi dominasi satu sumber tetapi memperbesar pengaruh satu label keliru di video yang jarang muncul. Karena itu perbandingan tanpa bobot video tetap disediakan.

## 5. Latihan menghitung metrik dengan arsip label otomatis

Lima fold pengembangan masing-masing memuat 12, 1, 2, 4 dan 17 positif otomatis. Pada tiap putaran, empat fold dipakai untuk belajar dan satu untuk menguji. **Tabel menggunakan acuan aturan**, termasuk untuk membandingkan metode yang mungkin mengandalkan ciri yang sama dengan aturan.

| Metode | Presisi | Recall | F1 gabungan | Rata-rata F1 |
| --- | ---: | ---: | ---: | ---: |
| Aturan pembuat label | 1,0000 | 1,0000 | 1,0000 | 1,0000 |
| Naive Bayes | 0 | 0 | 0 | 0 |
| SVM linear | 0 | 0 | 0 | 0 |
| Regresi logistik teks | 0 | 0 | 0 | 0 |
| Regresi logistik + 9 fitur | 0,9474 | 1,0000 | 0,9730 | 0,9600 |
| Ditambah bobot video | 0,9474 | 1,0000 | 0,9730 | 0,9600 |
| Sistem akhir dengan konteks | 0,9474 | 1,0000 | 0,9730 | 0,9600 |

Naive Bayes menggabungkan bukti fitur dengan asumsi independensi bersyarat. SVM linear mencari pemisah dengan margin besar. Regresi logistik menjumlahkan kontribusi lalu mengubah hasilnya menjadi skor.

Ketiga metode teks tidak menemukan satu pun positif saat video dipisahkan. Naive Bayes menandai satu negatif. Dua metode teks lain tidak menandai apa pun. Program memberi nilai 0 pada presisi yang tidak terdefinisi ketika tidak ada prediksi positif. Data positif sangat sedikit dan pola antarvideo bisa berbeda. Hasil ini tidak membuktikan bahwa algoritma tersebut selalu gagal.

### Hitung sendiri F1 sistem akhir

| Acuan aturan | Prediksi 0 | Prediksi 1 |
| --- | ---: | ---: |
| 0 | 8.427 benar negatif (TN) | 2 positif palsu (FP) |
| 1 | 0 negatif palsu (FN) | 36 benar positif (TP) |

- Presisi menjawab “Dari semua yang ditandai model, berapa yang juga ditandai aturan?” Hasilnya `36/(36+2) = 94,74%`.
- Recall menjawab “Dari semua yang ditandai aturan, berapa yang ditemukan model?” Hasilnya `36/(36+0) = 100%`.
- F1 gabungan adalah rata-rata harmonik presisi dan recall dari prediksi gabungan. Hasilnya `2TP/(2TP+FP+FN) = 72/74 ≈ 0,9730`.
- Rata-rata F1 menghitung F1 tiap fold lebih dulu, lalu memberi tiap fold bobot sama. Hasilnya 0,9600 dengan simpangan baku 0,0800. Jumlah positif per fold sangat berbeda sehingga hasil dua cara menghitung F1 bisa berbeda.

## 6. Latihan tanya jawab di kelas

Tutup kolom jawaban lalu coba jelaskan dengan bahasamu sendiri.

| Pertanyaan | Contoh jawaban singkat |
| --- | --- |
| Mengapa memakai ML kalau aturan mendapat 1,000? | Aturan membuat kunci jawabannya sendiri. Keunggulan ML terhadap aturan baru dapat dinilai melalui label independen. |
| Mengapa tidak memakai akurasi saja? | Selalu menjawab 0 pada pengembangan memberi akurasi sekitar 99,57% tetapi melewatkan seluruh 36 komentar yang ditandai oleh aturan. |
| Apakah skor 0,9730 berarti sistem 97,3% akurat? | Itu F1 kelas positif terhadap aturan. Akurasi dan kesesuaian dengan penilaian manual adalah ukuran berbeda. |
| Mengapa hasil lama 0,9523 berubah? | Aturan, pembersihan, data latih, pembagian berdasarkan video dan cara menghitung ringkasan telah berubah. Saya tidak menyimpulkan adanya peningkatan dari dua angka itu. |
| Mengapa pembobotan dan aturan konteks memberi nilai yang sama? | Pada data pengembangan ini tidak ada kenaikan F1. Saya tetap menunjukkan hasil pembanding dan contoh buatan yang memperlihatkan perubahan keputusan. |
| Apa bedanya korelasi, bobot, dan kontribusi? | Korelasi mengukur hubungan satu fitur dengan label. Bobot dipelajari bersama fitur lain. Kontribusi satu komentar adalah nilai fitur setelah pemrosesan dikali bobot. |
| Mengapa ambang 0,5? | Ini titik awal klasifikasi biner. Untuk mengubahnya saya perlu data validasi pengembangan dan pertimbangan biaya salah tanda serta kasus terlewat. |
| Apakah masih ada risiko kebocoran atau bias? | Video dan teks bersih dipisahkan untuk model baru. Namun data pernah dianalisis dalam versi lama. Merek serupa juga bisa muncul pada beberapa video. Saya masih memerlukan pengujian pada video baru. |
| Mengapa 300 komentar itu tidak dijadikan data uji? | Saya memilihnya untuk memeriksa label yang berpotensi keliru. Untuk pengujian, saya menyisihkan 2.152 komentar dari 10 video lain. |
| Kapan hasil evaluasi dengan label manual tersedia? | Setelah semua baris uji diperiksa, minimal 20 teks, dan dua kelas tersedia di uji serta pengembangan. Hasilnya dihitung ulang dengan evaluate.py. |
| Apakah jumlah 20 menjamin hasil terpercaya? | Itu hanya syarat program. Saya tetap perlu melaporkan banyaknya positif dan negatif. Jika hanya ada satu positif, satu keputusan dapat mengubah recall dari 0 menjadi 100%. |
| Apa perbaikan berikutnya? | Selesaikan anotasi, bandingkan sistem dan aturan terhadap penilaian manusia, lalu kumpulkan video baru dengan variasi merek dan konteks yang lebih luas. |

**Uji kesiapan** · Dalam dua menit, jelaskan mengapa dua skor model yang berbeda bisa dibalik oleh aturan konteks, dari mana angka 72/74 berasal, dan mengapa pengujian manusia tetap diperlukan.
