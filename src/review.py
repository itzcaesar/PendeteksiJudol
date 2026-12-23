"""Pilih komentar pengembangan untuk dinilai tanpa memperlihatkan prediksi."""
import argparse

import paths
from data import baca_penilaian, lembar_kosong, data_pengembangan, baca_csv


def pilih_komentar(data, jumlah):
    """Ambil sampel acak tanpa memakai prediksi atau label otomatis."""
    sisa = data.loc[data.checked == 0]
    return sisa.sample(n=min(jumlah, len(sisa)), random_state=42)


def periksa_daftar_lama(ganti):
    if (paths.DATA / "review.draf.json").exists():
        raise ValueError("Masih ada draf. Buka menu 4, lalu pilih Simpan label ke CSV.")
    if not (paths.DATA / "review.csv").exists():
        return
    if not ganti:
        raise ValueError("review.csv sudah ada. Simpan koreksi lewat label.py lalu gunakan --force.")

    sebelumnya = baca_csv("review.csv")
    tersimpan = baca_csv("labeled.csv")
    jawaban = baca_penilaian("review.csv", tersimpan[tersimpan.split == "dev"])
    label_tersimpan = tersimpan[tersimpan.checked == 1].set_index("cid").label.astype(int)
    label_lama = jawaban.cid.map(label_tersimpan)
    if label_lama.isna().any() or not label_lama.eq(jawaban.label).all():
        raise ValueError("Ada koreksi belum tersimpan. Jalankan python src/label.py dahulu.")
    belum_selesai = sebelumnya.loc[sebelumnya.checked == 0, "label"]
    if "auto_label" not in sebelumnya and belum_selesai.ne("").any():
        raise ValueError("Ada label yang belum ditandai checked=1. Selesaikan dahulu.")


def baca_argumen(argumen=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jumlah", nargs="?", type=int, default=300, help="jumlah maksimum komentar")
    parser.add_argument("--force", action="store_true", help="ganti daftar komentar setelah menyimpan koreksi")
    opsi = parser.parse_args(argumen)
    if opsi.jumlah < 1:
        parser.error("Jumlah komentar harus positif.")
    return opsi


def utama():
    opsi = baca_argumen()
    periksa_daftar_lama(opsi.force)
    pengembangan = data_pengembangan()
    if pengembangan.checked.all():
        print("Seluruh data pengembangan sudah diperiksa.")
        return
    pilihan = pilih_komentar(pengembangan, opsi.jumlah)
    lembar_kosong(pilihan).to_csv(paths.DATA / "review.csv", index=False, encoding="utf-8-sig")
    print(f"{len(pilihan)} komentar siap dinilai. Buka menu 4 untuk mulai.")


if __name__ == "__main__":
    utama()
