"""Periksa salinan CSV dari VPS lalu gabungkan jawaban baru tanpa menghapus koreksi lokal."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data import baca_penilaian
from nilai import buka_antrean


def gabung(nama, salinan, terapkan):
    lokal, tujuan = buka_antrean(nama)
    if tujuan.with_suffix(".draf.json").exists():
        raise ValueError("Selesaikan draf lokal dahulu.")
    jawaban = baca_penilaian(salinan.resolve(), lokal, lengkap=True).set_index("cid").label
    nilai = lokal.cid.map(jawaban)
    lama = lokal.checked == 1
    if (lama & nilai.notna() & nilai.astype("string").ne(lokal.label)).any():
        raise ValueError("Ada jawaban yang berbeda. Bandingkan kedua CSV sebelum melanjutkan.")

    baru = ~lama & nilai.notna()
    print(f"{int(baru.sum())} jawaban baru untuk {tujuan.name}.")
    if not baru.any():
        return
    if not terapkan:
        print("Belum ada perubahan. Tambahkan --terapkan untuk menyimpan.")
        return
    lokal.loc[baru, "label"] = nilai[baru].astype(int).astype(str)
    lokal.loc[baru, "checked"] = 1
    sementara = tujuan.with_suffix(".gabung.tmp")
    lokal.to_csv(sementara, index=False, encoding="utf-8-sig")
    sementara.replace(tujuan)
    print("Jawaban tersimpan.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nama", choices=["review", "test"])
    parser.add_argument("salinan", type=Path)
    parser.add_argument("--terapkan", action="store_true")
    opsi = parser.parse_args()
    gabung(opsi.nama, opsi.salinan, opsi.terapkan)
