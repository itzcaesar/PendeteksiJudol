# Apa yang berubah dan cara menjelaskannya

Gunakan kolom terakhir untuk latihan lisan. [Panduan tugas besar](PANDUAN_TUGAS_BESAR.md) memuat hitungan dan contoh. [README](../README.md) menjelaskan urutan perintah.

## 1. Dari data mentah sampai penilaian

| Masalah lama | Perubahan | Cara menjelaskan saat presentasi |
| --- | --- | --- |
| Pengulangan gaya huruf, kapital dan spasi bisa tersebar ke dua bagian. | [data.py](../src/data.py) membentuk kunci dari teks hasil normalisasi dan merapikan spasi. Teks asli tetap dipakai untuk menghitung ciri visual. | “Saya mencocokkan isi tulisan sebelum membagi data. Huruf asli masih penting untuk mengenali penyamaran.” |
| Teks yang sudah dinilai bisa kalah oleh duplikat otomatis. | `teks_unik` mendahulukan label manusia. Bila dua ID berteks setara memiliki koreksi berbeda, proses berhenti dan menampilkan ID konflik. | “Saya mempertahankan keputusan pemeriksa. Kalau dua penilaian bertentangan, saya harus menyelesaikannya dulu.” |
| Komentar satu video bisa muncul di sisi latih dan sisi uji. | [label.py](../src/label.py) menetapkan satu dari lima lipatan video untuk pengujian. `split` disimpan. Sebanyak 56 isi teks muncul di kedua kelompok video. Sistem hanya mempertahankannya di bagian uji. [scrape.py](../src/scrape.py) melewati video uji saat menambah komentar. | “Saya ingin mengetahui apakah pola dari video lain dapat dikenali. Karena itu saya memisahkan sumber video dan mengecek ulang duplikat isi.” |
| Antrean lama hanya memuat satu positif otomatis di antara 300 teks. | [review.py](../src/review.py) juga memasukkan positif yang disepakati oleh model dan aturan. Antrean sekarang memuat 2 ketidaksepakatan, 36 positif yang disepakati dan 262 sampel acak. Tidak ada kasus ragu tambahan pada putaran ini. | “Kalau aturan dan model sama-sama salah, saya masih punya kesempatan menemukannya.” |
| Pemeriksa bisa mengikuti label awal. | Antrean diacak dan hanya menyimpan ID, teks, label kosong dan status. [nilai.py](../src/nilai.py) menampilkan komentar satu per satu, menerima 0 atau 1, menyimpan jawaban langsung, dan bisa melewati kasus ragu. | “Pemeriksa membaca teks tanpa mengetahui jawaban sistem.” |
| Pemeriksaan yang dipilih karena model ragu dipakai sebagai tes akhir. | `review.csv` untuk pengembangan, `test.csv` untuk penilaian akhir. Jawaban uji tidak digabung ke data latih. Kecocokan ID dan teks diperiksa sebelum pengujian. | “Latihan dan ujian punya tujuan berbeda. Saya tidak memperbaiki model memakai kunci jawaban ujian.” |
| Data uji belum dinilai. | [evaluate.py](../src/evaluate.py) menahan laporan `human_test` sampai semua jawaban uji lengkap, sedikitnya 20 teks, dan kedua kelas tersedia di data latih serta uji. | “Saya sudah menyediakan proses uji. Saat ini saya belum punya angka terhadap penilaian manusia.” |

## 2. Dari aturan sampai keputusan akhir

| Masalah lama | Perubahan | Cara menjelaskan saat presentasi |
| --- | --- | --- |
| Dua atau tiga nama kapital bisa menghasilkan kelas 2 atau 3. | [judol.py](../src/judol.py) memeriksa apakah jumlah kecocokan lebih besar dari nol. Validasi CSV menolak kelas selain 0 dan 1 pada jawaban yang sudah dinilai. | “Saya memisahkan jumlah ciri dari nomor kelas. Tiga nama mencurigakan tetap menghasilkan satu label positif.” |
| Dua kata umum atau pengulangan kata cukup untuk memicu promosi. | Gabungan kata kunci memerlukan satu istilah lebih spesifik serta istilah lain yang berbeda atau pola nama dengan angka. Kapital dan huruf hias masih dapat menjadi bukti tersendiri. | “Kata ‘situs’ dan ‘bonus’ bisa muncul di berita kampus. Keduanya saja tidak cukup.” |
| Larangan berjudi bisa ikut ditandai. | Fungsi `aturan_konteks` mencari pola larangan atau dampak buruk bersama istilah judi atau pola merek dalam satu bagian kalimat. Bentuk ajakan seperti “jangan lupa daftar” dibedakan. | “Saya menambahkan pola bahasa yang bisa dijelaskan. Sistem masih dapat salah membaca sindiran atau kutipan.” |
| Model melewatkan nama dengan angka dan istilah seperti maxwin. | `keputusan_akhir` memakai aturan konteks jika ada. Jika tidak, sistem mengikuti ambang model. [jelaskan.py](../src/jelaskan.py) memperlihatkan skor, kelas model, keputusan akhir, dan alasan. | “Model mengusulkan kelas. Dalam kasus tertentu aturan mengubah keputusan. Saya bisa menunjukkan keduanya.” |
| Pembulatan bisa mengubah pilihan antrean. | Skor asli dibandingkan dengan 0,5 sebelum ditampilkan. Angka tepat di bawah 0,5 tidak ditampilkan sebagai 0,500000. | “Angka yang dibulatkan hanya untuk dibaca manusia.” |
| `--force` gagal jika ditulis dahulu, dan jumlah sampel bisa melebihi persediaan. | `argparse` menerima opsi sebelum atau sesudah jumlah. Pemilihan dibatasi data yang ada. Koreksi yang belum tersimpan mencegah penggantian antrean. | “Antrean baru tidak boleh menghilangkan pekerjaan pemeriksa.” |

## 3. Dari pelatihan sampai pelaporan

| Masalah lama | Perubahan | Cara menjelaskan saat presentasi |
| --- | --- | --- |
| Sebagian besar contoh positif berasal dari sedikit video. | [train.py](../src/train.py) membagi bobot positif sama besar antarvideo pada setiap pelatihan. Fitur dan bobot dipelajari dari bagian latih setiap lipatan. | “Satu video dengan banyak promosi tidak lagi menguasai total bobot positif. Namun satu label yang keliru pada video kecil bisa menjadi lebih berpengaruh.” |
| Koreksi manusia bisa masuk ke eksperimen yang disebut label aturan. | Validasi silang menggunakan `auto_label` pada sisi latih dan uji. Model pemakaian dan pengujian manusia memakai `label` pengembangan yang sudah mencakup koreksi. | “Saya membedakan kemampuan meniru aturan dengan kemampuan memprediksi penilaian pemeriksa.” |
| Model akhir memakai seluruh data, termasuk baris uji. | Model tersimpan hanya dilatih pada 8.465 teks pengembangan. Validasi lima lipatan juga hanya memakai 41 video tersebut. | “Sepuluh video saya sisihkan dari pelatihan model baru.” |
| Metrik dari pembagian berbeda mudah tertukar. | [results.csv](../artifacts/results.csv) melaporkan matriks kesalahan, F1 gabungan, rata-rata F1, dan simpangan baku. Model berbobot, tanpa bobot video, dan keputusan akhir dilaporkan terpisah. | “Saya bisa mengecek apakah penambahan komponen mengubah hasil. Pada data ini ketiganya menghasilkan metrik yang sama.” |
| Materi demo menampilkan angka dan alur lama. | [Notebook](../pipeline.ipynb) membaca hasil terakhir secara bawaan. Grafik memakai F1 gabungan. Demo memisahkan kelas model dari keputusan akhir. | “Saya dapat memperagakan sistem tanpa mengambil ulang komentar atau menimpa model.” |

## 4. Bukti yang tersedia dan batasnya

- Semua sel kode notebook dijalankan pada mode baca. Pelatihan dan evaluasi dijalankan terpisah lewat skrip.
- Data lama berasal dari 51 video yang pernah dianalisis dan dipakai model terdahulu. Pembagian baru mengisolasi video dari pelatihan ulang. Untuk bukti yang lebih kuat, lakukan pengujian prospektif pada video baru setelah aturan dan model dibekukan.
- Jumlah label menurut manusia masih nol. Kolom `checked` tidak diisi otomatis. Bobot hanya mengubah pengaruh relatif contoh yang sudah ada. Keragaman sumber dan mutu anotasi tetap perlu ditingkatkan melalui pengumpulan dan pemeriksaan nyata.


## 5. Cara membaca susunan proyek

- [Menu terminal](../menu.py) menghubungkan setiap pilihan ke satu skrip. Semua teks pengguna diteruskan sebagai argumen, dan pengambilan data hanya dimulai sesudah konfirmasi.
- [Lokasi berkas](../src/paths.py) menentukan letak data dan hasil berdasarkan folder proyek. Karena itu, menjalankan menu dari folder lain tetap memakai data yang sama.
- [Grafik notebook](../src/visuals.py) memisahkan pengaturan warna dan tampilan dari perhitungan metrik. [Laporan tiap lipatan](../artifacts/folds.csv) memperlihatkan dari lipatan mana setiap selisih berasal.
- Nama seperti `indeks_latih` dan `indeks_validasi` menjelaskan bagian data yang diproses. Fungsi pendek memisahkan pembacaan data, perhitungan fitur, pelatihan, dan pelaporan.
- Setelah perapian, fitur, label dan skor seluruh 11.133 teks berisi komentar cocok dengan versi sebelumnya. Pembagian lipatan, bobot dan hasil tujuh metode juga sama.
