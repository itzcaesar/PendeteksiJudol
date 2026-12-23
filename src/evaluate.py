"""Bandingkan metode dengan cross-validation per video dan penilaian manusia."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

import paths
from data import (baca_csv, baca_penilaian, bagi_video, data_pengembangan,
                  kunci_teks, periksa_data_latih, pisahkan_data)
from judol import AMBANG, keputusan_akhir, label_aturan
from train import buat_model, latih_model

MODEL_UTAMA = "Regresi logistik + 9 fitur + bobot video"
SISTEM = "Model + aturan konteks"


def prediksi_semua(data_latih, data_uji, kolom_label):
    """Bandingkan aturan, empat model pembanding, model berbobot dan sistem akhir."""
    periksa_data_latih(data_latih)
    if data_latih.cid.isin(data_uji.cid).any():
        raise ValueError("Ada ID komentar yang masuk ke data latih sekaligus data evaluasi.")
    if data_latih.video_id.isin(data_uji.video_id).any():
        raise ValueError("Ada video yang masuk ke data latih sekaligus data evaluasi.")
    if data_latih.text.map(kunci_teks).isin(data_uji.text.map(kunci_teks)).any():
        raise ValueError("Ada teks yang sama setelah normalisasi di kedua kelompok.")
    model_pembanding = {
        "Naive Bayes": buat_model(MultinomialNB(alpha=0.1), pakai_fitur=False),
        "SVM linear": buat_model(LinearSVC(class_weight="balanced", random_state=42), pakai_fitur=False),
        "Regresi logistik": buat_model(pakai_fitur=False),
        "Regresi logistik + 9 fitur": buat_model(),
    }
    teks = data_uji.text
    prediksi = {"Aturan": teks.map(label_aturan).to_numpy()}
    for nama, model in model_pembanding.items():
        model.fit(data_latih.text, data_latih[kolom_label])
        prediksi[nama] = model.predict(teks)

    model_utama = latih_model(data_latih, kolom_label)
    skor = model_utama.predict_proba(teks)[:, 1]
    prediksi[MODEL_UTAMA] = (skor >= AMBANG).astype(int)
    prediksi[SISTEM] = [keputusan_akhir(komentar, nilai)[0] for komentar, nilai in zip(teks, skor)]
    return prediksi


def hitung_metrik(acuan, prediksi):
    tn, fp, fn, tp = confusion_matrix(acuan, prediksi, labels=[0, 1]).ravel()
    precision, recall, f1, _ = precision_recall_fscore_support(
        acuan, prediksi, average="binary", zero_division=0
    )
    return dict(precision=precision, recall=recall, f1=f1, tn=tn, fp=fp, fn=fn, tp=tp)


def cross_validation(data):
    """Tiap video menjadi data validasi tepat sekali. Acuan selalu label aturan."""
    semua_prediksi = {}
    rincian = []
    for nomor, (indeks_latih, indeks_validasi) in enumerate(bagi_video(data, "auto_label"), 1):
        data_latih = data.iloc[indeks_latih]
        validasi = data.iloc[indeks_validasi]
        print(f"Fold {nomor}/5 · {len(validasi)} teks validasi", flush=True)
        hasil = prediksi_semua(data_latih, validasi, "auto_label")

        for nama, prediksi in hasil.items():
            if nama not in semua_prediksi:
                semua_prediksi[nama] = np.zeros(len(data), dtype=int)
            semua_prediksi[nama][indeks_validasi] = prediksi
            metrik = hitung_metrik(validasi.auto_label, prediksi)
            rincian.append(dict(fold=nomor, videos=validasi.video_id.nunique(),
                                train_size=len(data_latih), test_size=len(validasi),
                                eval="cv_rule_labels", model=nama, **metrik))

    # F1 gabungan memakai semua komentar. Rata-rata F1 memberi tiap fold bobot sama.
    per_fold = pd.DataFrame(rincian)
    ringkasan = []
    for nama, prediksi in semua_prediksi.items():
        metrik = hitung_metrik(data.auto_label, prediksi)
        f1 = per_fold.loc[per_fold.model == nama, "f1"]
        ringkasan.append(dict(eval="cv_rule_labels", model=nama, **metrik,
                              f1_mean=f1.mean(), f1_std=f1.std(ddof=0)))
    return ringkasan, per_fold


def evaluasi_manusia(data_latih):
    if not (paths.DATA / "test.csv").exists():
        return []
    _, data_uji = pisahkan_data(baca_csv("labeled.csv"))
    jawaban = baca_penilaian("test.csv", data_uji, lengkap=True)
    print(f"Sudah dinilai secara manual: {len(jawaban)} dari {len(data_uji)} komentar uji.")
    if len(jawaban) < len(data_uji) or len(jawaban) < 20:
        print("Penilaian belum lengkap. Semua komentar uji perlu dinilai, jumlahnya minimal 20.")
        return []
    if jawaban.label.nunique() < 2 or data_latih.label.nunique() < 2:
        print("Data latih dan data uji masing-masing harus memuat kedua kelas (0 dan 1).")
        return []

    # Lembar penilai tidak menampilkan video. Ambil kembali ID-nya untuk memeriksa pemisahan.
    jawaban["video_id"] = jawaban.cid.map(data_uji.set_index("cid").video_id)
    hasil = prediksi_semua(data_latih, jawaban, "label")
    return [dict(eval="human_test", model=nama, **hitung_metrik(jawaban.label, prediksi))
            for nama, prediksi in hasil.items()]


def evaluasi(data):
    ringkasan, per_fold = cross_validation(data)
    ringkasan.extend(evaluasi_manusia(data))
    return pd.DataFrame(ringkasan).round(4), per_fold


if __name__ == "__main__":
    print("Cross-validation membandingkan prediksi dengan label otomatis dari aturan.")
    hasil, per_fold = evaluasi(data_pengembangan())
    paths.ARTIFACTS.mkdir(exist_ok=True)
    per_fold.to_csv(paths.FOLDS, index=False)
    hasil.to_csv(paths.RESULTS, index=False)
    print(hasil[["eval", "model", "precision", "recall", "f1"]].to_string(index=False))
    print("Hasil tersimpan di artifacts/results.csv dan artifacts/folds.csv")
