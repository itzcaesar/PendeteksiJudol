"""Bersihkan teks dan pisahkan video pengembangan dari video uji."""
from pathlib import Path
import re
import unicodedata

import pandas as pd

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


def bersihkan_hasil(komentar_baru=()):
    """Gabungkan sesi scraping dalam satu CSV terpisah dari data penelitian."""
    berkas = DATA / "scraping.csv"
    tabel = [baca(berkas)] if berkas.exists() else []
    jumlah_lama = len(tabel[0]) if tabel else 0
    tabel.extend(komentar_baru)
    if not tabel or all(bagian.empty for bagian in tabel):
        raise ValueError("Belum ada komentar untuk dibersihkan.")
    gabungan = pd.concat(tabel, ignore_index=True)
    bersih = bersihkan_data(gabungan).drop_duplicates("kunci")
    DATA.mkdir(parents=True, exist_ok=True)
    sementara = berkas.with_suffix(".csv.tmp")
    bersih.to_csv(sementara, index=False, encoding="utf-8-sig")
    sementara.replace(berkas)
    print(f"{berkas.name} · {jumlah_lama} baris sebelumnya, {len(bersih)} komentar unik sekarang.")


if __name__ == "__main__":
    try:
        bersihkan_hasil()
    except (ValueError, OSError) as masalah:
        raise SystemExit(str(masalah))
