# Deteksi promosi judi online di komentar YouTube

| Keperluan | Buka |
| --- | --- |
| Presentasi, training, evaluasi dan pemindaian video | [pipeline.ipynb](pipeline.ipynb) |
| Memberi label atau melanjutkan draf | [Mulai Penilaian.cmd](Mulai%20Penilaian.cmd) |

## Menjalankan notebook

Gunakan Python 3.12. Di terminal folder proyek, jalankan `python -m pip install -r requirements.txt` satu kali. Buka notebook di VS Code dengan ekstensi Jupyter, pilih kernel Python yang sama, lalu pilih **Restart Kernel and Run All**. Model dilatih di memori setiap kali notebook dijalankan dari awal.

Data lokal tidak diunggah ke Git. Notebook membaca `comments.csv` dan `labeled.csv` untuk sumber dan pembagian video, `review.csv` untuk penilaian pengembangan, serta `test.csv` untuk uji akhir. Selama penilaian belum lengkap, notebook memerlukan `penilaian_ai.csv`. Simpan berkas tersebut di folder `data/`.

## Urutan presentasi

1. **Bagian 1–2** menjelaskan sumber komentar, pembagian video dan siapa yang memberi label.
2. **Bagian 3–4** menunjukkan contoh sembilan fitur, TF-IDF, Logistic Regression dan cara mencegah data leakage.
3. **Bagian 5** membandingkan metode. Jelaskan berapa promosi yang ditemukan, salah ditandai dan terlewat. Sebutkan keterbatasan sampel serta sumber label.
4. **Bagian 6** menunjukkan perbedaan antara ajakan dan peringatan tanpa membutuhkan internet.
5. **Bagian 7** memindai video. Isi `TAUTAN` dengan URL YouTube di sel kode terakhir dan tekan **Shift + Enter**. Pemindaian memerlukan internet. Jumlah komentar yang ditandai saat demo bukan ukuran akurasi.

## Memberi label

1. Klik dua kali **Mulai Penilaian.cmd**. Pilih **1** untuk pengembangan atau **2** untuk uji. Biarkan terminal terbuka. Hanya alat penilaian yang memakai browser lokal.
2. Tekan **1** untuk promosi, **0** untuk bukan promosi, **S** untuk melewati, dan **Ctrl + Z** untuk mengurungkan. Setiap pilihan otomatis tersimpan sebagai draf. Untuk istirahat, pilih **Simpan draf & keluar**.
3. Setelah selesai, tinjau komentar yang dilewati dan pilih **Simpan label ke CSV**. Jalankan ulang notebook dari awal. Pastikan bagian 2 menunjukkan label manual.
4. Setelah model ditetapkan dan semua komentar uji dinilai secara mandiri, ubah `UJI_AKHIR` di bagian 6 menjadi `True`. Jangan menyetel model berdasarkan hasil uji tersebut.

Jika temanmu menilai di komputer lain, cukup berikan folder `penilaian/`, berkas `Mulai Penilaian.cmd` dan satu lembar yang akan dinilai di `data/`. Alat ini memerlukan Python dan pandas. Minta temanmu mengirim kembali CSV yang sudah selesai. Jangan mengerjakan lembar yang sama di dua komputer sekaligus.
