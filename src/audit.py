"""Uji seberapa jauh hasil validasi bergantung pada fitur pembentuk label."""
import numpy as np
import pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from threadpoolctl import threadpool_limits

from data import bagi_video
from evaluate import MODEL_UTAMA, hitung_metrik, prediksi_utama
from judol import NAMA_FITUR, feature_matrix
from train import bobot_video, buat_model, latih_model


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
    dipakai = [i for i, nama in enumerate(NAMA_FITUR) if nama not in dikeluarkan]

    def fitur_tersisa(teks):
        return feature_matrix(teks)[:, dipakai]

    prediksi = np.zeros(len(data), dtype=int)
    for latih, validasi in bagi_video(data):
        contoh = data.iloc[latih]
        model = buat_model()
        # Ganti hanya cabang fitur buatan. TF-IDF dan bobot video tetap sama.
        model[0].set_params(hand=make_pipeline(FunctionTransformer(fitur_tersisa), StandardScaler()))
        bobot = bobot_video(contoh, "label")
        model.fit(contoh.text, contoh.label, logisticregression__sample_weight=bobot)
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
