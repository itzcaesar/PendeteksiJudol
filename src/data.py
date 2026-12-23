"""Baca data, periksa anotasi, dan pisahkan video latih dari video uji."""
from collections import Counter, defaultdict
from pathlib import Path
import re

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

    for kolom in ("checked", "label"):
        jawaban_manual = kolom == "label"
        nilai = data.loc[data.checked == 1, kolom] if jawaban_manual else data[kolom]
        angka = pd.to_numeric(nilai, errors="coerce")
        if not angka.isin([0, 1]).all():
            raise ValueError(f"Kolom {kolom} wajib berisi 0 atau 1 pada baris yang dinilai.")
        data[kolom] = angka.astype("Int64" if jawaban_manual else int)


def kunci_teks(teks):
    """Samakan kapital, huruf hias dan jarak untuk membandingkan isi komentar."""
    return " ".join(clean(teks).split())


def saring_kemiripan(calon, teks_uji):
    """Bandingkan isi saja. Utamakan teks uji lalu contoh latih pertama yang unik."""
    terlihat = set()
    indeks = defaultdict(list)
    ukuran = []
    dipakai = []

    def catat(teks, *, uji):
        bersih = kunci_teks(teks)
        kunci = re.sub(r"[\W_]+", " ", bersih).strip() or bersih
        if kunci in terlihat:
            return False
        terlihat.add(kunci)
        if len(kunci) < 30:
            return True

        # Cosine similarity dari himpunan potongan 5 karakter, tanpa TF-IDF.
        potongan = {kunci[i:i+5] for i in range(len(kunci) - 4)}
        if not uji:
            sama = Counter(j for bagian in potongan for j in indeks.get(bagian, ()))
            for j, jumlah in sama.items():
                if jumlah / (len(potongan) * ukuran[j]) ** 0.5 >= 0.90:
                    return False
        for bagian in potongan:
            indeks[bagian].append(len(ukuran))
        ukuran.append(len(potongan))
        return True

    for teks in teks_uji:
        catat(teks, uji=True)
    for teks in calon.text:
        dipakai.append(catat(teks, uji=False))
    return calon.loc[dipakai].reset_index(drop=True)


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


def baca_pembagian():
    """Dari test.csv hanya kolom ID yang dibaca."""
    berlabel = baca_csv("labeled.csv")
    if "split" not in berlabel:
        raise ValueError("Jalankan python src/label.py --init-test untuk memisahkan video.")
    pengembangan, data_uji = pisahkan_data(berlabel)
    periksa_id_uji(data_uji)
    return pengembangan, data_uji


def data_pengembangan():
    return baca_pembagian()[0]


def memakai_ai(data):
    return "sumber" in data and data.sumber.eq("AI").all()


def periksa_data_latih(data, *, khusus_manual=False):
    if "split" not in data or not data.split.eq("dev").all():
        raise ValueError("Training dan validasi silang hanya boleh memakai data pengembangan.")
    if "sumber" in data:
        if khusus_manual or not memakai_ai(data) or "checked" in data:
            raise ValueError("Label AI hanya boleh dipakai dalam percobaan AI terpisah.")
    elif not data.checked.eq(1).all():
        raise ValueError("Data latih manual masih berisi komentar yang belum dinilai.")
    if not data.label.isin([0, 1]).all():
        raise ValueError("Label harus 0 atau 1.")


def data_latih_ai():
    """Tautkan usulan AI ke daftar aktif dengan ID, tanpa membaca jawaban penilai."""
    pengembangan, uji = baca_pembagian()
    usulan = baca_csv("penilaian_ai.csv")
    daftar = pd.read_csv(paths.DATA / "review.csv", usecols=["cid", "text"], dtype=str,
                         keep_default_na=False)
    if (usulan.empty or usulan.cid.duplicated().any() or daftar.cid.duplicated().any()
            or set(usulan.cid) != set(daftar.cid) or not memakai_ai(usulan)):
        raise ValueError("ID atau sumber label AI tidak sesuai dengan daftar pengembangan.")
    teks = pengembangan.set_index("cid").text
    if not daftar.text.eq(daftar.cid.map(teks)).all():
        raise ValueError("Ada ID atau teks yang tidak cocok dengan data pengembangan.")
    kolom = ["cid", "text", "video_id", "split"]
    calon = pengembangan[kolom].merge(usulan[["cid", "label_ai", "sumber", "perlu_tinjau"]],
                                     on="cid", validate="one_to_one")
    latih = saring_kemiripan(calon.rename(columns={"label_ai": "label"}), uji.text)
    periksa_data_latih(latih)
    if not latih.perlu_tinjau.isin([0, 1]).all() or latih.label.nunique() < 2:
        raise ValueError("Periksa penanda tinjauan dan kedua kelas pada label AI.")
    return latih


def bagi_video(data, jumlah_fold=5):
    """Setiap video hanya masuk ke satu fold validasi."""
    periksa_data_latih(data)
    if data.cid.duplicated().any() or data.text.map(kunci_teks).duplicated().any():
        raise ValueError("Ada ID atau teks berulang. Bersihkan duplikat sebelum membagi fold.")
    sebaran = data.groupby("label").video_id.nunique()
    if len(sebaran) != 2 or sebaran.min() < 2:
        raise BelumSiap("Setiap kelas perlu muncul di sedikitnya dua video pengembangan.")

    # Pilih pembagian berdasarkan cakupan kelas, tanpa melihat skor model.
    for jumlah in range(min(jumlah_fold, int(sebaran.min())), 1, -1):
        for seed in range(42, 52):
            pembagi = StratifiedGroupKFold(n_splits=jumlah, shuffle=True, random_state=seed)
            fold = list(pembagi.split(data.text, data.label, groups=data.video_id))
            if all(data.label.iloc[v].nunique() == 2 for _, v in fold):
                return fold
    raise BelumSiap("Belum ada pembagian dengan dua kelas di setiap fold. Tambah video berlabel.")


def lembar_kosong(data):
    """Sembunyikan prediksi agar pemeriksa menilai isi komentar secara mandiri."""
    lembar = data[["cid", "text"]].sample(frac=1, random_state=42).copy()
    lembar["label"] = ""
    lembar["checked"] = 0
    return lembar


def baca_penilaian(berkas, sumber, *, lengkap=False, wajib_selesai=False):
    lembar = baca_csv(berkas)
    if "label_ai" in lembar or "sumber" in lembar:
        raise ValueError("Penilaian AI tidak boleh masuk sebagai jawaban manusia.")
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
    data, uji = baca_pembagian()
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
    jumlah = len(latih)
    latih = saring_kemiripan(latih, uji.text)
    if len(latih) < jumlah:
        print(f"{jumlah - len(latih)} komentar mirip disisihkan sebelum training.")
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
