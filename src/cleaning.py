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


def tanpa_akun(teks):
    """Hilangkan sapaan @akun agar model tidak menghafal nama pengguna."""
    return re.sub(r"(?<!\w)@[\w.-]+", " ", rapikan(teks)).strip()


def saring_penulis(pengembangan, uji):
    # Simpan penulis hanya pada video pertama dan dahulukan bagian uji.
    akun = pengembangan.author.map(bersihkan)
    akun_uji = set(uji.author.map(bersihkan))
    pertama = pengembangan.groupby(akun).video_id.transform("first")
    simpan = akun.ne("") & ~akun.isin(akun_uji) & pengembangan.video_id.eq(pertama)
    return pengembangan.loc[simpan].copy()


def saring_kemiripan(calon, teks_uji):
    """Keluarkan salinan yang mirip dengan uji atau komentar latih sebelumnya."""
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    def kunci(teks):
        bersih = bersihkan(tanpa_akun(teks))
        return re.sub(r"[\W_]+", "", bersih)

    # Letakkan uji lebih dulu agar salinan pengembangan yang disisihkan.
    semua = pd.concat([teks_uji, calon.text], ignore_index=True).map(kunci)
    simpan = semua.str.contains(r"[^\W\d_]", regex=True) & ~semua.duplicated()
    panjang = semua[simpan & semua.str.len().ge(24)]
    if not panjang.empty:
        # Vektor biner ini hanya untuk deteksi duplikat, terpisah dari TF-IDF model.
        potongan = CountVectorizer(analyzer="char", ngram_range=(5, 5), binary=True)
        matriks = potongan.fit_transform(panjang)
        for awal in range(0, len(panjang), 256):
            skor = cosine_similarity(matriks[awal:awal + 256], matriks)
            for i, baris in enumerate(skor, start=awal):
                indeks = panjang.index[i]
                if indeks < len(teks_uji):
                    continue
                mirip = panjang.index[:i][baris[:i] >= 0.90 - 1e-12]
                if len(mirip) and simpan.loc[mirip].any():
                    simpan.at[indeks] = False
    return calon.loc[simpan.iloc[len(teks_uji):].to_numpy()].reset_index(drop=True)


KATA_KUNCI = {
    "gacor", "maxwin", "slot", "ngeslot", "depo", "deposit", "wd", "withdraw", "jp",
    "jackpot", "scatter", "rtp", "zeus", "olympus", "mahjong", "situs",
    "cuan", "bonus", "receh", "petir", "spin", "bandar", "togel", "toto",
}
LEET = str.maketrans("4013$5", "aoiess")
# Huruf dan angka bisa dipertukarkan untuk menyamarkan akhiran.
POLA_MEREK = re.compile(
    r"\b(?=[a-z0-9]*[a-z])[a-z0-9]{3,}"
    r"(?:w[i1]n|4d|bet|t[o0]t[o0]|sl[o0]t|gac[o0]r|h[o0]k[i1]|\djp|togel|sgp|88|77|99|777)\b"
)
KAPITAL_KECIL = str.maketrans("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡʏᴢ", "abcdefghijklmnoprstuvwyz")
KOTAK = str.maketrans({0x1F170 + i: huruf for i, huruf in enumerate("abcdefghijklmnopqrstuvwxyz")})


def jejak_merek(teks):
    asli = normalisasi(tanpa_akun(teks))
    kecil = asli.lower().translate(KAPITAL_KECIL).translate(KOTAK)
    rapat = re.sub(r"\b(?:[a-z0-9]{1,3} ){2,}[a-z0-9]+\b", lambda m: m[0].replace(" ", ""), kecil)
    nama = POLA_MEREK.findall(kecil) + POLA_MEREK.findall(rapat)
    nama += re.findall(r"\b[A-Z]{4,}(?:GG|JP)\b", asli)
    return {kata.lower().translate(LEET) for kata in nama if kata not in KATA_KUNCI}


def saring_merek(calon, teks_uji):
    """Sisihkan komentar pengembangan yang berbagi pola nama dengan komentar uji."""
    jejak = jejak_kampanye(pd.concat([calon.text, teks_uji], ignore_index=True))
    merek_uji = set(jejak.iloc[len(calon):].explode().dropna())
    aman = jejak.iloc[:len(calon)].map(merek_uji.isdisjoint)
    return calon.loc[aman.to_numpy()].reset_index(drop=True)


def kunci_kampanye(teks):
    """Seragamkan huruf hias, spasi, tanda baca dan beberapa huruf yang mirip."""
    variasi = str.maketrans("аеіорсхуя", "aeiopcxyr")
    teks = normalisasi(tanpa_akun(teks)).lower()
    teks = teks.translate(KAPITAL_KECIL).translate(KOTAK).translate(variasi).translate(LEET)
    return re.sub(r"[^a-z0-9]", "", teks).replace("wln", "win")


# Pengenalan pola tambahan tidak memakai daftar nama dari label.
POLA_NAMA = re.compile(
    r"\b[a-z]{3,}(?:[._-]?\d{2,3}|[ ._-]?(?:4d|77|88|99|777|888)|fourd|toto|hoki|togel|slot|sgp|win)\b",
    re.IGNORECASE | re.ASCII,
)


def nama_di_teks(teks):
    """Kembalikan bentuk nama dalam teks, termasuk yang disela tanda gabung Unicode."""
    bersih = re.sub(r"[\u0300-\u036f]", "", normalisasi(tanpa_akun(teks)))
    bersih = bersih.translate(KAPITAL_KECIL).translate(KOTAK)
    return [nama for nama in POLA_NAMA.findall(bersih) if nama.lower() not in KATA_KUNCI]


def jejak_lengkap(teks):
    # Gunakan representasi yang sama pada pembersihan dan pembagian fold.
    nama = {kunci_kampanye(s) for s in nama_di_teks(teks)}
    # Bedakan pengecekan kebocoran dari fitur. Samakan kapitalisasi dan angka sisipan.
    kata = normalisasi(tanpa_akun(teks)).lower()
    pola = r"\b(?:[a-z]{4,}(?<![ng])gg|[a-z]{3,}\d{1,3}jp|[a-z]{2,}\d[a-z]{2,}\d{2,3}|[a-z]{3,}cash)\b"
    nama.update(kunci_kampanye(s) for s in re.findall(pola, kata))
    nama.update(re.findall(r"\b\w*[\u13a0-\u13ff\uab70-\uabbf]\w*\b", kata))
    return jejak_merek(teks) | nama


def jejak_kampanye(teks):
    """Cari kemunculan ulang pola nama, termasuk yang menempel pada kata lain."""
    jejak = teks.map(jejak_lengkap)
    nama = {s for s in jejak.explode().dropna() if len(s) >= 6 and re.search(r"(?:win|hoki|togel|toto|sgp|[0-9])$", s)}
    if not nama:
        return jejak
    kunci = teks.map(kunci_kampanye)
    tambahan = kunci.map(lambda t: {pola for pola in nama if pola in t})
    return pd.Series([a | b for a, b in zip(jejak, tambahan)], index=teks.index)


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
