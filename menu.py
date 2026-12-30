"""Jalankan dengan python menu.py dari folder proyek."""
import csv
import json
from pathlib import Path
import shutil
import subprocess

PROYEK = Path(__file__).resolve().parent


def progres(nama):
    berkas = PROYEK / "data" / f"{nama}.csv"
    if not berkas.exists():
        return "CSV belum tersedia"
    with berkas.open(encoding="utf-8-sig", newline="") as csv_file:
        status = [baris["checked"] for baris in csv.DictReader(csv_file)]
    ringkasan = f"{status.count('1')}/{len(status)} tersimpan"
    draf = berkas.with_suffix(".draf.json")
    if draf.exists():
        isi = json.loads(draf.read_text(encoding="utf-8"))
        ringkasan += f" + {len(isi['jawaban'])} dalam draf, {len(isi['dilewati'])} dilewati"
    return ringkasan


def buka_notebook():
    editor = shutil.which("code")
    if editor:
        subprocess.run([editor, "pipeline.ipynb"], cwd=PROYEK, check=True)
    elif shutil.which("jupyter-lab"):
        subprocess.run(["jupyter-lab", "pipeline.ipynb"], cwd=PROYEK, check=True)
    else:
        print("Buka pipeline.ipynb di VS Code atau Jupyter.")
    print("Pilih Restart Kernel and Run All. Untuk memindai video, lihat sel 17.")


def scraping(pilihan):
    if pilihan == "4":
        from src.cleaning import bersihkan_hasil
        bersihkan_hasil()
        return

    from src.scraping import utama
    prompt = "Tautan YouTube" if pilihan == "2" else "Kata kunci"
    sumber = input(f"{prompt} (Enter untuk kembali) > ").strip()
    if not sumber:
        return
    opsi = ["--url", sumber] if pilihan == "2" else ["--cari", sumber]
    if pilihan == "3":
        opsi += ["--video", input("Jumlah video [1] > ").strip() or "1"]
    batas = input("Batas per video (Enter untuk semua komentar) > ").strip()
    if batas:
        opsi += ["--batas", batas]
    utama(opsi)


def menu():
    while True:
        try:
            print("\nPendeteksi Judol  /  Tugas Besar AI")
            print("─" * 48)
            print("  1  Buka notebook untuk presentasi dan prediksi")
            print("\n  Scraping terpisah dari data penelitian")
            print("  2  Ambil komentar dari tautan video")
            print("  3  Cari video dan ambil komentarnya")
            print("  4  Bersihkan ulang data/scraping.csv")
            print("\n  Labelling manual · draf tersimpan otomatis")
            print("  5  Tinjau sampel pengembangan (opsional)  ", progres("review"))
            print("  6  Data uji untuk teman                 ", progres("test"))
            print("\n  Q  Keluar")
            pilihan = input("\nPilih menu > ").strip().lower()
            if pilihan in ("q", "0"):
                return
            if pilihan == "1":
                buka_notebook()
            elif pilihan in ("2", "3", "4"):
                scraping(pilihan)
            elif pilihan in ("5", "6"):
                from labelling.labelling import buka
                buka("review" if pilihan == "5" else "test")
            else:
                print("Pilih 1 sampai 6 atau Q.")
        except SystemExit as masalah:
            if isinstance(masalah.code, str):
                print(masalah.code)
        except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as masalah:
            print("Proses terhenti.", masalah)
        except KeyboardInterrupt:
            print("\nProses dihentikan.")
        input("\nTekan Enter untuk kembali ke menu.")


if __name__ == "__main__":
    try:
        menu()
    except (EOFError, KeyboardInterrupt):
        print()
