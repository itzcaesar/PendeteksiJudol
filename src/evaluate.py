"""Bandingkan metode dengan cross-validation per video dan penilaian manusia."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

import paths
from data import (BelumSiap, bagi_video, data_latih_manual, data_uji_manual,
                  kunci_teks, periksa_data_latih)
from judol import AMBANG, keputusan_akhir, label_aturan
from train import buat_model, latih_model, model_penelitian, versi_latih

MODEL_UTAMA = "Regresi logistik + 9 fitur + bobot video"
SISTEM = "Model + aturan konteks"


def prediksi_semua(data_latih, data_uji, *, model_utama=None):
    """Bandingkan aturan, empat model pembanding, model berbobot dan sistem akhir."""
    periksa_data_latih(data_latih)
    if not data_uji.checked.eq(1).all() or not data_uji.label.isin([0, 1]).all():
        raise ValueError("Evaluasi hanya menerima jawaban manual yang sudah disimpan.")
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
        model.fit(data_latih.text, data_latih.label)
        prediksi[nama] = model.predict(teks)

    if model_utama is None:
        model_utama = latih_model(data_latih)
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
    """Validasi silang hanya pada bagian pengembangan yang sudah dinilai manusia."""
    semua_prediksi = {}
    rincian = []
    for nomor, (indeks_latih, indeks_validasi) in enumerate(bagi_video(data, "label"), 1):
        data_latih = data.iloc[indeks_latih]
        validasi = data.iloc[indeks_validasi]
        print(f"Fold {nomor}/5 · {len(validasi)} teks validasi", flush=True)
        hasil = prediksi_semua(data_latih, validasi)

        for nama, prediksi in hasil.items():
            if nama not in semua_prediksi:
                semua_prediksi[nama] = np.zeros(len(data), dtype=int)
            semua_prediksi[nama][indeks_validasi] = prediksi
            metrik = hitung_metrik(validasi.label, prediksi)
            rincian.append(dict(fold=nomor, videos=validasi.video_id.nunique(),
                                train_size=len(data_latih), test_size=len(validasi),
                                eval="cv_manual", model=nama, **metrik))

    # F1 gabungan memakai semua komentar. Rata-rata F1 memberi tiap fold bobot sama.
    per_fold = pd.DataFrame(rincian)
    ringkasan = []
    for nama, prediksi in semua_prediksi.items():
        metrik = hitung_metrik(data.label, prediksi)
        f1 = per_fold.loc[per_fold.model == nama, "f1"]
        ringkasan.append(dict(eval="cv_manual", model=nama, **metrik,
                              f1_mean=f1.mean(), f1_std=f1.std(ddof=0)))
    return ringkasan, per_fold


def evaluasi_manusia(data_latih):
    # Tetapkan model sebelum membaca jawaban dari video uji.
    model = model_penelitian(data_latih)
    jawaban = data_uji_manual()
    hasil = prediksi_semua(data_latih, jawaban, model_utama=model)
    versi_uji = versi_latih(jawaban)
    return [dict(eval="human_test", model=nama, versi_uji=versi_uji,
                 **hitung_metrik(jawaban.label, prediksi))
            for nama, prediksi in hasil.items()]


def evaluasi(data):
    try:
        ringkasan, per_fold = cross_validation(data)
    except BelumSiap as masalah:
        print("Validasi silang belum tersedia.", masalah)
        ringkasan = []
        per_fold = pd.DataFrame(columns=["fold", "videos", "train_size", "test_size", "eval",
                                         "model", "precision", "recall", "f1", "tn", "fp", "fn", "tp"])
    try:
        ringkasan.extend(evaluasi_manusia(data))
    except BelumSiap as masalah:
        print("Uji akhir belum tersedia.", masalah)
    if not ringkasan:
        raise BelumSiap("Belum ada hasil evaluasi manual yang dapat ditampilkan.")
    hasil = pd.DataFrame(ringkasan).round(4)
    hasil["versi_latih"] = versi_latih(data)
    return hasil, per_fold


def simpan_evaluasi():
    hasil, per_fold = evaluasi(data_latih_manual())
    paths.ARTIFACTS.mkdir(exist_ok=True)
    per_fold.to_csv(paths.FOLD_MANUAL, index=False)
    hasil.to_csv(paths.HASIL_MANUAL, index=False)
    print(hasil[["eval", "model", "precision", "recall", "f1"]].to_string(index=False))
    print("Laporan manual tersimpan di artifacts/hasil_manual.csv dan artifacts/fold_manual.csv")


if __name__ == "__main__":
    try:
        simpan_evaluasi()
    except (ValueError, FileNotFoundError) as masalah:
        raise SystemExit(str(masalah))
