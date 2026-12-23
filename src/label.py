"""Pisahkan video dan simpan penilaian pengembangan berdasarkan ID komentar."""
import argparse

import paths
from sklearn.model_selection import GroupShuffleSplit
from data import baca_penilaian, lembar_kosong, pisahkan_data, baca_csv, periksa_label


def buat_label():
    komentar = baca_csv("comments.csv").drop_duplicates("cid")
    komentar = komentar[komentar.text.str.strip().ne("")].copy()
    komentar["label"] = ""
    komentar["checked"] = 0
    komentar["split"] = "dev"
    periksa_label(komentar)
    return komentar


def gabung_koreksi(data, koreksi):
    """Salin hanya jawaban yang telah diperiksa manusia."""
    jawaban = koreksi.set_index("cid").label
    diperiksa = data.cid.isin(jawaban.index)
    data.loc[diperiksa, "label"] = data.loc[diperiksa, "cid"].map(jawaban).astype(int)
    data.loc[diperiksa, "checked"] = 1


def pulihkan_koreksi(komentar):
    if (paths.DATA / "labeled.csv").exists():
        sebelumnya = baca_csv("labeled.csv")
        if "split" in sebelumnya:
            if not sebelumnya.split.isin(["dev", "test"]).all():
                raise ValueError("Kolom split rusak.")
            video_uji = sebelumnya.loc[sebelumnya.split == "test", "video_id"]
            komentar.loc[komentar.video_id.isin(video_uji), "split"] = "test"
        pengembangan = komentar[komentar.split == "dev"]
        gabung_koreksi(komentar, baca_penilaian("labeled.csv", pengembangan))

    # Jika ID sama, gunakan penilaian terbaru dari review.csv.
    if (paths.DATA / "review.csv").exists():
        pengembangan = komentar[komentar.split == "dev"]
        gabung_koreksi(komentar, baca_penilaian("review.csv", pengembangan))


def sisihkan_video_uji(komentar):
    if komentar.split.eq("test").any() or (paths.DATA / "test.csv").exists():
        raise ValueError("Data uji sudah dipisahkan. Jalankan tanpa --init-test.")
    if komentar.checked.any():
        raise ValueError("Pisahkan video sebelum anotasi atau gunakan kumpulan uji baru.")

    # Sisihkan video tanpa melihat label, isi komentar, atau prediksi.
    pembagi = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=42)
    _, indeks_uji = next(pembagi.split(komentar, groups=komentar.video_id))
    video_uji = komentar.iloc[indeks_uji].video_id
    komentar.loc[komentar.video_id.isin(video_uji), "split"] = "test"


def utama(buat_data_uji=False):
    komentar = buat_label()
    pulihkan_koreksi(komentar)
    if buat_data_uji:
        sisihkan_video_uji(komentar)

    pengembangan, data_uji = pisahkan_data(komentar)
    berkas_uji = paths.DATA / "test.csv"
    if buat_data_uji:
        lembar_kosong(data_uji).to_csv(berkas_uji, index=False, encoding="utf-8-sig", mode="x")
    elif berkas_uji.exists() or not data_uji.empty:
        baca_penilaian(berkas_uji, data_uji, lengkap=True)

    kolom = ["cid", "video_id", "author", "text", "label", "checked", "split"]
    komentar[kolom].to_csv(paths.DATA / "labeled.csv", index=False, encoding="utf-8-sig")
    print(f"{len(komentar)} komentar berisi teks.")
    print(f"Data pengembangan memuat {len(pengembangan)} komentar unik. "
          f"Penilai sudah memeriksa {pengembangan.checked.sum()} komentar.")
    print(f"Data uji memuat {len(data_uji)} komentar dari {data_uji.video_id.nunique()} video.")
    if data_uji.empty:
        print("Gunakan python src/label.py --init-test sebelum anotasi.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init-test", action="store_true", help="Sisihkan video sekali sebelum anotasi.")
    utama(parser.parse_args().init_test)
