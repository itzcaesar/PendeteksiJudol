"""Buka demo lokal dengan salinan komentar dan draf khusus latihan."""
import secrets
import shutil
import webbrowser
from threading import Timer

from waitress import serve

import paths
from web import buat_aplikasi


def utama():
    latihan = paths.DATA / "pratinjau"
    latihan.mkdir(exist_ok=True)
    salinan = latihan / "review.csv"
    if not salinan.exists():
        shutil.copyfile(paths.DATA / "review.csv", salinan)
    paths.DATA = latihan
    alamat = "127.0.0.1:8765"
    aplikasi = buat_aplikasi(alamat, secrets.token_urlsafe(32), "review", pratinjau=True)
    print(f"Demo lokal di http://{alamat}/ · Tekan Ctrl+C untuk berhenti.", flush=True)
    Timer(1, webbrowser.open, args=[f"http://{alamat}/"]).start()
    serve(aplikasi, host="127.0.0.1", port=8765, threads=4, max_request_body_size=16_384)


if __name__ == "__main__":
    utama()
