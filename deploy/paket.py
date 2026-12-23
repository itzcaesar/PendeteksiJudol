"""Buat arsip privat untuk instalasi pertama di VPS, tanpa mengunggah data."""
from io import BytesIO
from pathlib import Path
import sys
import tarfile

FOLDER = Path(__file__).resolve().parent
PROYEK = FOLDER.parent
sys.path.insert(0, str(PROYEK / "src"))

from nilai import buka_antrean


def buat_paket():
    paket = FOLDER / "paket-vps.tar.gz"
    sementara = paket.with_suffix(".tmp")
    with tarfile.open(sementara, "w:gz") as arsip:
        for nama in ["review", "test"]:
            lembar, berkas = buka_antrean(nama)
            if berkas.with_suffix(".draf.json").exists():
                raise ValueError(f"Terapkan draf {nama} di browser sebelum membuat paket.")
            print(nama, len(lembar), "komentar")
            arsip.add(berkas, arcname="data/" + berkas.name)

        arsip.add(PROYEK / "artifacts/model.joblib", arcname="artifacts/model.joblib")
        for nama in ["anotasi.py", "anotasi.html", "data.py", "judol.py", "nilai.py",
                     "paths.py", "web.py", "demo.html", "masuk.html"]:
            arsip.add(PROYEK / "src" / nama, arcname="src/" + nama)

        for nama in ["Dockerfile", ".dockerignore", "compose.yaml", "Caddyfile",
                     "requirements.txt", "siapkan.sh"]:
            # Berkas shell Linux perlu akhir baris LF meski paket dibuat di Windows.
            isi = (FOLDER / nama).read_text(encoding="utf8").encode()
            info = tarfile.TarInfo(nama)
            info.size = len(isi)
            arsip.addfile(info, BytesIO(isi))
    sementara.replace(paket)
    print("Paket privat untuk instalasi baru tersimpan di", paket)


if __name__ == "__main__":
    buat_paket()
