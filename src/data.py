"""Baca data, periksa anotasi, dan pisahkan video latih dari video uji."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

import paths
from judol import clean


class BelumSiap(ValueError):
    """Penilaian belum selesai atau data belum cukup untuk tahap berikutnya."""


def baca_csv(berkas):
    # ID dan teks seperti "NA" harus tetap terbaca sebagai tulisan.
    return pd.read_csv(paths.DATA / berkas, dtype={"cid": str, "video_id": str, "text": str},
                       keep_default_na=False)


def periksa_label(data):
    """Abaikan tebakan lama di kolom label pada setiap baris yang belum dinilai."""
    if data.cid.duplicated().any() or data.cid.eq("").any():
        raise ValueError("ID komentar kosong atau ganda.")

    for kolom in ("checked", "label", "auto_label"):
        if kolom == "auto_label" and kolom not in data:
            continue
        jawaban_manual = kolom == "label"
        nilai = data.loc[data.checked == 1, kolom] if jawaban_manual else data[kolom]
        angka = pd.to_numeric(nilai, errors="coerce")
        if not angka.isin([0, 1]).all():
            raise ValueError(f"Kolom {kolom} wajib berisi 0 atau 1 pada baris yang dinilai.")
        data[kolom] = angka.astype("Int64" if jawaban_manual else int)


def kunci_teks(teks):
    """Samakan kapital, huruf hias dan jarak untuk membandingkan isi komentar."""
    return " ".join(clean(teks).split())


def teks_unik(data):
    komentar = data.assign(kunci=data.text.map(kunci_teks))
    diperiksa = komentar[komentar.checked == 1]
    jumlah_label = diperiksa.groupby("kunci").label.nunique()
    konflik = jumlah_label[jumlah_label > 1].index
    if len(konflik):
        daftar_id = diperiksa.loc[diperiksa.kunci.isin(konflik), "cid"]
        raise ValueError("Konflik label manual untuk teks setara pada ID " + ", ".join(daftar_id))

    # Urutan stabil membuat koreksi manusia didahulukan tanpa mengacak teks lainnya.
    urutan = komentar.sort_values("checked", ascending=False, kind="stable")
    return urutan.drop_duplicates("kunci").drop(columns="kunci").reset_index(drop=True)


def pisahkan_data(data):
    """Kembalikan data pengembangan dan uji yang bebas duplikat lintas kelompok."""
    periksa_label(data)
    if not data.split.isin(["dev", "test"]).all() or data.video_id.eq("").any():
        raise ValueError("Periksa kolom split dan video_id.")
    if (data.groupby("video_id").split.nunique() > 1).any():
        raise ValueError("Satu video muncul di dua bagian.")

    data_uji = data[data.split == "test"]
    pengembangan = data[data.split == "dev"]
    if data_uji.checked.any():
        raise ValueError("Isi penilaian data uji hanya di test.csv.")

    # Teks yang sama pada dua video berbeda tetap disimpan di bagian uji saja.
    duplikat = pengembangan.text.map(kunci_teks).isin(data_uji.text.map(kunci_teks))
    if pengembangan.loc[duplikat, "checked"].any():
        raise ValueError("Koreksi pengembangan bertabrakan dengan teks uji.")
    return teks_unik(pengembangan[~duplikat]), teks_unik(data_uji)


def periksa_id_uji(data_uji):
    """Cocokkan pembagian dengan daftar awal tanpa membaca jawaban penilai."""
    berkas_uji = paths.DATA / "test.csv"
    if not data_uji.empty or berkas_uji.exists():
        id_tersimpan = pd.read_csv(berkas_uji, usecols=["cid"], dtype=str, keep_default_na=False).cid
        if id_tersimpan.duplicated().any() or set(id_tersimpan) != set(data_uji.cid):
            raise ValueError("Pembagian uji berubah. Periksa labeled.csv dan test.csv.")


def data_pengembangan():
    """Ambil data pengembangan saja. Dari test.csv hanya kolom ID yang dibaca."""
    berlabel = baca_csv("labeled.csv")
    if "split" not in berlabel:
        raise ValueError("Jalankan python src/label.py --init-test untuk memisahkan video.")
    pengembangan, data_uji = pisahkan_data(berlabel)
    periksa_id_uji(data_uji)
    return pengembangan


def periksa_data_latih(data, kolom_label="label"):
    if "split" not in data or not data.split.eq("dev").all():
        raise ValueError("Training dan validasi silang hanya boleh memakai data pengembangan.")
    if kolom_label not in ("label", "auto_label"):
        raise ValueError("Sumber label tidak dikenal.")
    if kolom_label == "label" and not data.checked.eq(1).all():
        raise ValueError("Data latih manual masih berisi komentar yang belum dinilai.")
    if not data[kolom_label].isin([0, 1]).all():
        raise ValueError("Label harus 0 atau 1.")


def bagi_video(data, kolom_label, jumlah_fold=5):
    """Setiap video hanya masuk ke satu fold validasi."""
    periksa_data_latih(data, kolom_label)
    if data.cid.duplicated().any() or data.text.map(kunci_teks).duplicated().any():
        raise ValueError("Ada ID atau teks berulang. Bersihkan duplikat sebelum membagi fold.")
    daftar_label = data[kolom_label].astype(int)
    if daftar_label.nunique() != 2 or data.video_id.nunique() < jumlah_fold:
        raise BelumSiap(f"Perlu dua kelas dan minimal {jumlah_fold} video untuk validasi.")

    pembagi = StratifiedGroupKFold(n_splits=jumlah_fold, shuffle=True, random_state=42)
    pembagian = list(pembagi.split(data.text, daftar_label, groups=data.video_id))
    for indeks_latih, _ in pembagian:
        if daftar_label.iloc[indeks_latih].nunique() < 2:
            raise BelumSiap("Kelas positif dan negatif perlu tersebar di lebih banyak video latih.")
    return pembagian


def lembar_kosong(data):
    """Sembunyikan prediksi agar pemeriksa menilai isi komentar secara mandiri."""
    lembar = data[["cid", "text"]].sample(frac=1, random_state=42).copy()
    lembar["label"] = ""
    lembar["checked"] = 0
    return lembar


def baca_penilaian(berkas, sumber, *, lengkap=False, wajib_selesai=False):
    lembar = baca_csv(berkas)
    periksa_label(lembar)
    diperiksa = lembar[lembar.checked == 1].copy()
    if lengkap and set(lembar.cid) != set(sumber.cid):
        raise ValueError(f"Daftar ID di {Path(berkas).name} berbeda dari pembagian awal.")
    if wajib_selesai and (lembar.empty or len(diperiksa) != len(lembar)):
        menu = 6 if Path(berkas).name == "test.csv" else 4
        raise BelumSiap(f"{Path(berkas).name} baru terisi {len(diperiksa)} dari {len(lembar)}. "
                        f"Selesaikan menu {menu}, termasuk komentar yang dilewati.")

    baris = lembar if lengkap else diperiksa
    teks_asli = sumber.set_index("cid").text
    if not baris.cid.isin(teks_asli.index).all() or (baris.text != baris.cid.map(teks_asli)).any():
        raise ValueError(f"ID atau teks di {Path(berkas).name} tidak cocok dengan data sumber.")
    return diperiksa


def lembar_selesai(nama, sumber):
    """Baca hanya jawaban final dari daftar aktif. Draf tidak dianggap selesai."""
    berkas = paths.DATA / f"{nama}.csv"
    menu = 4 if nama == "review" else 6
    if not berkas.exists():
        raise BelumSiap(f"{berkas.name} belum tersedia.")
    if berkas.with_suffix(".draf.json").exists():
        raise BelumSiap(f"Masih ada draf. Buka menu {menu} dan pilih Simpan label ke CSV.")
    return baca_penilaian(berkas, sumber, lengkap=nama == "test", wajib_selesai=True)


def data_latih_manual():
    """Gabungkan penilaian terdahulu dan daftar aktif tanpa mengambil label aturan."""
    data = data_pengembangan()
    label = data.loc[data.checked == 1].set_index("cid").label
    if (paths.DATA / "review.csv").exists() or (paths.DATA / "review.draf.json").exists():
        terbaru = lembar_selesai("review", data).set_index("cid").label
        label = terbaru.combine_first(label)
    if label.empty:
        raise BelumSiap("Buat daftar lewat menu 3 dan selesaikan penilaian lewat menu 4.")
    kolom = ["cid", "video_id", "text", "split"]
    latih = data.loc[data.cid.isin(label.index), kolom].copy().reset_index(drop=True)
    latih["label"] = latih.cid.map(label).astype(int)
    latih["checked"] = 1
    periksa_data_latih(latih)
    if latih.label.nunique() < 2:
        raise BelumSiap("Data latih manual baru berisi satu kelas. Gabungkan hasil lewat menu 2 "
                        "dan nilai lebih banyak komentar dari video lain lewat menu 3 dan 4.")
    return latih


def data_uji_manual():
    """Baca label uji hanya pada tahap evaluasi akhir."""
    _, sumber = pisahkan_data(baca_csv("labeled.csv"))
    uji = lembar_selesai("test", sumber)
    if len(uji) < 20 or uji.label.nunique() < 2:
        raise BelumSiap("Evaluasi memerlukan minimal 20 komentar uji dan kedua kelas. "
                        "Jika satu kelas tidak muncul, laporkan keterbatasan ini.")
    uji["video_id"] = uji.cid.map(sumber.set_index("cid").video_id)
    uji["label"] = uji.label.astype(int)
    return uji
