"""Pengambilan komentar YouTube, pembersihan, dan pemisahan data untuk pipeline.ipynb."""
import argparse
from functools import partial
from pathlib import Path
import re
import unicodedata
from urllib.parse import parse_qs, urlparse, quote

import pandas as pd
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_RECENT

DATA = Path(__file__).resolve().parents[1] / "data"


def rapikan(teks):
    # Buang karakter tak terlihat dari salinan teks. Pertahankan penghubung emoji (U+200D).
    return re.sub(r"[\u200b\u200e\u2060\ufeff]", "", teks).strip()


def normalisasi(teks):
    # Samakan bentuk huruf, rapatkan ejaan seperti P U L A U.
    teks = unicodedata.normalize("NFKC", rapikan(teks))
    return re.sub(r"(?<!\w)(?:\w ){2,}\w(?!\w)", lambda m: m[0].replace(" ", ""), teks)


def bersihkan(teks):
    return " ".join(normalisasi(teks).lower().split())


def baca(nama):
    return pd.read_csv(DATA / nama, dtype=str, keep_default_na=False)


def bersihkan_data(tabel):
    """Pertahankan teks asli. Pakai kunci yang dinormalisasi untuk membandingkan komentar."""
    tabel = tabel.assign(kunci=tabel.text.map(bersihkan))
    terisi = tabel.kunci.ne("") & tabel.cid.str.strip().ne("")
    return tabel[terisi].drop_duplicates("cid")


def siapkan_data():
    """Pertahankan pembagian video asli dan periksa ID uji tanpa membuka label uji."""
    mentah = baca("comments.csv")
    sumber = bersihkan_data(mentah)
    if set(sumber.split) != {"dev", "test"} or sumber.groupby("video_id").split.nunique().max() != 1:
        raise ValueError("Periksa pembagian video pengembangan dan uji.")
    uji = sumber[sumber.split == "test"].drop_duplicates("kunci")
    pengembangan = sumber[sumber.split == "dev"].drop_duplicates("kunci")
    pengembangan = pengembangan[~pengembangan.kunci.isin(uji.kunci)]
    id_uji = pd.read_csv(DATA / "test.csv", usecols=["cid"], dtype=str).cid
    if id_uji.duplicated().any() or set(uji.cid) != set(id_uji):
        raise ValueError("Daftar uji berubah.")
    return mentah, sumber, pengembangan, uji


def saring_kemiripan(calon, teks_uji):
    # Pemeriksaan duplikat menggunakan isi teks saja, tanpa label uji.
    def kunci(teks):
        bersih = bersihkan(teks)
        return re.sub(r"[\W_]+", " ", bersih).strip() or bersih

    def potongan(teks):
        return {teks[i:i+5] for i in range(len(teks) - 4)}

    terlihat = set(teks_uji.map(kunci))
    pembanding = [potongan(teks) for teks in terlihat if len(teks) >= 30]
    unik = []
    for i, teks in calon.text.map(kunci).items():
        if teks in terlihat:
            continue
        terlihat.add(teks)
        if len(teks) >= 30:
            baru = potongan(teks)
            if any(len(baru & lama) >= 0.90 * (len(baru) * len(lama)) ** 0.5 for lama in pembanding):
                continue
            pembanding.append(baru)
        unik.append(i)
    return calon.loc[unik].reset_index(drop=True)


def periksa_lembar(nama, referensi):
    lembar = baca(nama + ".csv")
    if lembar.empty or list(lembar) != ["cid", "text", "label", "checked"] or lembar.cid.duplicated().any():
        raise ValueError("Gunakan lembar manual asli tanpa kolom tambahan atau ID ganda.")
    if not lembar.text.eq(lembar.cid.map(referensi.set_index("cid").text)).all():
        raise ValueError("Ada ID atau teks yang berbeda dari sumber.")
    if not lembar.checked.isin(["0", "1"]).all():
        raise ValueError("Status labelling tidak valid.")
    lengkap = lembar.checked.eq("1").all() and not (DATA / f"{nama}.draf.json").exists()
    if lengkap and not lembar.label.isin(["0", "1"]).all():
        raise ValueError("Gunakan label 0 atau 1.")
    return lembar, lengkap


def data_latih(pengembangan, uji):
    """Gunakan satu sumber label. Draf tidak menggantikan jawaban final."""
    daftar, manual = periksa_lembar("review", pengembangan)
    if manual:
        jawaban = daftar[["cid", "label"]]
        acuan = "manual"
    else:
        ai = baca("labelling_ai.csv")
        if set(ai.cid) != set(daftar.cid) or not ai.sumber.eq("AI").all() or not ai.label_ai.isin(["0", "1"]).all():
            raise ValueError("Label AI tidak cocok dengan daftar pengembangan.")
        jawaban = ai[["cid", "label_ai"]].rename(columns={"label_ai": "label"})
        acuan = "AI sementara"
        print("Label AI yang masih meragukan dan tetap disertakan", ai.perlu_tinjau.eq("1").sum())

    data = pengembangan[["cid", "video_id", "text"]].merge(jawaban, on="cid", validate="one_to_one")
    data = saring_kemiripan(data, uji.text)
    data["label"] = data.label.astype(int)
    if len(data) < 500:
        raise ValueError(f"Hanya {len(data)} komentar unik berlabel. Lengkapi minimal 500 untuk tugas ini.")
    return data, acuan


def ambil_id_video(nilai):
    """Terima ID langsung, URL watch, youtu.be, Shorts, atau siaran langsung."""
    nilai = nilai.strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{11}", nilai):
        return nilai
    url = urlparse(nilai if "://" in nilai else "https://" + nilai)
    bagian = url.path.strip("/").split("/")
    host = url.hostname or ""
    video_id = ""
    if host in {"youtu.be", "www.youtu.be"}:
        video_id = bagian[0]
    elif host == "youtube.com" or host.endswith(".youtube.com"):
        if bagian[0] == "watch":
            video_id = parse_qs(url.query).get("v", [""])[0]
        elif len(bagian) >= 2 and bagian[0] in {"shorts", "live", "embed"}:
            video_id = bagian[1]
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValueError("Gunakan tautan video YouTube atau ID video.")
    return video_id


class Pengunduh(YoutubeCommentDownloader):
    # YouTube kadang mengirim halaman balasan yang sama dua kali.
    def __init__(self):
        super().__init__()
        self.halaman = set()
        self.session.request = partial(self.session.request, timeout=20)

    def ajax_request(self, endpoint, ytcfg):
        token = endpoint["continuationCommand"]["token"]
        if token in self.halaman:
            return {"actions": []}
        self.halaman.add(token)
        halaman = super().ajax_request(endpoint, ytcfg, retries=2, sleep=1, timeout=20)
        if not halaman:
            raise RuntimeError("Halaman komentar tidak terbaca.")
        return halaman


def video_uji():
    if not (DATA / "comments.csv").exists():
        return set()
    daftar = pd.read_csv(DATA / "comments.csv", usecols=["video_id", "split"], dtype=str)
    return set(daftar.loc[daftar.split == "test", "video_id"])


def ambil_komentar(tautan, batas=None):
    """Ambil tiap ID satu kali, termasuk balasan. Saat demo tidak ada batas jumlah."""
    video = ambil_id_video(tautan)
    if video in video_uji():
        raise ValueError("Video ini disisihkan untuk uji akhir. Pilih video lain.")

    pengunduh = Pengunduh()
    komentar = {}
    balasan = 0
    perkiraan = 0
    try:
        for item in pengunduh.get_comments(video, sort_by=SORT_BY_RECENT):
            cid, teks = item.get("cid"), item.get("text")
            if not cid or cid in komentar or not isinstance(teks, str) or not rapikan(teks):
                continue
            komentar[cid] = (video, cid, teks, bool(item.get("reply")))
            balasan += int(item.get("reply", False))
            jumlah = str(item.get("replies", ""))
            if not item.get("reply") and jumlah.isdecimal():
                perkiraan += int(jumlah)
            if batas and len(komentar) >= batas:
                break
            if len(komentar) % 100 == 0:
                print(f"{len(komentar)} komentar terkumpul…", end="\r")
    except Exception as masalah:
        print(f"Pengambilan terhenti ({type(masalah).__name__}). Hasil hanya mencakup bagian yang terkumpul.")
    finally:
        pengunduh.session.close()

    if not komentar:
        print("Tidak ada komentar yang bisa dibaca. Periksa tautan, koneksi dan izin komentar.")
    elif balasan < perkiraan and not (batas and len(komentar) >= batas):
        print("Sebagian balasan tidak tersedia.")
    return pd.DataFrame(komentar.values(), columns=["video_id", "cid", "text", "reply"])


def tautan_komentar(baris):
    return f"https://www.youtube.com/watch?v={baris.video_id}&lc={quote(baris.cid, safe='')}"


def cari_video(kata, jumlah):
    import yt_dlp
    opsi = {"quiet": True, "extract_flat": True, "socket_timeout": 10, "retries": 1}
    try:
        with yt_dlp.YoutubeDL(opsi) as pencari:
            hasil = pencari.extract_info(f"ytsearch{jumlah}:{kata}", download=False)
    except yt_dlp.utils.DownloadError as masalah:
        raise ValueError("Pencarian gagal. Cek koneksi atau coba tautan video.") from masalah
    return [video["id"] for video in hasil.get("entries", []) if video and video.get("id")]


def utama(argumen=None):
    parser = argparse.ArgumentParser(description="Ambil dan bersihkan komentar tanpa mengubah data penelitian.")
    parser.add_argument("--url", nargs="+", default=[], help="Tautan atau ID video YouTube")
    parser.add_argument("--cari", "--search", nargs="+", default=[], help="Kata kunci pencarian")
    parser.add_argument("--video", "--videos", type=int, default=1, help="Jumlah video per pencarian")
    parser.add_argument("--batas", "--per-video", type=int, help="Maksimum komentar per video")
    parser.add_argument("--bersihkan", action="store_true", help="Bersihkan ulang hasil scraping lokal")
    opsi = parser.parse_args(argumen)
    if not (opsi.url or opsi.cari or opsi.bersihkan):
        parser.error("Pilih --url, --cari atau --bersihkan.")
    if opsi.video < 1 or (opsi.batas is not None and opsi.batas < 1):
        parser.error("Jumlah video dan batas komentar harus positif.")

    berkas = DATA / "scraping.csv"
    daftar = [ambil_id_video(url) for url in opsi.url]
    for kata in opsi.cari:
        daftar.extend(cari_video(kata, opsi.video))
    if opsi.cari and not daftar:
        raise ValueError("Tidak ada video yang ditemukan. Coba kata kunci lain.")

    # Gabungkan hasil berulang berdasarkan ID, tanpa menggabungkannya ke data latih.
    tabel = [baca(berkas)] if berkas.exists() else []
    jumlah_lama = len(tabel[0]) if tabel else 0
    dilarang = video_uji()
    for video in dict.fromkeys(daftar):
        if video in dilarang:
            print("Video uji dilewati.")
            continue
        tabel.append(ambil_komentar(video, opsi.batas))
    if not tabel or all(bagian.empty for bagian in tabel):
        raise SystemExit("Belum ada komentar untuk dibersihkan.")
    gabungan = pd.concat(tabel, ignore_index=True)
    bersih = bersihkan_data(gabungan).drop_duplicates("kunci")
    DATA.mkdir(parents=True, exist_ok=True)
    sementara = berkas.with_suffix(".csv.tmp")
    bersih.to_csv(sementara, index=False, encoding="utf-8-sig")
    sementara.replace(berkas)
    print(f"{berkas.name} · {jumlah_lama} baris sebelumnya, {len(bersih)} komentar unik sekarang.")


if __name__ == "__main__":
    try:
        utama()
    except (ValueError, OSError) as masalah:
        raise SystemExit(str(masalah))
