# Pendeteksi Judol

Proyek ini menandai komentar YouTube yang diduga mempromosikan judi online. Model membaca teks komentar. Aturan konteks membantu membedakan ajakan bermain dari peringatan seperti “Jangan main slot”.

## Mulai dari mana?

| Tujuan | Buka |
| --- | --- |
| Presentasi tugas besar | [pipeline.ipynb](pipeline.ipynb). Lihat bagian 4 untuk confusion matrix, bagian 5 untuk perbandingan metode, dan bagian 6 untuk demo. |
| Belajar per sel | [Panduan interaktif](docs/BELAJAR_PIPELINE.html). Setiap sel dilengkapi contoh penjelasan dan pertanyaan latihan. |
| Memeriksa eksperimen | Di [pipeline.ipynb](pipeline.ipynb), buka sel 33–36 untuk sebaran data dan fitur, 37–40 untuk training dan evaluasi, serta 41–46 untuk analisis kesalahan, threshold, dan kesimpulan. |
| Memeriksa data leakage | [Hasil audit](docs/TINJAUAN.md#6-audit-data-leakage) serta [percobaan di sel 40](docs/BELAJAR_PIPELINE.html#sel-40) menjelaskan pemisahan video dan pengaruh dua fitur pembentuk label. |
| Mencoba prediksi, scraping, dan pelabelan | [Mulai Demo.cmd](Mulai%20Demo.cmd) atau `python -B src/pratinjau.py` |
| Memberi label pada data asli | [Mulai Penilaian.cmd](Mulai%20Penilaian.cmd) atau menu 4 |
| Menjalankan seluruh proses | `python menu.py` |
| Latihan menjawab pertanyaan di kelas | [Panduan tugas besar](docs/PANDUAN_TUGAS_BESAR.md) dan [catatan perbaikan](docs/TINJAUAN.md) |

## Instalasi

Gunakan Python 3.12. Buka terminal di folder proyek, lalu jalankan `python -m pip install -r requirements.txt`.

Notebook sudah menyimpan hasil evaluasi. Kamu bisa membacanya langsung setelah clone. Untuk menjalankan demo dengan model yang sama, salin folder `data/` dan `artifacts/model.joblib` dari cadangan pribadi. Keduanya tidak masuk Git. Kalau ingin membuat dataset sendiri, ikuti langkah di bagian akhir.

Untuk menjalankan ulang 46 sel, buka notebook dari folder proyek setelah data dan model tersedia, lalu pilih **Run All**. Sel 12 membaca laporan tujuh metode. Ubah `HITUNG_ULANG` menjadi `True` untuk menghitung ulang ketujuhnya. Sel 38 melatih ulang sistem utama pada lima fold. Sel 40 mengulang pelatihan tanpa dua fitur pembentuk label. Kedua percobaan berjalan di memori. Model tersimpan dan draf penilaian tetap utuh.

Versi yang digunakan untuk model tersimpan adalah scikit-learn 1.9.1, pandas 3.1.1, NumPy 2.5.4, SciPy 1.18.1, dan joblib 1.6.0.

## Demo di komputer sendiri

Jalankan **Mulai Demo.cmd**, lalu biarkan terminal terbuka. Tekan Ctrl+C di terminal untuk menghentikan demo.

- [Prediksi](http://127.0.0.1:8765/) menampilkan skor, kelas model, keputusan akhir, dan alasannya. Coba contoh **Larangan** untuk melihat pengaruh aturan konteks.
- [Scraping & dataset](http://127.0.0.1:8765/dataset) menerima tautan YouTube atau kata kunci. Pilih **Pakai video contoh**, lalu **Ambil komentar**. Kamu bisa memilih hingga 3 video dan 100 komentar terbaru per video. Hasilnya bergantung pada komentar yang bisa diakses.
- **Contoh offline** memakai delapan komentar buatan. Setelah teks kosong dan duplikat disisihkan, tersisa lima teks unik.
- **Dataset tugas besar** membaca jumlah komentar dari data asli, seperti sel 4 di notebook. Scraping di demo tidak mengubah angka tersebut.
- [Pelabelan](http://127.0.0.1:8765/label) memakai salinan komentar. Gunakan halaman ini untuk berlatih tanpa memengaruhi model.

Komentar hasil demo tersimpan di `data/pratinjau/scraping/comments.csv`. File mentah berisi ID video, ID komentar, dan teks. ID komentar yang sama hanya disimpan sekali. **CSV bersih** berisi teks unik, hasil normalisasi, serta `auto_label` dari aturan. Nama akun tidak ikut disimpan. Hasil pelabelan latihan ada di `data/pratinjau/review.csv`.

## Menilai data asli

Buka **Mulai Penilaian.cmd** untuk melanjutkan daftar yang sudah ada. Gunakan satu sesi saja dan tutup file CSV di Excel selama menilai.

| Pilihan | Kapan digunakan |
| --- | --- |
| **0 · Bukan promosi** | Obrolan biasa, berita, kritik, atau larangan berjudi. |
| **1 · Promosi** | Ajakan bermain, tawaran keuntungan dari judi, atau petunjuk untuk mengakses layanan judi. |
| **S · Lewati** | Maksud penulis belum jelas. Nama merek saja belum cukup. Tinjau kembali di akhir atau diskusikan dengan penilai lain. |
| **Ctrl + Z · Urungkan** | Batalkan langkah terakhir selama masih dalam putaran yang sama. |

Setiap jawaban tersimpan otomatis sebagai draf. Pilih **Simpan draf & keluar** untuk berhenti dulu. Saat kamu membuka kembali daftar yang sama, penilaian berlanjut dari posisi terakhir.

Pilih **Simpan label ke CSV** saat jawaban sudah siap. Komentar yang dilewati bisa dinilai lain waktu. Jawaban yang sudah masuk CSV tidak bisa diurungkan lewat browser. Selama masih ada draf, jangan mengganti CSV.

Draf pengembangan ada di `data/review.draf.json` dan draf pengujian di `data/test.draf.json`. Keduanya belum digunakan oleh model. Jika memakai terminal, jalankan `python src/nilai.py review` atau `python src/nilai.py test`. Tekan Enter untuk melewati komentar dan ketik `q` untuk keluar.

## Menu terminal

Jalankan `python menu.py`. Jika daftar 300 komentar sudah tersedia, mulai dari **4**. Pilih **2** setelah menyimpan label ke CSV, lalu **5** untuk melatih ulang model. Untuk presentasi saja, pilih **8** atau **9**.

| Menu | Fungsi |
| --- | --- |
| 1 | Ambil komentar YouTube untuk dataset utama. Video uji dilewati. |
| 2 | Buat label otomatis dan gabungkan koreksi dari `review.csv`. Saat pertama kali dijalankan, pisahkan video untuk data uji. |
| 3 | Pilih komentar yang perlu dinilai. Program memprioritaskan komentar yang diberi label berbeda oleh model dan aturan. |
| 4 | Buka daftar komentar pengembangan di browser. |
| 5 | Latih model dengan data pengembangan dan simpan hasilnya. |
| 6 | Nilai komentar uji setelah model, aturan, dan ambang keputusan ditetapkan. |
| 7 | Jalankan 5-fold cross-validation. Jika data uji sudah lengkap, bandingkan hasil model dengan penilaian manual. |
| 8 | Lihat precision, recall, F1-score dan confusion matrix. |
| 9 | Periksa komentar sendiri atau tekan Enter untuk mencoba enam contoh. |

## Cara menjelaskan kode

| Lokasi | Peran |
| --- | --- |
| [src/scrape.py](src/scrape.py) | Mencari video dan mengambil komentar terbaru. |
| [src/data.py](src/data.py), [src/label.py](src/label.py) | Membuang duplikat, memisahkan video, dan menggabungkan label manual. |
| [src/review.py](src/review.py), [src/nilai.py](src/nilai.py), [src/anotasi.py](src/anotasi.py) | Memilih komentar, membaca jawaban, dan menyimpan draf penilaian. |
| [src/judol.py](src/judol.py) | Menyiapkan teks, menghitung sembilan fitur buatan, dan menerapkan aturan konteks. |
| [src/train.py](src/train.py) | Menggabungkan TF-IDF karakter, TF-IDF kata, dan sembilan fitur buatan untuk Logistic Regression. |
| [src/evaluate.py](src/evaluate.py), [src/visuals.py](src/visuals.py) | Menghitung metrik dan membuat grafik di notebook. |
| [src/jelaskan.py](src/jelaskan.py) | Menunjukkan pengaruh fitur pada satu prediksi. |
| [src/pratinjau.py](src/pratinjau.py), [src/web.py](src/web.py), [src/dataset_demo.py](src/dataset_demo.py) | Menjalankan demo, memproses permintaan dari browser, dan memisahkan data latihan dari data asli. |
| [web/](web) | HTML menyusun halaman. CSS mengatur tampilan. JavaScript merespons tindakan pengguna. CSS dan JavaScript ada di [web/static/](web/static). |
| [docs/](docs) | Panduan belajar yang bisa dibaca tanpa menjalankan aplikasi. |
| [artifacts/](artifacts) | [Hasil tiap metode](artifacts/results.csv), [hasil tiap fold](artifacts/folds.csv), dan model lokal. |

## Cara membaca hasil

F1 gabungan awal sebesar **97,30%** mengukur kesesuaian dengan label otomatis. Evaluasi berdasarkan label manual baru tersedia setelah semua komentar uji dinilai, dengan sedikitnya 20 komentar uji dan kedua kelas tersedia di data pengembangan serta data uji.

Kolom `f1` dihitung dari gabungan semua prediksi. Kolom `f1_mean` adalah rata-rata F1 dari lima fold. Kolom `f1_std` menunjukkan seberapa besar perbedaan F1 antar-fold.

## Membuat dataset baru

Gunakan salinan proyek tanpa data lama. Pilih video yang cukup beragam agar kedua kelas tersedia saat pelatihan. Skrip pengunduh menggunakan akses YouTube tidak resmi. Jalankan `--init-test` hanya sekali.

```powershell
python src/scrape.py --search "podcast indonesia" "lagu viral indonesia" --videos 10 --per-video 300
python src/label.py --init-test
python src/review.py 300
python src/anotasi.py
python src/label.py
python src/train.py
python src/evaluate.py
```

Setelah mengubah data atau model, jalankan ulang notebook dan sesuaikan kesimpulannya dengan hasil terbaru.
