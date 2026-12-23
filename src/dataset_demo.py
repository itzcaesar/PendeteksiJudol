"""Percobaan scraping lokal. CSV proyek hanya dibaca, hasil demo disimpan terpisah."""
from collections import Counter
import csv
from io import StringIO
import json
import subprocess
import sys
from threading import Lock

import paths
from judol import clean, label_aturan

KOLOM = ["video_id", "cid", "text"]
SUMBER = paths.ROOT / "data"


def contoh():
    teks = ["Lagunya enak banget", "Lagunya enak banget", "LAGUNYA   enak banget",
            " ", "Jangan coba judi di PULAUWIN", "main di pulau777 auto maxwin",
            "𝘿𝙊𝙍𝘼𝟳𝟳 bikin hari ini cerah", "HP ini gacor banget"]
    return [dict(video_id="contoh", cid=str(i), text=t) for i, t in enumerate(teks)]


def baca_baris(berkas):
    with berkas.open(encoding="utf-8-sig", newline="") as sumber:
        return list(csv.DictReader(sumber))


def ringkas(baris):
    """Satu contoh per teks setara. Teks asli tetap tersedia untuk fitur buatan."""
    from data import kunci_teks
    terlihat = set()
    unik = []
    for item in baris:
        asli = item["text"]
        kunci = kunci_teks(asli)
        if not kunci or kunci in terlihat:
            continue
        terlihat.add(kunci)
        unik.append({**item, "clean": clean(asli), "auto_label": label_aturan(asli)})
    terisi = [b["text"] for b in baris if b["text"].strip()]
    return {
        "video": len({b["video_id"] for b in baris}), "mentah": len(baris),
        "kosong": len(baris) - len(terisi), "sama": len(terisi) - len(set(terisi)),
        "setara": len(set(terisi)) - len(unik), "unik": len(unik),
        "positif": sum(b["auto_label"] for b in unik), "baris": unik,
    }


def statistik_proyek():
    # Mengikuti perhitungan sel 4. Hanya angka agregat dikirim ke browser.
    from data import baca_csv, pisahkan_data
    mentah = baca_csv(SUMBER / "comments.csv")
    berlabel = baca_csv(SUMBER / "labeled.csv")
    latih, uji = pisahkan_data(berlabel)
    return dict(video=int(mentah.video_id.nunique()), awal=len(mentah), terisi=len(berlabel),
                berbeda=int(berlabel.text.nunique()), unik=len(latih) + len(uji),
                pengembangan=len(latih), uji=len(uji), video_uji=int(uji.video_id.nunique()),
                video_latih=int(latih.video_id.nunique()))


def ambil_dari_youtube(opsi):
    from scrape import YoutubeCommentDownloader, ambil_id_video, cari_video, komentar_video
    video_uji = {b["video_id"] for b in baca_baris(SUMBER / "labeled.csv") if b["split"] == "test"}
    if opsi["jenis"] == "url":
        daftar = [ambil_id_video(opsi["sumber"])]
    else:
        daftar = cari_video(opsi["sumber"], opsi["video"])
    pengunduh = YoutubeCommentDownloader()
    baris, catatan = [], []
    if not daftar:
        catatan.append("Pencarian tidak menemukan video. Coba kata kunci lain.")
    for video in dict.fromkeys(daftar):
        if video in video_uji:
            catatan.append(f"{video} dilewati karena termasuk video uji.")
            continue
        jumlah_awal = len(baris)
        try:
            for item in komentar_video(pengunduh, ambil_id_video(video), opsi["batas"]):
                if item["cid"] and isinstance(item["text"], str):
                    baris.append({k: item[k] for k in KOLOM})
        except Exception:
            catatan.append(f"Pengambilan {video} terhenti. Periksa koneksi dan akses YouTube.")
            continue
        if len(baris) == jumlah_awal:
            catatan.append(f"Tidak ada komentar yang bisa dibaca dari video {video}. Coba video lain.")
    return dict(baris=baris, catatan=catatan)


def periksa(opsi):
    from scrape import ambil_id_video
    if not isinstance(opsi, dict) or opsi.get("jenis") not in ("url", "kata"):
        raise ValueError("Pilih tautan atau kata kunci.")
    sumber = opsi.get("sumber")
    if not isinstance(sumber, str) or not sumber.strip() or len(sumber) > 500:
        raise ValueError("Isi sumber video dengan 1–500 karakter.")
    if opsi["jenis"] == "url":
        opsi["sumber"] = ambil_id_video(sumber)
    for nama, maksimum in [("video", 3), ("batas", 100)]:
        if type(opsi.get(nama)) is not int or not 1 <= opsi[nama] <= maksimum:
            raise ValueError("Pilih 1–3 video dan 1–100 komentar per video.")


def unduh_csv(baris, mentah):
    from flask import Response
    kolom = KOLOM if mentah else KOLOM + ["clean", "auto_label"]
    isi = StringIO(newline="")
    penulis = csv.DictWriter(isi, kolom)
    penulis.writeheader()
    for b in baris:
        # Hindari interpretasi teks komentar sebagai rumus ketika dibuka di spreadsheet.
        aman = {k: "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@"))
                else v for k, v in b.items()}
        penulis.writerow(aman)
    nama = "mentah" if mentah else "unik"
    return Response(isi.getvalue().encode("utf-8-sig"), mimetype="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="komentar-{nama}.csv"'})


def pasang_dataset(app):
    from flask import jsonify, request, render_template
    berkas = paths.DATA / "scraping" / "comments.csv"
    kunci = Lock()

    def tersimpan():
        return baca_baris(berkas) if berkas.exists() else []

    def tampilan(baris):
        hasil = ringkas(baris)
        hasil["baris"] = hasil["baris"][-50:]
        return hasil

    @app.get("/dataset")
    def halaman():
        return render_template("dataset.html", pratinjau=True)

    @app.get("/dataset/proyek")
    def proyek():
        return jsonify(statistik_proyek())

    @app.get("/dataset/video-contoh")
    def video_contoh():
        daftar = baca_baris(SUMBER / "labeled.csv")
        jumlah = Counter(b["video_id"] for b in daftar if b["split"] == "dev")
        if not jumlah:
            return jsonify(galat="Belum ada video pengembangan untuk contoh."), 404
        return jsonify(video=jumlah.most_common(1)[0][0])

    @app.get("/dataset/hasil/<sumber>")
    def hasil(sumber):
        if sumber not in ("contoh", "tersimpan"):
            return jsonify(galat="Sumber tidak tersedia."), 404
        baris = contoh() if sumber == "contoh" else tersimpan()
        jenis = request.args.get("csv")
        if jenis in ("mentah", "unik"):
            return unduh_csv(baris if jenis == "mentah" else ringkas(baris)["baris"], jenis == "mentah")
        return jsonify(tampilan(baris))

    @app.post("/dataset/ambil")
    def ambil():
        opsi = request.get_json(silent=True)
        try:
            periksa(opsi)
        except ValueError as masalah:
            return jsonify(galat=str(masalah)), 400
        if not kunci.acquire(blocking=False):
            return jsonify(galat="Ada pengambilan yang masih berjalan. Tunggu sebentar."), 409
        try:
            # Batas waktu juga berlaku jika pustaka YouTube menunggu respons terlalu lama.
            proses = subprocess.run([sys.executable, "-B", __file__], input=json.dumps(opsi),
                                    capture_output=True, encoding="utf-8", errors="replace",
                                    timeout=45, check=True)
            hasil = json.loads(proses.stdout)
            lama = tersimpan()
            id_lama = {b["cid"] for b in lama}
            baru = []
            for b in hasil["baris"]:
                if b["cid"] not in id_lama:
                    baru.append(b)
                    id_lama.add(b["cid"])
            if baru:
                berkas.parent.mkdir(parents=True, exist_ok=True)
                sementara = berkas.with_suffix(".tmp")
                with sementara.open("w", encoding="utf-8-sig", newline="") as tujuan:
                    penulis = csv.DictWriter(tujuan, KOLOM)
                    penulis.writeheader()
                    penulis.writerows(lama + baru)
                sementara.replace(berkas)
            return jsonify(
                tambahan=len(baru), diterima=len(hasil["baris"]), catatan=hasil["catatan"],
                hasil=tampilan(lama + baru))
        except subprocess.TimeoutExpired:
            return jsonify(galat="YouTube belum merespons dalam 45 detik. Coba satu video atau contoh offline."), 504
        except (subprocess.CalledProcessError, json.JSONDecodeError):
            return jsonify(galat="Gagal mengambil komentar. Cek koneksi, coba tautan lain atau gunakan contoh offline."), 502
        except OSError:
            return jsonify(galat="Periksa izin folder latihan dan tutup CSV yang sedang terbuka."), 500
        finally:
            kunci.release()


if __name__ == "__main__":
    print(json.dumps(ambil_dari_youtube(json.load(sys.stdin))))
