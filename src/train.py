"""Latih Logistic Regression memakai data pengembangan saja."""
import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import FeatureUnion, make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from threadpoolctl import threadpool_limits

import paths
import judol
from data import BelumSiap, bagi_video, data_latih_manual, periksa_data_latih
from judol import clean, feature_matrix


def fitur_terpilih(teks, kolom):
    return feature_matrix(teks)[:, kolom]


def buat_model(algoritma=None, pakai_fitur=True, *, dikeluarkan=()):
    # Kedua TF-IDF memakai teks bersih. Fitur buatan tetap membaca teks asli.
    opsi = dict(preprocessor=clean, min_df=2, sublinear_tf=True)
    karakter = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), **opsi)
    kata = TfidfVectorizer(ngram_range=(1, 2), **opsi)
    fitur = [("char", karakter), ("word", kata)]

    if pakai_fitur:
        pengubah = FunctionTransformer(feature_matrix)
        if dikeluarkan:
            kolom = [i for i, nama in enumerate(judol.NAMA_FITUR) if nama not in dikeluarkan]
            pengubah = FunctionTransformer(fitur_terpilih, kw_args={"kolom": kolom})
        # MultinomialNB membutuhkan angka nonnegatif. Jangan kurangi dengan rata-rata.
        skala = StandardScaler(with_mean=not isinstance(algoritma, MultinomialNB))
        fitur_buatan = make_pipeline(pengubah, skala)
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


def pilih_regularisasi(data, dikeluarkan=()):
    """Pilih C dari video latih saja. C lebih kecil membatasi besar koefisien."""
    try:
        pembagian = bagi_video(data, jumlah_fold=3)
    except BelumSiap:
        # Misalnya hanya satu video positif tersisa pada subset learning curve.
        return 0.1, 0

    skor = {c: [] for c in (0.001, 0.01, 0.1, 1.0)}
    for indeks_latih, indeks_validasi in pembagian:
        latih = data.iloc[indeks_latih]
        validasi = data.iloc[indeks_validasi]
        if latih.video_id.isin(validasi.video_id).any():
            raise ValueError("Video latih dan validasi internal bertumpang tindih.")
        # Tiap fold punya kosakata, skala fitur, dan bobot video sendiri.
        pipeline = buat_model(dikeluarkan=dikeluarkan)
        pengubah = pipeline[0]
        x_latih = pengubah.fit_transform(latih.text)
        x_validasi = pengubah.transform(validasi.text)
        bobot = bobot_video(latih, "label")
        for c in skor:
            model = pipeline[-1].set_params(C=c)
            model.fit(x_latih, latih.label, sample_weight=bobot)
            prediksi = model.predict(x_validasi)
            skor[c].append(f1_score(validasi.label, prediksi, zero_division=0))

    # Jika rata-rata F1 sama, ambil C terkecil (regularisasi paling kuat).
    terbaik = max(skor, key=lambda c: np.mean(skor[c]))
    return terbaik, len(pembagian)


def latih_model(data_latih, *, dikeluarkan=()):
    periksa_data_latih(data_latih)
    with threadpool_limits(limits=1):
        c, jumlah_fold = pilih_regularisasi(data_latih, dikeluarkan)
        model = buat_model(dikeluarkan=dikeluarkan)
        model.set_params(logisticregression__C=c)
        bobot = bobot_video(data_latih, "label")
        model.fit(data_latih.text, data_latih.label, logisticregression__sample_weight=bobot)
    model.jumlah_fold_internal_ = jumlah_fold
    return model


def versi_latih(data):
    """Tandai isi data tanpa menyertakan komentar atau ID dalam laporan."""
    kolom = ["cid", "video_id", "text", "label"]
    return joblib.hash(data[kolom].sort_values("cid").to_dict("list"))


def versi_rancangan():
    """Perubahan fitur, aturan, ambang, atau konfigurasi training memerlukan model baru."""
    sumber = paths.ROOT / "src"
    return joblib.hash((judol.AMBANG, (sumber / "judol.py").read_text(encoding="utf-8"),
                        (sumber / "train.py").read_text(encoding="utf-8"),
                        (sumber / "data.py").read_text(encoding="utf-8")))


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
