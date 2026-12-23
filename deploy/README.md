# Pendeteksi Judol di VPS

Versi ini menyediakan demo publik di `/` dan halaman privat di `/label` untuk **satu teman**. Demo membaca model tersimpan. Formulir prediksi terpisah dari data pelabelan. Penilai melihat komentar tanpa skor. Draf dan jawaban disimpan di folder `data` milik VPS. Komputer pemilik tetap dipakai untuk training dan evaluasi.

## 1. Siapkan domain dan server

Pakai Linux dengan Docker Compose v2, OpenSSL dan akses SSH. Contoh berikut menggunakan `demo.contoh.id`, pengguna `nama` dan alamat SSH `alamat-vps`. Ganti ketiganya sesuai server sendiri. Gunakan subdomain khusus dan arahkan DNS ke IP VPS. Pastikan alamat IPv6 juga benar jika memasang record AAAA.

Konfigurasi bawaan memakai [Automatic HTTPS dari Caddy](https://caddyserver.com/docs/automatic-https) dengan port TCP 80 dan 443 yang dapat dijangkau dari internet. Jika Nginx, Traefik, atau aplikasi lain sudah memakai port tersebut, jangan hentikan layanan yang ada. Gunakan panduan proxy di bagian terakhir.

## 2. Kirim paket instalasi pertama

Di PowerShell pada folder proyek, jalankan perintah berikut. Paket yang sudah dibuat bisa langsung dikirim jika data dan model masih sama.

```powershell
python -B deploy/paket.py
scp deploy/paket-vps.tar.gz nama@alamat-vps:~/
ssh nama@alamat-vps
```

Arsip privat ini memuat model dan dua antrean penilaian. Jangan taruh di web root atau repositori publik. Hanya kirim jika data boleh diproses di VPS tersebut. Isi komentar bisa memuat informasi pribadi. Jangan mengirim kode akses, password SSH, atau isi CSV ke chat.

## 3. Jalankan di SSH

Gunakan folder baru agar data server yang sudah ada tetap aman. Periksa pemakaian port dahulu.

```sh
docker compose version
ss -ltn | grep -E ':(80|443) ' || true
```

Jika kedua port tersedia, jalankan instalasi pertama.

```sh
mkdir -m 700 ~/pendeteksi-judol &&
cd ~/pendeteksi-judol &&
tar -xzf ~/paket-vps.tar.gz &&
sh siapkan.sh demo.contoh.id
docker compose ps
docker compose logs --tail=40 aplikasi caddy
```

Skrip membuat `.env` dan `kode_penilai.txt` di server. Aplikasi membaca kode melalui [Docker Compose secrets](https://docs.docker.com/compose/how-tos/use-secrets/). Simpan file itu secara privat. Setiap restart aplikasi meminta penilai masuk lagi dan memulihkan draf dari disk.

## 4. Periksa sebelum membagikan tautan

- Buka `https://demo.contoh.id/`. Pilih contoh **Larangan** dan tekan **Periksa komentar**. Pada model awal, kelas model 1 berubah menjadi kelas akhir 0.
- Buka `https://demo.contoh.id/label` di jendela privat. Halaman harus meminta kode. Permintaan berikut tanpa login harus menghasilkan HTTP 401.

```sh
curl -s -o /dev/null -w '%{http_code}\n' https://demo.contoh.id/antrean
```

- Baca kode dengan `cat kode_penilai.txt` di SSH. Bagikan hanya tautan `/label` dan kode secara pribadi kepada penilai. Ia bisa menggunakan **Simpan draf & keluar**, masuk lagi dari perangkat lain, dan melanjutkan. Saat siap, pilih **Terapkan label ke CSV**. Jangan menyalin komentar yang sedang dinilai ke demo prediksi agar penilaian tetap mandiri.
- Jika kode perlu diganti, jalankan `openssl rand -hex 24 > kode_penilai.txt` lalu `docker compose restart aplikasi`. Penilai perlu masuk kembali dengan kode baru.

## 5. Ambil hasil ke komputer pemilik

Tunggu penilai menerapkan label ke CSV. Draf tidak ikut dalam CSV. Hindari dua orang mengubah antrean yang sama di laptop dan VPS. Jalankan di PowerShell dari folder proyek.

```powershell
scp nama@alamat-vps:~/pendeteksi-judol/data/review.csv data/review-vps.csv
python -B deploy/gabung.py review data/review-vps.csv
python -B deploy/gabung.py review data/review-vps.csv --terapkan
```

Perintah pertama Python memeriksa ID, teks, label, dan konflik. Perintah dengan `--terapkan` memasukkan jawaban baru. Pilih menu **2** lalu **5** di `python menu.py` untuk menggabungkan label pengembangan dan melatih ulang. Jika ingin memperbarui demo, unggah hanya model baru ke `~/pendeteksi-judol/artifacts/model.joblib` dan jalankan `docker compose up -d --build` dari folder server. Pastikan versi library model sesuai dengan `deploy/requirements.txt`.

## 6. Mulai penilaian uji setelah model dan aturan final

Pastikan penilai sudah keluar. Cadangkan folder `data` di VPS, termasuk draf. Di folder server, ubah `ANTREAN=review` menjadi `ANTREAN=test` di `.env`, lalu jalankan `docker compose up -d`. Akun yang sama kini membuka antrean uji. Penilai tidak bisa mengganti sendiri antrean lewat URL. Sesudah semua jawaban diterapkan, gunakan PowerShell.

```powershell
scp nama@alamat-vps:~/pendeteksi-judol/data/test.csv data/test-vps.csv
python -B deploy/gabung.py test data/test-vps.csv
python -B deploy/gabung.py test data/test-vps.csv --terapkan
```

Gunakan menu **7** untuk evaluasi. Data uji tetap terpisah dari pelatihan. Jangan mengekstrak ulang arsip awal di atas folder VPS yang aktif karena arsip membawa salinan CSV awal.

## Jika sudah memakai reverse proxy

Sebelum menjalankan `siapkan.sh`, hapus blok layanan `caddy` dari salinan `compose.yaml` di VPS dan tambahkan `ports: ["127.0.0.1:8080:8080"]` pada layanan `aplikasi`. Gunakan proxy yang sudah ada di host yang sama untuk meneruskan seluruh subdomain HTTPS ke `http://127.0.0.1:8080`. Teruskan header Host asli, pertahankan Origin, dan timpa X-Peer-IP dengan alamat pengunjung. Jangan membuka port 8080 ke internet. Sesuaikan pemeriksaan log menjadi `docker compose logs --tail=40 aplikasi`.
