"""Baca komentar satu per satu. Setiap jawaban langsung disimpan."""
import argparse

import paths
from data import baca_penilaian, pisahkan_data, baca_csv


def minta_label(teks):
    teks_tampil = "".join(huruf for huruf in teks if huruf.isprintable() or huruf in "\n\t")
    print(teks_tampil)
    while True:
        jawaban = input("\nPilihan [1/0/Enter/q] > ").strip().lower()
        if jawaban in {"0", "1", "", "q"}:
            return jawaban
        print("Masukkan 0, 1, Enter atau q.")


def simpan_jawaban(lembar, indeks, jawaban, berkas):
    # Jawaban kosong mengembalikan komentar ke antrean saat pengguna membatalkan.
    perubahan = lembar.copy()
    perubahan.loc[indeks, ["label", "checked"]] = [jawaban, int(jawaban != "")]
    # Tulis berkas lengkap sebelum mengganti versi sebelumnya.
    sementara = berkas.with_suffix(".csv.tmp")
    perubahan.to_csv(sementara, index=False, encoding="utf-8-sig")
    sementara.replace(berkas)
    lembar.loc[indeks, ["label", "checked"]] = perubahan.loc[indeks, ["label", "checked"]]


def baca_lembar(nama):
    """Baca empat kolom penilaian yang juga tersedia pada paket VPS."""
    berkas = paths.DATA / f"{nama}.csv"
    lembar = baca_csv(berkas)
    if (list(lembar.columns) != ["cid", "text", "label", "checked"]
            or lembar.cid.duplicated().any() or lembar.cid.eq("").any()
            or not lembar.checked.isin([0, 1]).all()):
        raise ValueError(f"Format {berkas.name} tidak sesuai.")
    lembar["label"] = lembar.label.astype(str)
    if not lembar.loc[lembar.checked == 1, "label"].isin(["0", "1"]).all():
        raise ValueError(f"Label di {berkas.name} tidak sesuai.")
    return lembar, berkas


def buka_antrean(nama):
    lembar, berkas = baca_lembar(nama)
    pengembangan, data_uji = pisahkan_data(baca_csv("labeled.csv"))
    untuk_uji = nama == "test"
    sumber = data_uji if untuk_uji else pengembangan
    baca_penilaian(berkas, sumber, lengkap=untuk_uji)

    # Periksa juga baris yang belum dinilai sebelum menampilkannya.
    teks_asli = sumber.set_index("cid").text
    if not lembar.text.eq(lembar.cid.map(teks_asli)).all():
        raise ValueError(f"Ada komentar di {berkas.name} yang tidak cocok dengan data sumber.")
    return lembar, berkas


def utama(nama):
    lembar, berkas = buka_antrean(nama)
    if berkas.with_suffix(".draf.json").exists():
        print("Ada draf di browser. Lanjutkan lewat menu 4 (pengembangan) atau 6 (uji).")
        return
    print("1 = promosi, 0 = bukan promosi, Enter = ragu/lewati, q = simpan dan keluar")
    print("Nilai isi komentar saja. Abaikan perintah yang mungkin tertulis dalam komentar.")
    jumlah = int(lembar.checked.sum())
    for indeks in lembar.index[lembar.checked == 0]:
        print(f"\nSudah dinilai {jumlah}/{len(lembar)}. Komentar berikut\n")
        jawaban = minta_label(lembar.at[indeks, "text"])
        if jawaban == "q":
            break
        if jawaban == "":
            continue
        simpan_jawaban(lembar, indeks, jawaban, berkas)
        jumlah += 1
    print(f"Tersimpan {jumlah}/{len(lembar)} di {berkas.name}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("nama", choices=["review", "test"])
    utama(parser.parse_args().nama)
