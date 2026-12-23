"""Latih Logistic Regression memakai data pengembangan saja."""
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler

import paths
from data import data_pengembangan, periksa_data_latih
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


def latih_model(data_latih, kolom_label="label"):
    periksa_data_latih(data_latih)
    model = buat_model()
    bobot = bobot_video(data_latih, kolom_label)
    model.fit(data_latih.text, data_latih[kolom_label], logisticregression__sample_weight=bobot)
    return model


if __name__ == "__main__":
    data_latih = data_pengembangan()
    print(f"Melatih model pada {len(data_latih)} teks dari {data_latih.video_id.nunique()} video.")
    model = latih_model(data_latih)
    paths.ARTIFACTS.mkdir(exist_ok=True)
    sementara = paths.MODEL.with_suffix(".tmp")
    joblib.dump(model, sementara)
    sementara.replace(paths.MODEL)
    print("Model tersimpan di artifacts/model.joblib")
