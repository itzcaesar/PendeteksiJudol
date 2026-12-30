"""Cari video dan ambil komentar serta balasan publik YouTube."""
import argparse
from functools import partial
import re
from urllib.parse import parse_qs, urlparse, quote

import pandas as pd
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_RECENT

if __package__:
    from . import cleaning
else:
    import cleaning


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
    if not (cleaning.DATA / "comments.csv").exists():
        return set()
    daftar = pd.read_csv(cleaning.DATA / "comments.csv", usecols=["video_id", "split"], dtype=str)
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
            if not cid or cid in komentar or not isinstance(teks, str) or not cleaning.rapikan(teks):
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

    daftar = [ambil_id_video(url) for url in opsi.url]
    for kata in opsi.cari:
        daftar.extend(cari_video(kata, opsi.video))
    if opsi.cari and not daftar:
        raise ValueError("Tidak ada video yang ditemukan. Coba kata kunci lain.")

    komentar_baru = []
    dilarang = video_uji()
    for video in dict.fromkeys(daftar):
        if video in dilarang:
            print("Video uji dilewati.")
            continue
        komentar_baru.append(ambil_komentar(video, opsi.batas))
    cleaning.bersihkan_hasil(komentar_baru)


if __name__ == "__main__":
    try:
        utama()
    except (ValueError, OSError) as masalah:
        raise SystemExit(str(masalah))
