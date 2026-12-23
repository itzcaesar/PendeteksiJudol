"""Ambil komentar terbaru dari pencarian atau tautan YouTube. Tambahkan hanya ID baru."""
import argparse
import csv
import itertools
import re
from urllib.parse import parse_qs, urlparse

import yt_dlp
from youtube_comment_downloader import YoutubeCommentDownloader, SORT_BY_RECENT

import paths

KOLOM = ["video_id", "cid", "author", "text", "votes", "reply", "time"]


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


def cari_video(pencarian, jumlah):
    opsi = {"quiet": True, "extract_flat": True, "socket_timeout": 10, "retries": 1}
    with yt_dlp.YoutubeDL(opsi) as pencari:
        hasil = pencari.extract_info(f"ytsearch{jumlah}:{pencarian}", download=False)
    return [video["id"] for video in hasil.get("entries", []) if video and video.get("id")]


def baca_id(nama_berkas, kolom, *, hanya_uji=False):
    berkas = paths.DATA / nama_berkas
    if not berkas.exists():
        return set()
    with berkas.open(encoding="utf-8-sig", newline="") as sumber:
        return {baris[kolom] for baris in csv.DictReader(sumber)
                if not hanya_uji or baris.get("split") == "test"}


def komentar_video(pengunduh, video_id, batas):
    """Baca paling banyak sejumlah komentar terbaru dari satu video."""
    url = f"https://www.youtube.com/watch?v={video_id}"
    komentar = pengunduh.get_comments_from_url(url, sort_by=SORT_BY_RECENT)
    for item in itertools.islice(komentar, batas):
        baris = {kolom: item.get(kolom, "") for kolom in KOLOM}
        baris["video_id"] = video_id
        yield baris


def ambil_komentar(daftar_video, batas_komentar):
    paths.DATA.mkdir(exist_ok=True)
    berkas = paths.DATA / "comments.csv"
    id_tersimpan = baca_id("comments.csv", "cid")
    video_uji = baca_id("labeled.csv", "video_id", hanya_uji=True)
    pengunduh = YoutubeCommentDownloader()
    total = 0
    with berkas.open("a", newline="", encoding="utf-8") as tujuan:
        penulis = csv.DictWriter(tujuan, KOLOM)
        if tujuan.tell() == 0:
            penulis.writeheader()
        for video_id in dict.fromkeys(daftar_video):
            if video_id in video_uji:
                print(f"Lewati {video_id} karena termasuk video uji.")
                continue
            tambahan = 0
            try:
                for baris in komentar_video(pengunduh, video_id, batas_komentar):
                    if not baris["cid"] or baris["cid"] in id_tersimpan:
                        continue
                    penulis.writerow(baris)
                    id_tersimpan.add(baris["cid"])
                    tambahan += 1
            except Exception as galat:
                print(f"Pengambilan {video_id} terhenti. {galat}")
            total += tambahan
            print(f"{video_id}  +{tambahan}", flush=True)
    print(f"{total} komentar baru di data/comments.csv.")


def utama():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--search", nargs="+", default=[], help="Kata kunci pencarian")
    parser.add_argument("--url", nargs="+", default=[], help="Tautan atau ID video")
    parser.add_argument("--videos", type=int, default=10, help="Jumlah video per pencarian")
    parser.add_argument("--per-video", type=int, default=300, help="Batas komentar per video")
    opsi = parser.parse_args()
    if not opsi.url and not opsi.search:
        parser.error("Masukkan --url atau --search.")
    if min(opsi.videos, opsi.per_video) < 1:
        parser.error("Jumlah video dan komentar harus positif.")

    daftar_video = [ambil_id_video(url) for url in opsi.url]
    for pencarian in opsi.search:
        daftar_video.extend(cari_video(pencarian, opsi.videos))
    ambil_komentar(daftar_video, opsi.per_video)


if __name__ == "__main__":
    utama()
