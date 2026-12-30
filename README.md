# Deteksi promosi judi online di komentar YouTube

Untuk presentasi, buka **[pipeline.ipynb](pipeline.ipynb)**. Di atas setiap sel kode ada penjelasan istilah, nomor slide dan contoh kalimat yang bisa kamu ucapkan. Grafik sudah tersimpan di notebook.

## Mulai

Gunakan Python 3.12. Buka terminal di folder proyek. Perintah pertama cukup dijalankan sekali.

```sh
python -m pip install -r requirements.txt
python menu.py
```

| Menu | Kegunaan |
|---|---|
| 1 | Buka notebook di VS Code atau Jupyter. Pilih kernel Python yang sama lalu **Restart Kernel and Run All**. |
| 2–3 | Ambil komentar dari tautan atau cari video dengan kata kunci. Kosongkan batas untuk mengambil semua komentar yang dapat diakses. |
| 4 | Bersihkan ulang hasil scraping jika kamu mengubah isinya secara manual. |
| 5 | Mulai atau lanjutkan labelling 500 komentar pengembangan. |
| 6 | Buka labelling 2.152 komentar uji. |
| Q | Keluar. |

## Urutan presentasi

| Sel | Yang dijelaskan |
|---|---|
| 01–04 | Bedakan ajakan dan peringatan. Tunjukkan asal komentar, label dan tabel berisi 500 baris, 9 fitur numerik serta 1 target. |
| 05–09 | Jelaskan TF-IDF, Logistic Regression, regularisasi serta cara mengubah skor menjadi keputusan. Hanya Logistic Regression yang dilatih. Aturan konteks memeriksa hasilnya. |
| 10–12 | Baca F1 latih dan validasi per video, confusion matrix, precision serta recall. Periksa berapa promosi yang lolos. |
| 13–14 | Tunjukkan perubahan F1 saat fitur diacak. Penurunan terbesar menunjukkan fitur yang paling diandalkan pada sampel ini. |
| 15–17 | Coba satu kalimat tanpa internet atau isi `TAUTAN` di sel 17 dan tekan **Shift + Enter** untuk memindai video. |
| 18–19 | Sebutkan sumber label, status uji akhir dan keterbatasan hasil. |

**Cara membaca hasil sementara.** Dari 500 komentar berlabel AI, 23 dianggap promosi. Menebak semuanya sebagai komentar biasa sudah memberi accuracy 95,40% tetapi melewatkan semua promosi. Karena itu, tunjukkan juga F1 gabungan, precision dan recall di sel 11–12. Sebanyak 17 promosi berasal dari satu video. Hasil per fold masih mudah berubah.

## Data lokal

Folder `data/` tidak diunggah ke Git. Salin empat CSV berikut jika ingin menjalankan ulang penelitian di komputer lain.

| Berkas | Isi |
|---|---|
| `comments.csv` | 11.139 komentar awal. Kolom `split` menentukan video pengembangan dan video uji. |
| `review.csv` | 500 komentar pengembangan untuk labelling manual. |
| `labelling_ai.csv` | Label sementara untuk 500 komentar yang sama. |
| `test.csv` | Lembar uji akhir yang terpisah dari training. |

Notebook memproses fitur, model dan hasil pemindaian di memori. [Kode scraping dan pembersihan](src/data_youtube.py) memperbarui satu berkas `data/scraping.csv` hanya jika kamu menggunakan menu 2–4. Hasil beberapa sesi digabung, lalu ID dan teks berulang disaring. Data tersebut tidak masuk training otomatis. YouTube bisa membatasi komentar atau balasan yang dapat dibaca.

## Labelling bersama teman

1. Untuk komputer lain, kirim folder [labelling/](labelling/), `menu.py` dan `data/review.csv` dengan susunan folder yang sama. Cukup pasang pandas dengan `python -m pip install pandas`. Temanmu bisa menjalankan `python menu.py` dan memilih **5**. Simpan label AI terpisah supaya tidak memengaruhi keputusan temanmu.
2. Tekan **1** untuk promosi, **0** untuk bukan promosi, **S** jika ragu, atau **Ctrl + Z** untuk mengurungkan. Pilih **Simpan draf & keluar** untuk berhenti sementara. Setiap lembar hanya memakai satu draf. Buka lagi lewat menu yang sama untuk melanjutkan.
3. Tinjau komentar yang dilewati lalu pilih **Simpan label ke CSV**. Draf terhapus setelah jawaban disimpan ke CSV. Kerjakan satu lembar di satu komputer agar jawaban tidak saling menimpa.
4. Setelah 500 jawaban tersimpan, gunakan `review.csv` yang sudah diisi di folder `data/`. Jalankan ulang notebook dan pastikan sel 03 menampilkan **Label manual**. Selama masih ada jawaban kosong atau draf, seluruh training dan validasi tetap menggunakan label AI.
5. Setelah metode ditetapkan, selesaikan `test.csv` lewat menu **6** tanpa melihat prediksi. Ubah `UJI_AKHIR` di sel 18 menjadi `True` dan jalankan ulang untuk laporan akhir. Jika model diubah setelah melihat hasil uji, gunakan video baru untuk pengujian berikutnya.
