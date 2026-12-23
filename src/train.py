"""Latih Logistic Regression memakai data pengembangan saja."""
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

import paths
import judol
from data import data_latih_manual, periksa_data_latih
from judol import clean, feature_matrix


def buat_model(algoritma=None, pakai_fitur=True):
    # Kedua TF-IDF memakai teks bersih. Fitur buatan tetap membaca teks asli.
    opsi = dict(preprocessor=clean, min_df=2, sublinear_tf=True)
    karakter = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), **opsi)
    kata = TfidfVectorizer(ngram_range=(1, 2), **opsi)
    fitur = [("char", karakter), ("word", kata)]

    if pakai_fitur:
        fitur_buatan = make_pipeline(FunctionTransformer(feature_matrix), StandardScaler())
        fitur.append(("hand", fitur_buatan))

    if algoritma is None:
        algoritma = LogisticRegression(class_weight="balanced", max_iter=2000)
    return make_pipeline(FeatureUnion(fitur), algoritma)


def bobot_video(data, kolom_label):
    """Bagikan total bobot positif secara merata ke video yang memiliki contoh positif."""
    bobot = np.ones(len(data))
    positif = data[kolom_label] == 1
    video = data.loc[positif, "video_id"]
    if not video.empty:
        jumlah_positif = video.value_counts()
        bobot_per_video = len(video) / len(jumlah_positif)
        bobot[positif] = bobot_per_video / video.map(jumlah_positif)
    return bobot


def latih_model(data_latih):
    periksa_data_latih(data_latih)
    model = buat_model()
    bobot = bobot_video(data_latih, "label")
    model.fit(data_latih.text, data_latih.label, logisticregression__sample_weight=bobot)
    return model


def versi_latih(data):
    """Tandai isi data tanpa menyertakan komentar atau ID dalam laporan."""
    kolom = ["cid", "video_id", "text", "label"]
    return joblib.hash(data[kolom].sort_values("cid").to_dict("list"))


def versi_rancangan():
    """Perubahan fitur, aturan, ambang, atau konfigurasi training memerlukan model baru."""
    sumber = paths.ROOT / "src"
    return joblib.hash((judol.AMBANG, (sumber / "judol.py").read_text(encoding="utf-8"),
                        (sumber / "train.py").read_text(encoding="utf-8")))


def simpan_model_manual():
    data_latih = data_latih_manual()
    print(f"Melatih model dengan {len(data_latih)} label manual dari {data_latih.video_id.nunique()} video.")
    model = latih_model(data_latih)
    model.sumber_label_ = "manual"
    model.versi_latih_ = versi_latih(data_latih)
    model.versi_rancangan_ = versi_rancangan()
    paths.ARTIFACTS.mkdir(exist_ok=True)
    sementara = paths.MODEL_MANUAL.with_suffix(".tmp")
    joblib.dump(model, sementara)
    sementara.replace(paths.MODEL_MANUAL)
    print("Model tersimpan di artifacts/model_manual.joblib. Buka ulang demo untuk memakainya.")


def model_penelitian(data_latih):
    """Gunakan model menu 5 jika tersedia. Notebook juga bisa melatih langsung di memori."""
    periksa_data_latih(data_latih, khusus_manual=True)
    if not paths.MODEL_MANUAL.exists():
        return latih_model(data_latih)
    model = joblib.load(paths.MODEL_MANUAL)
    if (getattr(model, "sumber_label_", None) != "manual"
            or getattr(model, "versi_latih_", None) != versi_latih(data_latih)
            or getattr(model, "versi_rancangan_", None) != versi_rancangan()):
        raise ValueError("Data atau rancangan berubah. Jalankan menu 5 sebelum evaluasi.")
    return model


if __name__ == "__main__":
    try:
        simpan_model_manual()
    except (ValueError, FileNotFoundError) as masalah:
        raise SystemExit(str(masalah))
