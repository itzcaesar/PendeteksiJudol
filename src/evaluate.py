"""Bandingkan metode dengan cross-validation per video dan penilaian manusia."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC

import paths
from data import (BelumSiap, bagi_video, data_latih_manual, data_uji_manual,
                  kunci_teks, memakai_ai, periksa_data_latih)
from judol import AMBANG, keputusan_akhir, label_aturan
from train import bobot_video, buat_model, latih_model, model_penelitian, versi_latih, versi_rancangan

MODEL_AWAL = "Regresi logistik + 9 fitur + bobot video"
MODEL_UTAMA = "Regresi berbobot + C pilihan"
SISTEM = "Model + aturan konteks"


def periksa_pemisahan(data_latih, data_uji):
    periksa_data_latih(data_latih)
    if memakai_ai(data_latih):
        if not memakai_ai(data_uji):
            raise ValueError("Validasi AI hanya boleh menggunakan label AI pengembangan.")
        periksa_data_latih(data_uji)
    elif "sumber" in data_uji or not data_uji.checked.eq(1).all() or not data_uji.label.isin([0, 1]).all():
        raise ValueError("Evaluasi hanya menerima jawaban manual yang sudah disimpan.")
    if data_latih.cid.isin(data_uji.cid).any():
        raise ValueError("Ada ID komentar yang masuk ke data latih sekaligus data evaluasi.")
    if data_latih.video_id.isin(data_uji.video_id).any():
        raise ValueError("Ada video yang masuk ke data latih sekaligus data evaluasi.")
    if data_latih.text.map(kunci_teks).isin(data_uji.text.map(kunci_teks)).any():
        raise ValueError("Ada teks yang sama setelah normalisasi di kedua kelompok.")


def prediksi_utama(model, teks):
    skor = model.predict_proba(teks)[:, 1]
    return {
        MODEL_UTAMA: (skor >= AMBANG).astype(int),
        SISTEM: [keputusan_akhir(t, s)[0] for t, s in zip(teks, skor)],
    }


def prediksi_semua(data_latih, validasi, model_utama):
    """Ukur pembanding dan model terpilih pada video yang sama."""
    periksa_pemisahan(data_latih, validasi)
    model_pembanding = {
        "Naive Bayes": buat_model(MultinomialNB(alpha=0.1), pakai_fitur=False),
        "SVM linear": buat_model(LinearSVC(class_weight="balanced", random_state=42), pakai_fitur=False),
        "Regresi logistik": buat_model(pakai_fitur=False),
        "Naive Bayes + 9 fitur": buat_model(MultinomialNB(alpha=0.1)),
        "SVM linear + 9 fitur": buat_model(LinearSVC(class_weight="balanced", random_state=42)),
        "Regresi logistik + 9 fitur": buat_model(),
        MODEL_AWAL: buat_model(),
    }
    teks = validasi.text
    prediksi = {"Aturan": teks.map(label_aturan).to_numpy()}
    hasil_latih = prediksi_utama(model_utama, data_latih.text)
    for nama, model in model_pembanding.items():
        opsi = {}
        if nama == MODEL_AWAL:
            opsi["logisticregression__sample_weight"] = bobot_video(data_latih, "label")
        model.fit(data_latih.text, data_latih.label, **opsi)
        hasil_latih[nama] = model.predict(data_latih.text)
        prediksi[nama] = model.predict(teks)

    prediksi.update(prediksi_utama(model_utama, teks))
    return prediksi, hasil_latih


def hitung_metrik(acuan, prediksi):
    tn, fp, fn, tp = confusion_matrix(acuan, prediksi, labels=[0, 1]).ravel()
    precision, recall, f1, _ = precision_recall_fscore_support(
        acuan, prediksi, average="binary", zero_division=0
    )
    return dict(precision=precision, recall=recall, f1=f1, tn=tn, fp=fp, fn=fn, tp=tp)


def cross_validation(data):
    """Gunakan satu sumber label untuk semua fold pengembangan."""
    eksperimen = "cv_ai" if memakai_ai(data) else "cv_manual"
    semua_prediksi = {}
    rincian = []
    pembagian = bagi_video(data)
    cakupan = np.zeros(len(data), dtype=int)
    for nomor, (indeks_latih, indeks_validasi) in enumerate(pembagian, 1):
        data_latih = data.iloc[indeks_latih]
        validasi = data.iloc[indeks_validasi]
        cakupan[indeks_validasi] += 1
        print(f"Fold {nomor}/{len(pembagian)} · {len(validasi)} teks validasi", flush=True)
        model = latih_model(data_latih)
        hasil, hasil_latih = prediksi_semua(data_latih, validasi, model)

        for nama, prediksi in hasil.items():
            if nama not in semua_prediksi:
                semua_prediksi[nama] = np.zeros(len(data), dtype=int)
            semua_prediksi[nama][indeks_validasi] = prediksi
            metrik = hitung_metrik(validasi.label, prediksi)
            if nama in (MODEL_UTAMA, SISTEM):
                metrik.update(C=model[-1].C, fold_internal=model.jumlah_fold_internal_)
            if nama in hasil_latih:
                f1_latih = hitung_metrik(data_latih.label, hasil_latih[nama])["f1"]
                metrik.update(f1_latih=f1_latih, selisih_f1=f1_latih - metrik["f1"])
            rincian.append(dict(fold=nomor, videos=validasi.video_id.nunique(),
                                train_size=len(data_latih), test_size=len(validasi),
                                eval=eksperimen, model=nama, **metrik))

    if not (cakupan == 1).all():
        raise ValueError("Setiap komentar harus mendapat tepat satu prediksi validasi.")
    # F1 gabungan memakai semua komentar. Rata-rata F1 memberi tiap fold bobot sama.
    per_fold = pd.DataFrame(rincian)
    ringkasan = []
    for nama, prediksi in semua_prediksi.items():
        metrik = hitung_metrik(data.label, prediksi)
        f1 = per_fold.loc[per_fold.model == nama, "f1"]
        ringkasan.append(dict(eval=eksperimen, model=nama, **metrik,
                              f1_mean=f1.mean(), f1_std=f1.std(ddof=0)))
    return ringkasan, per_fold


def hasil_uji_tersimpan(data_latih):
    """Notebook hanya menampilkan laporan yang sudah dihitung melalui menu 7."""
    periksa_data_latih(data_latih, khusus_manual=True)
    if not paths.HASIL_MANUAL.exists():
        return None
    laporan = pd.read_csv(paths.HASIL_MANUAL)
    uji = laporan[laporan["eval"] == "human_test"]
    if uji.empty:
        return None
    if not (uji.versi_latih.eq(versi_latih(data_latih)).all()
            and uji.versi_rancangan.eq(versi_rancangan()).all()
            and uji.versi_uji.eq(versi_latih(data_uji_manual())).all()):
        raise ValueError("Data atau rancangan berubah setelah hasil uji dibuka. "
                         "Gunakan video uji baru untuk penelitian berikutnya.")
    return uji.set_index("model")


def evaluasi_manusia(data_latih):
    # Jangan memilih algoritma dengan membandingkan kandidat pada data uji.
    tersimpan = hasil_uji_tersimpan(data_latih)
    if tersimpan is not None:
        return tersimpan.reset_index().to_dict("records")
    if not paths.MODEL_MANUAL.exists():
        raise BelumSiap("Tetapkan model manual lewat menu 5 sebelum membuka hasil uji.")
    model = model_penelitian(data_latih)
    jawaban = data_uji_manual()
    periksa_pemisahan(data_latih, jawaban)
    hasil = prediksi_utama(model, jawaban.text)
    versi_uji = versi_latih(jawaban)
    return [dict(eval="human_test", model=nama, versi_uji=versi_uji,
                 **hitung_metrik(jawaban.label, prediksi))
            for nama, prediksi in hasil.items()]


def evaluasi(data):
    periksa_data_latih(data, khusus_manual=True)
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
        if paths.HASIL_MANUAL.exists() and pd.read_csv(paths.HASIL_MANUAL)["eval"].eq("human_test").any():
            raise BelumSiap("Laporan akhir sudah ada. Periksa perubahan pada data uji.") from masalah
        print("Uji akhir belum tersedia.", masalah)
    if not ringkasan:
        raise BelumSiap("Belum ada hasil evaluasi manual yang dapat ditampilkan.")
    hasil = pd.DataFrame(ringkasan).round(4)
    hasil["versi_latih"] = versi_latih(data)
    hasil["versi_rancangan"] = versi_rancangan()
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
