"""Periksa pengaruh ukuran data, fitur, dan cara membagi video."""
import numpy as np
import pandas as pd
from sklearn.model_selection import LeaveOneGroupOut
from threadpoolctl import threadpool_limits

from data import bagi_video, periksa_data_latih
from evaluate import MODEL_UTAMA, hitung_metrik, periksa_pemisahan, prediksi_utama
from judol import label_aturan
from train import bobot_video, buat_model, latih_model


def validasi_satu_video(data):
    """Sisihkan tiap video sekali. Gabungkan prediksi karena banyak video tanpa promosi."""
    periksa_data_latih(data)
    if data.groupby("label").video_id.nunique().min() < 2 or data.label.nunique() != 2:
        raise ValueError("Setiap kelas perlu sedikitnya dua video.")
    awal = np.zeros(len(data), dtype=int)
    baru = np.zeros(len(data), dtype=int)
    pembagian = LeaveOneGroupOut().split(data.text, groups=data.video_id)
    with threadpool_limits(limits=1):
        for indeks_latih, indeks_validasi in pembagian:
            latih = data.iloc[indeks_latih]
            validasi = data.iloc[indeks_validasi]
            periksa_pemisahan(latih, validasi)
            tetap = buat_model()
            tetap.fit(latih.text, latih.label,
                      logisticregression__sample_weight=bobot_video(latih, "label"))
            awal[indeks_validasi] = prediksi_utama(tetap, validasi.text)[MODEL_UTAMA]
            baru[indeks_validasi] = prediksi_utama(latih_model(latih), validasi.text)[MODEL_UTAMA]
    metode = {"Aturan": data.text.map(label_aturan), "Model awal": awal, "Model baru": baru}
    return pd.DataFrame({nama: hitung_metrik(data.label, kelas)
                         for nama, kelas in metode.items()}).T


def kurva_belajar(data, rincian_fold):
    """Bandingkan jumlah video latih berbeda pada kelompok validasi yang tetap."""
    penuh = rincian_fold[rincian_fold.model == MODEL_UTAMA].set_index("fold")
    hasil = []
    for nomor, (latih, validasi) in enumerate(bagi_video(data), 1):
        contoh = data.iloc[latih]
        cek = data.iloc[validasi]
        video = contoh.video_id.unique()
        urutan = np.random.default_rng(42 + nomor).permutation(video)
        for persen in [50, 75, 100]:
            jumlah = int(np.ceil(len(video) * persen / 100))
            bagian = contoh[contoh.video_id.isin(urutan[:jumlah])]
            if bagian.label.nunique() < 2:
                continue
            if jumlah == len(video):
                skor_latih = penuh.at[nomor, "f1_latih"]
                skor_validasi = penuh.at[nomor, "f1"]
            else:
                with threadpool_limits(limits=1):
                    model = latih_model(bagian)
                skor_latih = hitung_metrik(bagian.label, prediksi_utama(model, bagian.text)[MODEL_UTAMA])["f1"]
                skor_validasi = hitung_metrik(cek.label, prediksi_utama(model, cek.text)[MODEL_UTAMA])["f1"]
            hasil.append({"fold": nomor, "persen_video": persen, "jumlah_video": jumlah,
                          "komentar": len(bagian), "latih": skor_latih, "validasi": skor_validasi})
    return pd.DataFrame(hasil)


def prediksi_tanpa_fitur(data, dikeluarkan):
    """Latih ulang setiap fold dengan TF-IDF dan fitur buatan yang tersisa."""
    prediksi = np.zeros(len(data), dtype=int)
    for latih, validasi in bagi_video(data):
        model = latih_model(data.iloc[latih], dikeluarkan=dikeluarkan)
        prediksi[validasi] = model.predict(data.iloc[validasi].text)
    return prediksi


def audit_fitur(data, nilai_fitur, kelas_model):
    """Bandingkan prediksi OOF sebelum aturan konteks dengan dua percobaan kontrol."""
    dua_pola = (nilai_fitur.fancy >= 5) | (nilai_fitur.caps_brand > 0)
    with threadpool_limits(limits=1):
        tanpa_dua = prediksi_tanpa_fitur(data, ["fancy", "caps_brand"])

    percobaan = {
        "Dua pola saja (tanpa training)": dua_pola.astype(int),
        "TF-IDF + 9 fitur": kelas_model,
        "TF-IDF + 7 fitur (tanpa fancy dan caps_brand)": tanpa_dua,
    }
    hasil = {nama: hitung_metrik(data.label, prediksi) for nama, prediksi in percobaan.items()}
    return pd.DataFrame.from_dict(hasil, orient="index").round(4)
