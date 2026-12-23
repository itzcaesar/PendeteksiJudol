"""Halaman prediksi, sesi penilai, dan fitur khusus pratinjau lokal."""
from datetime import timedelta
import os
import secrets
from threading import Lock
from time import monotonic

from flask import Flask, jsonify, redirect, render_template, request, send_file, session
import joblib
from waitress import serve

import paths
from anotasi import Sesi
from judol import AMBANG, keputusan_akhir, format_skor
from nilai import baca_lembar


def buat_aplikasi(domain, kode, nama, *, pratinjau=False):
    if nama not in ("review", "test") or len(kode) < 24 or not kode.isascii():
        raise ValueError("Periksa pilihan data dan kode akses penilai.")
    host, _, port = domain.partition(":")
    if pratinjau and not (host == "127.0.0.1" and port.isdigit()):
        raise ValueError("Pratinjau hanya tersedia di komputer lokal.")

    asal = ("http://" if pratinjau else "https://") + domain
    app = Flask(__name__, static_folder=str(paths.WEB / "static"), template_folder=str(paths.WEB))
    app.config.update(
        SECRET_KEY=secrets.token_bytes(32), TRUSTED_HOSTS=[host],
        SESSION_COOKIE_SECURE=not pratinjau, SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_NAME="judol_latihan" if pratinjau else "judol_penilai",
        SESSION_COOKIE_SAMESITE="Strict", PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
        MAX_CONTENT_LENGTH=16_384,
    )
    berkas_model = paths.model_aktif()
    if berkas_model == paths.MODEL_AI and not pratinjau:
        berkas_model = None
    model = joblib.load(berkas_model) if berkas_model else None
    kunci = Lock()
    batas = {}

    def muat_antrean():
        antrean = Sesi(nama, pembaca=baca_lembar)
        if pratinjau:
            antrean.jenis = "Latihan"
        antrean.langkah = secrets.randbits(48)
        return antrean

    antrean = muat_antrean()

    @app.before_request
    def periksa():
        if request.method != "POST":
            return
        if request.headers.get("Origin") != asal:
            return jsonify(galat="Buka halaman pada domain aplikasi."), 403

        if request.path in ("/masuk", "/prediksi"):
            alamat = request.remote_addr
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
        respons.headers["Referrer-Policy"] = "same-origin"
        respons.headers["Content-Security-Policy"] = (
            "default-src 'none'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; img-src data:; "
            "connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
        )
        return respons

    @app.get("/")
    def demo():
        return render_template("demo.html", pratinjau=pratinjau,
                               ada_model=model is not None, model_ai=berkas_model == paths.MODEL_AI)

    if pratinjau:
        from dataset_demo import pasang_dataset
        pasang_dataset(app)

        @app.get("/belajar")
        def belajar():
            return send_file(paths.ROOT / "docs" / "BELAJAR_PIPELINE.html")

        @app.get("/pipeline.ipynb")
        def notebook():
            return send_file(paths.ROOT / "pipeline.ipynb", as_attachment=True)

    @app.post("/prediksi")
    def prediksi():
        if model is None:
            return jsonify(galat="Model belum dilatih dengan label manual."), 503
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
            return render_template("masuk.html", latihan=kode if pratinjau else None)
        return send_file(paths.WEB / "anotasi.html")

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
                return jsonify(galat="Daftar komentar berubah. Muat ulang halaman untuk melanjutkan."), 409
            except OSError:
                return jsonify(galat="Gagal menyimpan. Hubungi pemilik server."), 503

    return app


if __name__ == "__main__":
    aplikasi = buat_aplikasi(os.environ["DOMAIN"], os.environ["KODE_PENILAI"],
                             os.environ.get("ANTREAN", "review"))
    serve(aplikasi, host="127.0.0.1", port=8080, threads=4, max_request_body_size=16_384)
