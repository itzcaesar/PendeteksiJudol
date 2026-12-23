"""Pilih komentar pengembangan untuk dinilai tanpa memperlihatkan prediksi."""
import argparse

import numpy as np
import pandas as pd

import paths
from data import baca_penilaian, lembar_kosong, bagi_video, data_pengembangan, baca_csv
from judol import AMBANG
from train import latih_model


def skor_validasi(pengembangan):
    """Setiap skor berasal dari model yang belum melihat video asal komentar."""
    daftar_skor = np.empty(len(pengembangan))
    for indeks_latih, indeks_validasi in bagi_video(pengembangan, "label"):
        model = latih_model(pengembangan.iloc[indeks_latih])
        daftar_teks = pengembangan.text.iloc[indeks_validasi]
        daftar_skor[indeks_validasi] = model.predict_proba(daftar_teks)[:, 1]
    return daftar_skor


def pilih_komentar(data, daftar_skor, jumlah):
    """Utamakan kasus yang berbeda, ragu, dan positif sebelum mengisi sisanya secara acak."""
    sisa = data.assign(skor_model=daftar_skor)
    sisa = sisa[sisa.checked == 0]
    label_model = sisa.skor_model >= AMBANG
    berbeda = sisa[sisa.auto_label != label_model]
    sisa = sisa.drop(berbeda.index)

    ragu = sisa[sisa.skor_model.between(0.2, 0.8)]
    sisa = sisa.drop(ragu.index)
    positif = sisa[sisa.auto_label == 1]
    negatif = sisa[sisa.auto_label == 0].sample(frac=1, random_state=42)
    antrean = pd.concat([
        berbeda.assign(alasan="berbeda"),
        ragu.assign(alasan="ragu"),
        positif.assign(alasan="positif"),
        negatif.assign(alasan="acak"),
    ])
    return antrean.head(jumlah)


def periksa_antrean(ganti):
    if (paths.DATA / "review.draf.json").exists():
        raise ValueError("Ada draf penilaian. Lanjutkan lewat menu 4 dan terapkan label dahulu.")
    if not (paths.DATA / "review.csv").exists():
        return
    if not ganti:
        raise ValueError("review.csv sudah ada. Simpan koreksi lewat label.py lalu gunakan --force.")

    sebelumnya = baca_csv("review.csv")
    tersimpan = baca_csv("labeled.csv")
    jawaban = baca_penilaian("review.csv", tersimpan[tersimpan.split == "dev"])
    label_tersimpan = tersimpan[tersimpan.checked == 1].set_index("cid").label
    label_lama = jawaban.cid.map(label_tersimpan)
    if label_lama.isna().any() or not label_lama.eq(jawaban.label).all():
        raise ValueError("Ada koreksi belum tersimpan. Jalankan python src/label.py dahulu.")
    belum_selesai = sebelumnya.loc[sebelumnya.checked == 0, "label"]
    if "auto_label" not in sebelumnya and belum_selesai.ne("").any():
        raise ValueError("Ada label yang belum ditandai checked=1. Selesaikan dahulu.")


def baca_argumen(argumen=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jumlah", nargs="?", type=int, default=300, help="jumlah maksimum komentar")
    parser.add_argument("--force", action="store_true", help="ganti antrean setelah koreksi tersimpan")
    opsi = parser.parse_args(argumen)
    if opsi.jumlah < 1:
        parser.error("Jumlah komentar harus positif.")
    return opsi


def utama():
    opsi = baca_argumen()
    periksa_antrean(opsi.force)
    pengembangan = data_pengembangan()
    if pengembangan.checked.all():
        print("Seluruh data pengembangan sudah diperiksa.")
        return
    daftar_skor = skor_validasi(pengembangan)
    pilihan = pilih_komentar(pengembangan, daftar_skor, opsi.jumlah)
    lembar_kosong(pilihan).to_csv(paths.DATA / "review.csv", index=False, encoding="utf-8-sig")
    print(f"review.csv berisi {len(pilihan)} teks. Komposisi {pilihan.alasan.value_counts().to_dict()}")


if __name__ == "__main__":
    utama()
