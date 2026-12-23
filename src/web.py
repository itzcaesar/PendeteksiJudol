"""Demo publik dan satu akun penilai. Jalankan satu proses Waitress di belakang Caddy."""
from datetime import timedelta
import os
from pathlib import Path
import secrets
from threading import Lock
from time import monotonic

from flask import Flask, jsonify, redirect, request, send_file, session
import joblib
from waitress import serve

import paths
from anotasi import Sesi
from judol import AMBANG, keputusan_akhir, format_skor
from nilai import baca_lembar


def buat_aplikasi(domain, kode, nama):
    if nama not in ("review", "test") or len(kode) < 24 or not kode.isascii():
        raise ValueError("Periksa ANTREAN dan kode penilai di konfigurasi VPS.")

    app = Flask(__name__, static_folder=None)
    app.config.update(
        SECRET_KEY=secrets.token_bytes(32), TRUSTED_HOSTS=[domain],
        SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict", PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        MAX_CONTENT_LENGTH=16_384,
    )
    model = joblib.load(paths.MODEL)
    kunci = Lock()
    batas = {}
    folder = Path(__file__).parent

    def muat_antrean():
        # Paket hanya memuat antrean yang sudah dicocokkan dengan sumber di komputer pemilik.
        antrean = Sesi(nama, pembaca=baca_lembar)
        antrean.langkah = secrets.randbits(48)
        return antrean

    antrean = muat_antrean()

    @app.before_request
    def periksa():
        if request.method != "POST":
            return
        if request.headers.get("Origin") != "https://" + domain:
            return jsonify(galat="Buka halaman pada domain aplikasi."), 403

        # Caddy mengganti header ini dengan alamat pengunjung.
        if request.path in ("/masuk", "/prediksi"):
            alamat = request.headers.get("X-Peer-IP", request.remote_addr)
            menit = int(monotonic() // 60)
            kuota = 8 if request.path == "/masuk" else 45
            with kunci:
                if batas.get("menit") != menit:
                    batas.clear()
                    batas["menit"] = menit
                kunci_ip = (alamat, request.path)
                batas[kunci_ip] = batas.get(kunci_ip, 0) + 1
                if batas[kunci_ip] > kuota:
                    return jsonify(galat="Terlalu banyak permintaan. Coba lagi sebentar."), 429

    @app.after_request
    def lindungi(respons):
        respons.headers["Cache-Control"] = "no-store"
        respons.headers["X-Content-Type-Options"] = "nosniff"
        respons.headers["Referrer-Policy"] = "no-referrer"
        respons.headers["Content-Security-Policy"] = (
            "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
            "connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
        )
        return respons

    @app.get("/")
    def demo():
        return send_file(folder / "demo.html")

    @app.post("/prediksi")
    def prediksi():
        pesan = request.get_json(silent=True)
        teks = pesan.get("teks") if isinstance(pesan, dict) else None
        if not isinstance(teks, str) or not teks.strip() or len(teks) > 1500:
            return jsonify(galat="Masukkan komentar sepanjang 1–1.500 karakter."), 400
        skor = model.predict_proba([teks])[0, 1]
        akhir, alasan = keputusan_akhir(teks, skor)
        return jsonify(skor=format_skor(skor), model=int(skor >= AMBANG), akhir=akhir, alasan=alasan)

    @app.get("/label")
    def penilaian():
        if not session.get("penilai"):
            return send_file(folder / "masuk.html")
        return send_file(folder / "anotasi.html")

    @app.post("/masuk")
    def masuk():
        masukan = request.form.get("kode", "").encode()
        if not secrets.compare_digest(masukan, kode.encode()):
            return redirect("/label?gagal=1", code=303)
        session.clear()
        session.permanent = True
        session["penilai"] = True
        return redirect("/label", code=303)

    @app.get("/antrean")
    @app.post("/aksi")
    def nilai():
        nonlocal antrean
        if not session.get("penilai"):
            return jsonify(galat="Buka ulang /label dan masuk untuk melanjutkan draf."), 401
        with kunci:
            if request.method == "GET":
                return jsonify(antrean.tampilan())
            pesan = request.get_json(silent=True)
            if not isinstance(pesan, dict):
                return jsonify(galat="Permintaan tidak terbaca."), 400
            aksi = pesan.get("aksi")
            try:
                if aksi == "keluar":
                    session.clear()
                    return jsonify(selesai=True)
                antrean.lakukan(aksi, pesan.get("langkah"))
                if aksi == "terapkan":
                    antrean = muat_antrean()
                    session.clear()
                    return jsonify(selesai=True)
                return jsonify(antrean.tampilan())
            except ValueError:
                return jsonify(galat="Antrean berubah. Muat ulang halaman untuk melanjutkan."), 409
            except OSError:
                return jsonify(galat="Gagal menyimpan. Hubungi pemilik server."), 503

    return app


if __name__ == "__main__":
    kode = Path("/run/secrets/kode_penilai").read_text(encoding="utf8").strip()
    aplikasi = buat_aplikasi(os.environ["DOMAIN"], kode, os.environ["ANTREAN"])
    serve(aplikasi, host="0.0.0.0", port=8080, threads=4, max_request_body_size=16_384)
