# Pendeteksi Judol

Sistem menandai komentar YouTube yang diduga mempromosikan judi online. Kelas **1** berarti terindikasi promosi dan **0** berarti tidak ditandai.

**Untuk presentasi, buka [pipeline.ipynb](pipeline.ipynb).** Bagian 4 menunjukkan *confusion matrix* dan rumus metrik, bagian 5 membandingkan tujuh metode, dan bagian 6 berisi demo. Output sudah tersimpan. Untuk belajar, buka [panduan interaktif 32 sel](docs/BELAJAR_PIPELINE.html) dan bandingkan empat contoh di [sel 7 tentang fitur](docs/BELAJAR_PIPELINE.html#sel-7). [Panduan tugas besar](docs/PANDUAN_TUGAS_BESAR.md) berisi latihan tanya jawab dan [tinjauan teknis](docs/TINJAUAN.md) menjelaskan perbaikan.

## Setelah clone dari GitHub

Untuk membaca hasil tanpa menjalankan kode, buka [pipeline.ipynb](pipeline.ipynb). Untuk latihan interaktif, buka [docs/BELAJAR_PIPELINE.html](docs/BELAJAR_PIPELINE.html) di browser lokal.

Repositori menyertakan kode, notebook, dokumentasi dan ringkasan evaluasi. Folder `data/`, model `artifacts/model.joblib`, draf, kode akses, dan arsip VPS disimpan di luar Git. Untuk menjalankan ulang proyek dengan data yang sama, salin folder data dan model dari cadangan privat milik proyek. Untuk memakai data baru, ikuti langkah pengumpulan dan pelatihan di bagian akhir README.

## Versi online untuk VPS

[Panduan Docker Compose](deploy/README.md) menjelaskan cara menjalankan demo prediksi publik di `/` dan pelabelan privat untuk satu penilai di `/label`. Paket untuk instalasi baru dibuat dengan `python -B deploy/paket.py`. Simpan arsip secara privat karena memuat komentar.

## Menilai komentar di browser lokal

Klik dua kali [Mulai Penilaian.cmd](Mulai%20Penilaian.cmd) di File Explorer. Bisa juga ketik `python src/anotasi.py` atau pilih **4** di menu terminal. Biarkan terminal terbuka. Jika browser tidak terbuka otomatis, salin alamat lokal yang muncul di terminal.

1. Baca satu komentar, lalu pilih **Bukan promosi** (`0`) atau **Promosi** (`1`). Buka **Pedoman** untuk contoh.
2. Tekan **Lewati** (`S`) jika ragu. Di akhir putaran, pilih **Tinjau yang dilewati**. Komentar yang dilewati tetap tanpa label.
3. Setiap langkah disimpan otomatis sebagai draf di komputer ini. Klik **Simpan draf & keluar** untuk berhenti kapan saja. Buka antrean yang sama untuk melanjutkan dari posisi terakhir. **Urungkan** (`Ctrl + Z`) tetap berfungsi dalam putaran yang sama, termasuk setelah membuka ulang draf.
4. Saat jawaban sudah siap, pilih **Terapkan label ke CSV** lalu **Terapkan & keluar**. Kamu bisa menerapkan sebagian jawaban. Komentar yang belum dijawab atau dilewati kembali ke antrean. Setelah diterapkan, jawaban tidak bisa diurungkan di browser.

Misalnya, kamu menilai 10 komentar dan melewati 2 komentar. Saat dibuka lagi, alat menampilkan komentar ke-13 dan menyimpan 2 komentar tadi untuk ditinjau di akhir putaran. Menu terminal menghitung label yang sudah masuk CSV dan menandai antrean yang memiliki draf.

Draf pengembangan ada di `data/review.draf.json` dan draf uji di `data/test.draf.json`. Draf belum dipakai untuk training atau evaluasi. Jangan mengedit atau mengganti CSV saat masih ada draf.

Gunakan satu sesi per antrean dan tutup CSV di Excel selama menilai. Alat berjalan di komputer sendiri. Halaman hanya menerima teks komentar saat ini dan progres, tanpa prediksi model.

Antrean pengembangan memakai `data/review.csv`. Setelah menilai, jalankan menu **2** untuk menggabungkan koreksi, lalu **5** untuk melatih ulang. Buka data uji melalui menu **6** setelah model dan aturan ditetapkan. Jawaban uji tetap di `data/test.csv` dan digunakan saat evaluasi melalui menu **7**.

## Menu terminal

Buka terminal di folder proyek dan jalankan perintah berikut.

```powershell
python menu.py
```

Untuk instalasi baru, gunakan Python 3.12 dan jalankan `python -m pip install -r requirements.txt` sekali. Masukkan nomor lalu tekan Enter. Ketik `q` di menu utama untuk keluar.

| Pilihan | Kapan digunakan |
| --- | --- |
| **8** | Tampilkan precision, recall, F1-score, dan confusion matrix dari evaluasi tersimpan. |
| **9** | Uji komentar sendiri atau tekan Enter untuk enam contoh dengan penjelasan fitur. |
| 1 | Ambil komentar terbaru melalui kata kunci atau tautan YouTube. Perlu internet. ID yang pernah disimpan dan video uji dilewati. |
| 2 | Buat label otomatis dan gabungkan koreksi pengembangan. Jika belum ada pembagian, sisihkan video uji satu kali. |
| 3 | Buat antrean pengembangan baru. Simpan koreksi dengan pilihan 2 sebelum mengganti antrean. |
| 4 | Buka penilaian komentar pengembangan di browser. |
| 5 | Latih ulang dan simpan model dari data pengembangan. |
| 6 | Buka penilaian data uji di browser setelah model, ambang dan aturan ditetapkan. |
| 7 | Jalankan validasi lima lipatan serta uji manusia jika tersedia. Perbarui dua berkas laporan. |

**Untuk data yang tersedia**, antrean sudah dibuat. Mulai dari 4 untuk memeriksa komentar, lanjutkan dengan 2 dan 5. Setelah pengembangan selesai, gunakan 6 dan 7. Jika hanya ingin presentasi, cukup gunakan 8 dan 9.

## Pedoman penilaian

Baca komentar tanpa melihat skor. Pilih 1 untuk ajakan bermain, tawaran keuntungan judi, atau arahan untuk mengakses layanan judi. Pilih 0 untuk larangan, kritik, berita, atau slang biasa. Nama merek saja belum cukup untuk memastikan maksud penulis.

Diskusikan kasus yang meragukan dengan penilai kedua. Jangan pindahkan jawaban uji ke data latih.

Versi terminal tetap tersedia melalui `python src/nilai.py review` atau `python src/nilai.py test`. Khusus versi terminal, tekan Enter untuk melewati komentar dan ketik `q` untuk kembali.

## Isi folder

| Lokasi | Fungsi |
| --- | --- |
| [src](src) | Skrip pengambilan data, aturan, pelatihan, evaluasi, dan tampilan grafik. |
| [data](data) | `comments.csv` untuk komentar asli, `labeled.csv` untuk label dan pembagian video, `review.csv` dan `test.csv` untuk penilaian. |
| [artifacts](artifacts) | Model `model.joblib`, [ringkasan hasil](artifacts/results.csv) dan [hasil per lipatan](artifacts/folds.csv). |
| [docs](docs) | Bahan belajar dan panduan tugas besar. |

## Urutan membaca kode

1. [scrape.py](src/scrape.py) mengambil komentar melalui `ambil_komentar`.
2. [judol.py](src/judol.py) membersihkan teks, menghitung fitur dan menentukan `label_aturan`. Fungsi `clean` dan `feature_matrix` tetap memakai nama aslinya agar model tersimpan bisa dimuat.
3. [data.py](src/data.py) memisahkan data menurut video. [label.py](src/label.py) menggabungkan koreksi manusia.
4. [train.py](src/train.py) menggabungkan TF-IDF dengan fitur buatan lalu melatih Logistic Regression.
5. [evaluate.py](src/evaluate.py) menjalankan 5-fold cross-validation dan menghitung precision, recall, F1-score serta confusion matrix.
6. [jelaskan.py](src/jelaskan.py) memperlihatkan bagaimana kontribusi fitur dan aturan konteks menghasilkan keputusan.

## Memahami hasil

- `cv_rule_labels` mengukur kesesuaian terhadap `auto_label` pada video pengembangan. Angka F1 gabungan 97,30% pada dataset awal belum menunjukkan tingkat ketepatan terhadap penilaian manusia.
- `human_test` memakai label pengembangan yang bisa dikoreksi dan menguji pada video terpisah. Seluruh data uji perlu dinilai, minimal 20 teks dengan dua kelas di uji dan pengembangan. Laporkan jumlah positif dan negatifnya.
- Kolom `f1` dihitung dari seluruh prediksi. `f1_mean` dan `f1_std` merangkum variasi lima lipatan. Pengujian manusia tunggal tidak memiliki dua nilai terakhir.
- Setelah mengubah data atau kode model, ulangi pelatihan dan evaluasi, kemudian jalankan semua sel notebook dan sesuaikan kesimpulan tertulis. `HITUNG_ULANG=True` di notebook menghitung evaluasi di memori tanpa mengganti berkas tersimpan.

## Perintah langsung

```powershell
python src/judol.py "jangan main slot gacor"
python src/jelaskan.py "Jangan coba judi di PULAUWIN"
```

Untuk memulai kumpulan baru, gunakan folder proyek terpisah dengan folder `src` dan berkas program yang sama, tanpa menyalin data penelitian lama.

```powershell
python src/scrape.py --search "podcast indonesia" "lagu viral indonesia" --videos 10 --per-video 300
python src/label.py --init-test
python src/review.py 300
python src/nilai.py review
python src/label.py
python src/train.py
python src/evaluate.py
```

Pengunduh memakai antarmuka tidak resmi YouTube. Sediakan cukup video dan contoh dari kedua kelas untuk setiap pelatihan. Gunakan `--init-test` hanya sebelum anotasi pertama. Sesudah itu cukup jalankan `python src/label.py` saat ada tambahan komentar.

Versi pengujian mencakup Python 3.12.10, pandas 3.1.1, NumPy 2.5.4, SciPy 1.18.1, scikit-learn 1.9.1, dan joblib 1.6.0. Jika versi pustaka berbeda, latih ulang model dan periksa hasilnya.
