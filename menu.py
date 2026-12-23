"""Menu pengumpulan data, pelatihan, dan evaluasi model."""
import csv
import os
from pathlib import Path
import subprocess
import sys

PROYEK = Path(__file__).resolve().parent
KODE = PROYEK / "src"
sys.path.insert(0, str(KODE))

import paths


def jalankan(skrip, *argumen):
    perintah = [sys.executable, "-B", "-u", str(KODE / skrip), *argumen]
    hasil = subprocess.run(perintah, cwd=PROYEK, env={**os.environ, "PYTHONUTF8": "1"})
    if hasil.returncode != 0:
        print("Proses belum selesai. Periksa pesan di atas.")
    return hasil.returncode == 0


def setuju(pertanyaan):
    jawaban = input(f"{pertanyaan} [y/N] > ").strip().lower()
    return jawaban in ("y", "ya")


def minta_jumlah(pertanyaan, bawaan):
    while True:
        jawaban = input(f"{pertanyaan} [{bawaan}] > ").strip().lower()
        if jawaban == "q":
            return None
        if not jawaban:
            return bawaan
        if jawaban.isdecimal() and int(jawaban) > 0:
            return int(jawaban)
        print("Masukkan angka positif atau q untuk kembali.")


def scraping():
    sumber = input("1  Kata kunci     2  URL YouTube     q  Kembali\nSumber > ")
    if sumber not in ("1", "2"):
        return
    pertanyaan = "Kata kunci" if sumber == "1" else "URL video (pisahkan dengan spasi)"
    masukan = input(f"{pertanyaan} > ").strip()
    if not masukan or masukan.lower() == "q":
        return

    if sumber == "1":
        jumlah_video = minta_jumlah("Jumlah video", 5)
        if not jumlah_video:
            return
        opsi = ["--search", masukan, "--videos", str(jumlah_video)]
    else:
        opsi = ["--url", *masukan.split()]

    batas = minta_jumlah("Batas komentar per video", 300)
    if batas and setuju("Tambahkan komentar baru dari YouTube?"):
        if jalankan("scrape.py", *opsi, "--per-video", str(batas)):
            print("Gunakan menu 2 untuk memperbarui label.")


def perbarui_label():
    if not (paths.DATA / "comments.csv").exists():
        print("Ambil komentar lewat menu 1 dahulu.")
    elif (paths.DATA / "test.csv").exists():
        jalankan("label.py")
    elif setuju("Pisahkan beberapa video untuk pengujian?"):
        jalankan("label.py", "--init-test")


def pilih_komentar():
    jumlah = minta_jumlah("Berapa komentar yang ingin kamu nilai?", 300)
    if not jumlah:
        return
    if (paths.DATA / "review.csv").exists():
        print("Sudah ada daftar komentar. Pastikan hasil penilaian sudah digabung lewat menu 2.")
        if not setuju("Ganti daftar lama dengan pilihan baru?"):
            return
    print("Memilih secara acak dari komentar pengembangan yang belum dinilai…")
    jalankan("review.py", str(jumlah), "--force")


def tampilkan_metrik(baris):
    for metrik in ["precision", "recall", "f1"]:
        print(f"{metrik.capitalize():<12} {float(baris[metrik]):.2%}")
    print("\nConfusion matrix    Prediksi 0    Prediksi 1")
    print(f"Acuan 0             TN {baris['tn']:>7}    FP {baris['fp']:>7}")
    print(f"Acuan 1             FN {baris['fn']:>7}    TP {baris['tp']:>7}")


def tampilkan_hasil():
    laporan_ai = paths.HASIL_AI / "hasil.csv"
    if paths.model_aktif() == paths.MODEL_AI and laporan_ai.exists():
        print("\nValidasi silang sementara dengan label AI. Uji manual belum dilakukan.")
        with laporan_ai.open(encoding="utf-8-sig") as berkas:
            for baris in csv.DictReader(berkas):
                if baris["model"] in ("Aturan", "Model + aturan konteks"):
                    print(f"\n{baris['model']}")
                    tampilkan_metrik(baris)
        return
    if not paths.HASIL_MANUAL.exists():
        print("Belum ada laporan manual. Latih model lewat menu 5, lalu jalankan menu 7.")
        return
    from data import data_latih_manual, data_uji_manual
    from train import versi_latih, versi_rancangan
    try:
        versi = versi_latih(data_latih_manual())
        with paths.HASIL_MANUAL.open(encoding="utf-8-sig") as berkas:
            laporan = [b for b in csv.DictReader(berkas) if b["model"] == "Model + aturan konteks"]
        for baris in laporan:
            if baris["versi_latih"] != versi or baris.get("versi_rancangan") != versi_rancangan():
                print("Data atau rancangan berubah. Laporan sebelumnya tidak berlaku.")
                return
            uji = baris["eval"] == "human_test"
            if uji and baris["versi_uji"] != versi_latih(data_uji_manual()):
                print("Penilaian uji berubah. Jalankan ulang menu 7.")
                return
            print("\nUji akhir · label manual" if uji else "\nValidasi silang · label manual")
            tampilkan_metrik(baris)
        if not any(b["eval"] == "human_test" for b in laporan):
            print("Belum ada uji akhir. Selesaikan menu 6, lalu jalankan lagi menu 7.")
    except (ValueError, OSError, KeyError) as masalah:
        print("Laporan belum bisa ditampilkan.", masalah)


def demo():
    komentar = input("Komentar (Enter untuk enam contoh, q untuk kembali) > ").strip()
    if not komentar:
        jalankan("jelaskan.py")
    elif komentar.lower() != "q":
        skrip = "jelaskan.py" if setuju("Tampilkan kontribusi setiap fitur?") else "judol.py"
        jalankan(skrip, komentar)


def progres(nama_berkas):
    berkas = paths.DATA / nama_berkas
    if not berkas.exists():
        return "belum dibuat"
    with berkas.open(encoding="utf-8-sig", newline="") as sumber:
        status = [baris["checked"] for baris in csv.DictReader(sumber)]
    draf = " (ada draf)" if berkas.with_suffix(".draf.json").exists() else ""
    return f"{status.count('1')}/{len(status)}{draf}"


def menu():
    while True:
        print("\nPENDETEKSI JUDOL  |  Komentar YouTube")
        print(f"Label tersimpan   Pengembangan {progres('review.csv')}    Data uji {progres('test.csv')}")
        print("""
  Data dan pelabelan
  1  Ambil komentar dari YouTube
  2  Perbarui data dan gabungkan hasil penilaian
  3  Pilih komentar untuk dinilai
  4  Nilai komentar pengembangan di browser

  Pelatihan dan evaluasi
  5  Latih model hanya dengan label manual
  6  Nilai komentar uji di browser
  7  Hitung validasi silang dan uji akhir dengan label manual

  Presentasi
  8  Lihat metrik dan confusion matrix
  9  Coba prediksi komentar
  q  Keluar""")
        pilihan = input("\nPilih menu > ").strip().lower()
        if pilihan in ("q", "0"):
            break
        if pilihan == "1":
            scraping()
        elif pilihan == "2":
            perbarui_label()
        elif pilihan == "3":
            pilih_komentar()
        elif pilihan in ("4", "6"):
            from anotasi import buka
            if pilihan == "4" or setuju("Model dan aturan sudah final? Lanjut ke data uji?"):
                try:
                    buka("review" if pilihan == "4" else "test")
                except (ValueError, OSError, KeyError) as masalah:
                    print(f"Daftar komentar tidak bisa dibuka. {masalah}")
                except KeyboardInterrupt:
                    print("Sesi dihentikan.")
        elif pilihan == "5":
            if not paths.MODEL_MANUAL.exists() or setuju("Latih ulang dan ganti model manual?"):
                jalankan("train.py")
        elif pilihan == "7":
            print("Jika jawaban uji sudah lengkap, menu ini membuka hasil akhir untuk model dari menu 5.")
            if setuju("Hitung laporan untuk rancangan yang sudah ditetapkan?"):
                jalankan("evaluate.py")
        elif pilihan == "8":
            tampilkan_hasil()
        elif pilihan == "9":
            demo()
        else:
            print("Pilih nomor 1 sampai 9 atau ketik q untuk keluar.")
            continue
        input("\nTekan Enter untuk kembali ke menu.")


if __name__ == "__main__":
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print()
