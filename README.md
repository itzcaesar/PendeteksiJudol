# Pendeteksi Judol

Proyek ini menandai komentar YouTube yang diduga mempromosikan judi online. Model membaca teks komentar. Aturan konteks membantu membedakan ajakan bermain dari peringatan seperti “Jangan main slot”.

## Mulai dari mana?

**Untuk melihat hasil sementara**, buka [sel 15](docs/BELAJAR_PIPELINE.html#sel-15) atau pilih menu **8**. [Notebook](pipeline.ipynb) menampilkan sumber label di sel 10, perbandingan metode di sel 19 dan kesimpulan di sel 46. Angka pada panduan HTML adalah contoh tetap dari percobaan AI. Gunakan notebook untuk hasil terbaru.

### Percobaan sementara dengan label AI

Jalankan `python src/percobaan_ai.py` untuk mengulangi percobaan lokal. Program mencocokkan ID di `data/penilaian_ai.csv` dengan daftar pengembangan, melakukan validasi silang per video, lalu melatih model demo dengan semua label AI yang lolos pemeriksaan. Model, hasil per metode, rincian fold dan learning curve tersimpan di `artifacts/ai/`. Berkas penilaian temanmu tetap terpisah.

Selama daftar pertama belum selesai, notebook bisa memakai label AI jika model sementara tersedia. Setelah penilaian lengkap disimpan ke CSV, jalankan menu **5**, buka ulang demo, lalu pilih **Restart Kernel and Run All** di notebook. Periksa bahwa sel 10 sudah menunjukkan label manual. Menu **5** dan **7** hanya menerima jawaban manusia. Jangan tunjukkan usulan AI atau prediksi pada komentar yang sedang dinilai temanmu.

**Untuk dataset yang sudah ada, langsung buka [Mulai Penilaian.cmd](Mulai%20Penilaian.cmd).** Daftar asli berisi 300 komentar pengembangan. Pelabelan di halaman demo hanya untuk latihan. Draf latihan dan draf penelitian disimpan terpisah.

### Langkah penelitian dengan label manual

1. **Nilai daftar pengembangan.** Baca isi komentar. Tekan **1** untuk promosi, **0** untuk bukan promosi, atau **S** jika masih ragu. Pilih **Simpan draf & keluar** bila ingin istirahat. Buka kembali berkas yang sama untuk melanjutkan.
2. **Selesaikan daftar.** Klik **Tinjau yang dilewati**, lalu **Simpan label ke CSV** dan **Simpan & keluar**. Buka [Menu.cmd](Menu.cmd) atau jalankan `python menu.py` dari folder proyek. Pastikan angka pengembangan mencapai 300/300 dan tidak ada draf. Hindari menu 3 selama daftar awal masih dikerjakan.
3. **Pilih menu 5.** Program melatih Logistic Regression dengan label manusia dan menyimpan `artifacts/model_manual.joblib`. Jika baru daftar pertama yang selesai, 300 jawaban masuk training. Sebanyak 8.165 komentar lain tetap di luar training. Buka ulang demo supaya model baru dimuat.
4. **Periksa validasi sebelum menguji.** Di [pipeline.ipynb](pipeline.ipynb), pilih **Run All**. Buka sel 10 untuk jumlah label, 11–13 untuk pemilihan regularisasi dan selisih F1 latih dengan validasi, 15 untuk confusion matrix, 17 untuk learning curve, dan 19 untuk membandingkan sepuluh konfigurasi. Periksa pengaruh fitur dan threshold di sel 40 dan 44. Jika kamu mengubah rancangan, ulangi menu 5 sebelum pengujian.
5. **Pilih menu 6.** Nilai 2.152 komentar dari 10 video uji tanpa melihat prediksi. Kamu boleh berhenti dan melanjutkan dengan draf. Setelah selesai, simpan ke CSV seperti langkah 2.
6. **Pilih menu 7 lalu 8.** Menu 7 menyimpan laporan. Menu 8 menampilkan hasil. Pilih **Restart Kernel and Run All** di notebook. Gunakan sel **21** untuk hasil uji dan **46** untuk ringkasan presentasi.

Jika data latih baru memiliki satu kelas atau terlalu sedikit video untuk validasi, pilih **2** untuk menggabungkan jawaban lama, **3** untuk memilih daftar baru, lalu **4** dan **5**. Daftar pertama sengaja memuat dugaan positif dan kasus sulit. Daftar tambahan diambil secara acak. Tidak perlu menilai seluruh 8.465 komentar pengembangan untuk mulai melatih model.

Jika temanmu menilai di komputer lain, gunakan salinan proyek dengan pembagian data yang sama. Minta dia mengirimkan `review.csv` atau `test.csv` yang sudah selesai melalui jalur privat. Simpan cadangan sebelum mengganti berkas yang sesuai di `data/`. Jangan mengedit daftar yang sama di dua komputer sekaligus. Periksa sel 10 setelah menyalin hasil.

| Tujuan | Buka |
| --- | --- |
| Presentasi tugas besar | [pipeline.ipynb](pipeline.ipynb). Lihat bagian 4 untuk confusion matrix, bagian 5 untuk perbandingan metode, dan bagian 6 untuk demo. |
| Belajar per sel | [Panduan interaktif](docs/BELAJAR_PIPELINE.html). Setiap sel dilengkapi contoh penjelasan dan pertanyaan latihan. |
| Memeriksa eksperimen | Di [pipeline.ipynb](pipeline.ipynb), buka sel 33–36 untuk sebaran data dan fitur, 37–40 untuk training dan evaluasi, serta 41–46 untuk analisis kesalahan, threshold, dan kesimpulan. |
| Memeriksa data leakage | [Hasil audit](docs/TINJAUAN.md#data-leakage) serta [percobaan di sel 40](docs/BELAJAR_PIPELINE.html#sel-40) menjelaskan pemisahan video dan pengaruh dua fitur buatan. |
| Mencoba prediksi, scraping, dan pelabelan | [Mulai Demo.cmd](Mulai%20Demo.cmd) atau `python -B src/pratinjau.py` |
| Memberi label pada data asli | [Mulai Penilaian.cmd](Mulai%20Penilaian.cmd) atau menu 4 |
| Menjalankan seluruh proses | `python menu.py` |
| Latihan menjawab pertanyaan di kelas | [Panduan tugas besar](docs/PANDUAN_TUGAS_BESAR.md) dan [catatan perbaikan](docs/TINJAUAN.md) |

## Instalasi

Gunakan Python 3.12. Buka terminal di folder proyek, lalu jalankan `python -m pip install -r requirements.txt`.

CSV lokal, draf, model, dan berkas di folder hasil tidak masuk Git. Setelah clone, pulihkan data pribadi atau buat dataset baru. Demo lokal dan menu 9 memprioritaskan model manual. Aplikasi web di luar pratinjau lokal hanya memuat model manual. Scraping, pelabelan dan panduan tetap bisa dibuka sebelum ada model.

Notebook menghitung langsung dari CSV. Jika tidak ada model manual tersimpan, notebook dapat melatih model di memori setelah penilaian pengembangan selesai. Jika data latih berbeda dari versi model tersimpan, jalankan ulang menu 5. Jangan mengubah model berdasarkan hasil uji lalu memakai hasil dari video yang sama sebagai bukti pada data baru.

Versi yang digunakan untuk model tersimpan adalah scikit-learn 1.9.1, pandas 3.1.1, NumPy 2.5.4, SciPy 1.18.1, dan joblib 1.6.0.

## Demo di komputer sendiri

Jalankan **Mulai Demo.cmd**, lalu biarkan terminal terbuka. Tekan Ctrl+C di terminal untuk menghentikan demo.

- [Prediksi](http://127.0.0.1:8765/) menampilkan skor, kelas model, keputusan akhir, dan alasannya. Bandingkan contoh **Ajakan** dan **Larangan**.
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

Jalankan `python menu.py`. Dengan daftar yang tersedia, gunakan urutan **4 → 5 → validasi di notebook → 6 → 7 → 8**.

| Menu | Fungsi |
| --- | --- |
| 1 | Ambil komentar YouTube untuk dataset utama. Video uji dilewati. |
| 2 | Pisahkan video pada dataset baru dan gabungkan jawaban dari `review.csv`. Pembagian yang sudah ada dipertahankan. |
| 3 | Ambil sampel acak dari komentar pengembangan yang belum dinilai. |
| 4 | Buka daftar komentar pengembangan di browser. |
| 5 | Latih model dengan jawaban manual pengembangan saja dan simpan hasilnya. |
| 6 | Nilai komentar uji setelah model, aturan, dan ambang keputusan ditetapkan. |
| 7 | Hitung validasi silang. Jika penilaian uji sudah lengkap, buka hasil akhir dari model pilihan. |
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
| `artifacts/` | Folder ini dibuat saat training. Model manual, hasil_manual.csv dan fold_manual.csv disimpan secara lokal. |

## Cara membaca hasil

Hasil akhir baru tersedia setelah seluruh komentar uji dinilai, sedikitnya 20 komentar uji dan kedua kelas tersedia di data pengembangan serta uji. Notebook hanya menampilkan laporan akhir yang sudah dibuka melalui menu 7. Lihat [audit metode](docs/TINJAUAN.md).

Baris `cv_manual` merangkum validasi silang dengan label manusia. Kolom `f1` dihitung dari gabungan prediksi, `f1_mean` dari rata-rata fold yang tersedia dan `f1_std` dari simpangan bakunya. Baris `human_test` berisi hasil akhir pada video terpisah. Hasil yang belum tersedia tidak boleh dilaporkan sebagai nol.

## Membuat dataset baru

Gunakan salinan proyek tanpa data lama. Pilih video yang cukup beragam agar kedua kelas tersedia saat pelatihan. Skrip pengunduh menggunakan akses YouTube tidak resmi. Jalankan `--init-test` hanya sekali.

```powershell
python src/scrape.py --search "podcast indonesia" "lagu viral indonesia" --videos 10 --per-video 300
python src/label.py --init-test
python src/review.py 300
python src/anotasi.py
python src/label.py
python src/train.py
python src/nilai.py test
python src/evaluate.py
```

Setelah mengubah data atau model, jalankan ulang notebook dan sesuaikan kesimpulannya dengan hasil terbaru.
