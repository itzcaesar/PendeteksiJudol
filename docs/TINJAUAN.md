# Apa yang berubah dan cara menjelaskannya

Gunakan kolom terakhir untuk latihan lisan. [Panduan tugas besar](PANDUAN_TUGAS_BESAR.md) memuat hitungan dan contoh. [README](../README.md) menjelaskan urutan perintah.

## 1. Dari data mentah sampai penilaian

| Masalah lama | Perubahan | Cara menjelaskan saat presentasi |
| --- | --- | --- |
| Pengulangan gaya huruf, kapital dan spasi bisa tersebar ke dua bagian. | [data.py](../src/data.py) membentuk kunci dari teks hasil normalisasi dan merapikan spasi. Teks asli tetap dipakai untuk menghitung ciri visual. | “Saya mencocokkan isi tulisan sebelum membagi data. Huruf asli masih penting untuk mengenali penyamaran.” |
| Teks yang sudah dinilai bisa kalah oleh duplikat otomatis. | `teks_unik` mendahulukan label manusia. Bila dua ID berteks setara memiliki koreksi berbeda, proses berhenti dan menampilkan ID konflik. | “Saya mempertahankan keputusan pemeriksa. Kalau dua penilaian bertentangan, saya harus menyelesaikannya dulu.” |
| Komentar satu video bisa muncul di sisi latih dan sisi uji. | [label.py](../src/label.py) menetapkan satu dari lima fold video untuk pengujian. `split` disimpan. Sebanyak 56 isi teks muncul di kedua kelompok video. Sistem hanya mempertahankannya di bagian uji. [scrape.py](../src/scrape.py) melewati video uji saat menambah komentar. | “Saya ingin mengetahui apakah pola dari video lain dapat dikenali. Karena itu saya memisahkan sumber video dan mengecek ulang duplikat isi.” |
| Dari 300 komentar yang dulu dipilih, hanya satu yang ditandai oleh aturan. | [review.py](../src/review.py) memilih 2 komentar yang dinilai berbeda oleh model dan aturan, 36 yang ditandai keduanya, serta 262 komentar acak dari kelompok negatif. | “Kalau aturan dan model sama-sama salah, saya masih punya kesempatan menemukannya.” |
| Pemeriksa bisa mengikuti label awal. | Urutan komentar diacak. Penilai hanya melihat isi komentar. [nilai.py](../src/nilai.py) menampilkan komentar satu per satu, menerima 0 atau 1, menyimpan jawaban langsung, dan bisa melewati kasus ragu. | “Pemeriksa membaca teks tanpa mengetahui jawaban sistem.” |
| Pemeriksaan yang dipilih karena model ragu dipakai sebagai tes akhir. | `review.csv` untuk pengembangan, `test.csv` untuk penilaian akhir. Jawaban uji tidak digabung ke data latih. Kecocokan ID dan teks diperiksa sebelum pengujian. | “Latihan dan ujian punya tujuan berbeda. Saya tidak memperbaiki model memakai kunci jawaban ujian.” |
| Data uji belum dinilai. | [evaluate.py](../src/evaluate.py) menahan laporan `human_test` sampai semua jawaban uji lengkap, sedikitnya 20 teks, dan kedua kelas tersedia di data latih serta uji. | “Saya sudah menyediakan proses uji. Saat ini saya belum punya angka terhadap penilaian manusia.” |

## 2. Dari aturan sampai keputusan akhir

| Masalah lama | Perubahan | Cara menjelaskan saat presentasi |
| --- | --- | --- |
| Dua atau tiga nama kapital bisa menghasilkan kelas 2 atau 3. | [judol.py](../src/judol.py) memeriksa apakah jumlah kecocokan lebih besar dari nol. Validasi CSV menolak kelas selain 0 dan 1 pada jawaban yang sudah dinilai. | “Saya memisahkan jumlah ciri dari nomor kelas. Tiga nama mencurigakan tetap menghasilkan satu label positif.” |
| Dua kata umum atau pengulangan kata cukup untuk memicu promosi. | Gabungan kata kunci memerlukan satu istilah lebih spesifik serta istilah lain yang berbeda atau pola nama dengan angka. Kapital dan huruf hias masih dapat menjadi bukti tersendiri. | “Kata ‘situs’ dan ‘bonus’ bisa muncul di berita kampus. Keduanya saja tidak cukup.” |
| Larangan berjudi bisa ikut ditandai. | Fungsi `aturan_konteks` mencari pola larangan atau dampak buruk bersama istilah judi atau pola merek dalam satu bagian kalimat. Bentuk ajakan seperti “jangan lupa daftar” dibedakan. | “Saya menambahkan pola bahasa yang bisa dijelaskan. Sistem masih dapat salah membaca sindiran atau kutipan.” |
| Model melewatkan nama dengan angka dan istilah seperti maxwin. | `keputusan_akhir` memakai aturan konteks jika ada. Jika tidak, sistem mengikuti ambang model. [jelaskan.py](../src/jelaskan.py) memperlihatkan skor, kelas model, keputusan akhir, dan alasan. | “Model mengusulkan kelas. Dalam kasus tertentu aturan mengubah keputusan. Saya bisa menunjukkan keduanya.” |
| Pembulatan skor bisa mengubah komentar yang terpilih. | Skor asli dibandingkan dengan 0,5 sebelum ditampilkan. Angka tepat di bawah 0,5 tidak ditampilkan sebagai 0,500000. | “Angka yang dibulatkan hanya untuk dibaca manusia.” |
| Dulu opsi `--force` harus ditulis di akhir dan pengguna bisa meminta sampel melebihi jumlah komentar yang tersedia. | `argparse` menerima opsi sebelum atau sesudah jumlah. Program memilih sebanyak yang tersedia. Jika masih ada koreksi yang belum disimpan, daftar komentar lama tetap dipertahankan. | “Saya menyimpan hasil penilaian sebelum memilih komentar baru.” |

## 3. Dari pelatihan sampai pelaporan

| Masalah lama | Perubahan | Cara menjelaskan saat presentasi |
| --- | --- | --- |
| Sebagian besar contoh positif berasal dari sedikit video. | [train.py](../src/train.py) membagi bobot positif sama besar antarvideo pada setiap pelatihan. Fitur dan bobot dipelajari dari bagian latih setiap fold. | “Satu video dengan banyak promosi tidak lagi menguasai total bobot positif. Namun satu label yang keliru pada video kecil bisa menjadi lebih berpengaruh.” |
| Koreksi manusia bisa masuk ke eksperimen yang disebut label aturan. | Validasi silang menggunakan `auto_label` pada sisi latih dan uji. Model pemakaian dan pengujian manusia memakai `label` pengembangan yang sudah mencakup koreksi. | “Saya membedakan kemampuan meniru aturan dengan kemampuan memprediksi penilaian pemeriksa.” |
| Model akhir memakai seluruh data, termasuk baris uji. | Model tersimpan hanya dilatih pada 8.465 teks pengembangan. Validasi lima fold juga hanya memakai 41 video tersebut. | “Sepuluh video saya sisihkan dari pelatihan model baru.” |
| Metrik dari pembagian berbeda mudah tertukar. | [results.csv](../artifacts/results.csv) melaporkan matriks kesalahan, F1 gabungan, rata-rata F1, dan simpangan baku. Model berbobot, tanpa bobot video, dan keputusan akhir dilaporkan terpisah. | “Saya bisa mengecek apakah penambahan komponen mengubah hasil. Pada data ini ketiganya menghasilkan metrik yang sama.” |
| Materi demo menampilkan angka dan alur lama. | [Notebook](../pipeline.ipynb) membaca hasil terakhir secara bawaan. Grafik memakai F1 gabungan. Demo memisahkan kelas model dari keputusan akhir. | “Saya dapat memperagakan sistem tanpa mengambil ulang komentar atau menimpa model.” |

## 4. Bukti yang tersedia dan batasnya

- Notebook melatih model di memori pada sel 38 dan 40. Sel ini tidak menimpa model tersimpan, CSV, atau draf.
- Data lama berasal dari 51 video yang pernah dianalisis dan dipakai model terdahulu. Pembagian baru mengisolasi video dari pelatihan ulang. Untuk bukti yang lebih kuat, lakukan pengujian prospektif pada video baru setelah aturan dan model ditetapkan.
- Jumlah label menurut manusia masih nol. Kolom `checked` tidak diisi otomatis. Bobot hanya mengubah pengaruh relatif contoh yang sudah ada. Keragaman sumber dan mutu anotasi tetap perlu ditingkatkan melalui pengumpulan dan pemeriksaan nyata.


## 5. Cara membaca susunan proyek

- [Menu terminal](../menu.py) menghubungkan setiap pilihan ke satu skrip. Semua teks pengguna diteruskan sebagai argumen, dan pengambilan data hanya dimulai sesudah konfirmasi.
- [Lokasi berkas](../src/paths.py) menentukan letak data dan hasil berdasarkan folder proyek. Karena itu, menjalankan menu dari folder lain tetap memakai data yang sama.
- [Grafik notebook](../src/visuals.py) memisahkan pengaturan warna dan tampilan dari perhitungan metrik. [Laporan tiap fold](../artifacts/folds.csv) memperlihatkan dari fold mana setiap selisih berasal.
- Nama seperti `indeks_latih` dan `indeks_validasi` menjelaskan bagian data yang diproses. Fungsi pendek memisahkan pembacaan data, perhitungan fitur, pelatihan, dan pelaporan.
- Setelah perapian, fitur, label dan skor seluruh 11.133 teks berisi komentar cocok dengan versi sebelumnya. Pembagian fold, bobot dan hasil tujuh metode juga sama.

## 6. Audit data leakage

**Kesimpulan untuk presentasi.** “Saya memisahkan video sebelum training dan memeriksa ulang duplikat. Masalah utamanya ada pada acuan evaluasi. Dua ciri yang dibaca model juga membentuk label otomatis. Jadi F1 97,30% menunjukkan seberapa baik sistem mengikuti aturan. Untuk tahu seberapa sering sistem mengenali promosi yang sebenarnya, saya masih memerlukan penilaian manusia.”

### Apakah data uji ikut dipelajari?

| Pemeriksaan pada dataset awal | Hasil |
| --- | --- |
| Data sumber | ID, teks, video, penulis, dan label otomatis cocok dengan hasil pembuatan ulang dari komentar mentah. |
| Duplikat sebelum pemisahan akhir | Ada 56 teks unik yang muncul di kedua kelompok video. Sebanyak 207 baris pengembangan dengan teks tersebut disisihkan. |
| Pengembangan dan uji setelah pembersihan | Dari 8.465 dan 2.152 komentar, ada 0 ID, 0 video, dan 0 teks hasil normalisasi yang sama. Daftar ID uji cocok dengan `test.csv`. |
| Lima fold pengembangan | Tiap fold memiliki 0 video dan 0 teks hasil normalisasi yang tumpang tindih antara latih dan validasi. Setiap komentar divalidasi satu kali. |
| TF-IDF dan StandardScaler | Setiap fold membuat pipeline baru. Jumlah baris yang dipelajari scaler cocok dengan ukuran lima bagian latih, berturut-turut 6.758, 6.783, 6.780, 6.776 dan 6.763. |
| Model demo | Pelatihan ulang pada 8.465 komentar pengembangan menghasilkan kosakata, IDF, rata-rata scaler, koefisien, dan intercept yang cocok dengan model tersimpan. |
| Penilaian manusia | Tidak ada ID yang sama antara 300 komentar untuk koreksi dan 2.152 komentar uji. Kedua lembar masih memiliki 0 jawaban final. |

Nama penulis yang sama muncul di dua kelompok sebanyak 74 nama, mencakup 103 komentar uji. Kesamaan nama belum membuktikan kesamaan akun. Penulis tidak masuk ke fitur. Desain ini menguji pemisahan per video, sehingga belum bisa menjawab pertanyaan tentang penulis baru.

### Bagaimana jika tanda baca atau kalimat berubah sedikit?

Sesudah normalisasi, ganti deretan tanda baca, simbol dan spasi dengan satu spasi. Abaikan hasil kosong. Ada 14 teks yang sama antara pengembangan dan uji dengan cara ini, semuanya paling panjang 13 karakter. Ada pula 12 teks yang sama antarfold pengembangan, semuanya negatif. Teks pendek dapat berupa ungkapan umum. Audit ini tidak menghapusnya.

Untuk teks sepanjang minimal 30 karakter setelah langkah tadi, bandingkan himpunan potongan lima karakter dengan cosine similarity. Pemeriksaan mencakup 5.952 teks pengembangan dan 1.557 teks uji. Pada ambang 0,90, tidak ada pasangan lintas pengembangan dan uji. Satu pasangan di fold 2 dan 3 mencapai 0,916. Keduanya berlabel otomatis 0. Pemeriksaan ini tidak mendeteksi semua parafrasa. Perhitungan kemiripan terpisah dari training.

### Mengapa label otomatis bisa membuat hasil terlihat bagus?

Pada data pengembangan, kondisi `fancy >= 5` atau `caps_brand > 0` menghasilkan jawaban yang sama persis dengan semua label otomatis. Keduanya bisa dihitung dari teks saat aplikasi dipakai. Model tidak menerima kolom jawaban sebagai masukan, tetapi acuan dan fitur menggunakan pola yang sama.

| Percobaan pada 8.465 komentar | TP | FP | FN | F1 positif |
| --- | ---: | ---: | ---: | ---: |
| Dua kondisi sederhana tanpa training | 36 | 0 | 0 | 100% |
| Logistic Regression dengan TF-IDF dan 9 fitur | 36 | 2 | 0 | 97,30% |
| Model yang dilatih ulang tanpa `fancy` dan `caps_brand` | 0 | 15 | 36 | 0% |
| Percobaan tambahan tanpa kedua fitur tadi serta `keywords` dan `brand_num` | 0 | 2 | 36 | 0% |

Tiga model menggunakan fold, bobot kelas, bobot video, dan threshold yang sama. Skor dihitung sebelum aturan konteks diterapkan. Ketergantungan pada dua fitur sangat besar untuk data ini. Menghapus fitur tersebut dari aplikasi tidak menyelesaikan masalah acuan.

Buka [sel 39](BELAJAR_PIPELINE.html#sel-39) dan [sel 40](BELAJAR_PIPELINE.html#sel-40) untuk tiga baris pertama. Untuk mengulang baris terakhir setelah sel 40, jalankan kode berikut di notebook.

```python
from audit import prediksi_tanpa_fitur

tanpa_empat = prediksi_tanpa_fitur(pengembangan, ["fancy", "caps_brand", "keywords", "brand_num"])
print(ukur_prediksi(pengembangan.auto_label, tanpa_empat))
```

### Apa yang perlu dilakukan sebelum menyebut hasil uji akhir?

1. Gunakan `review.csv` untuk koreksi pengembangan saja. Pemilihannya sengaja memprioritaskan kasus yang sulit atau positif.
2. Tetapkan aturan, fitur, model, dan threshold sebelum melihat hasil uji. Percobaan threshold di sel 44 bersifat eksploratif.
3. Minta penilai menyelesaikan `test.csv` tanpa melihat prediksi. Laporkan hasil manusia terpisah dari validasi label otomatis.
4. Seluruh video awal pernah dianalisis pada versi lama. Untuk bukti yang lebih kuat, kumpulkan video baru setelah rancangan ditetapkan. Jika hasil uji dipakai untuk merevisi model, gunakan kumpulan baru untuk evaluasi akhir berikutnya.
