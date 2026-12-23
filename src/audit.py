"""Uji seberapa jauh hasil validasi bergantung pada fitur pembentuk label."""
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from threadpoolctl import threadpool_limits

from data import bagi_video
from evaluate import hitung_metrik
from judol import NAMA_FITUR, feature_matrix
from train import bobot_video, buat_model


def prediksi_tanpa_fitur(data, dikeluarkan):
    """Latih ulang setiap fold dengan TF-IDF dan fitur buatan yang tersisa."""
    dipakai = [i for i, nama in enumerate(NAMA_FITUR) if nama not in dikeluarkan]

    def fitur_tersisa(teks):
        return feature_matrix(teks)[:, dipakai]

    prediksi = np.zeros(len(data), dtype=int)
    for latih, validasi in bagi_video(data, "auto_label"):
        contoh = data.iloc[latih]
        model = buat_model()
        # Ganti hanya cabang fitur buatan. TF-IDF dan bobot video tetap sama.
        model[0].set_params(hand=make_pipeline(FunctionTransformer(fitur_tersisa), StandardScaler()))
        bobot = bobot_video(contoh, "auto_label")
        model.fit(contoh.text, contoh.auto_label, logisticregression__sample_weight=bobot)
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
    hasil = {nama: hitung_metrik(data.auto_label, prediksi) for nama, prediksi in percobaan.items()}
    return pd.DataFrame.from_dict(hasil, orient="index").round(4)
