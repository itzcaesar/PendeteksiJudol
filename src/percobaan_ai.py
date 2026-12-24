"""Latih model sementara dan ukur kesesuaian dengan anotasi AI per video."""
import joblib
import pandas as pd
from threadpoolctl import threadpool_limits

import paths
from audit import kurva_belajar
from data import data_latih_ai
from evaluate import SISTEM, cross_validation
from train import latih_model, versi_latih, versi_rancangan


def jalankan():
    data = data_latih_ai()
    print(f"{len(data)} label AI dari {data.video_id.nunique()} video pengembangan.")
    print(f"Positif {data.label.sum()}, negatif {data.label.eq(0).sum()}, "
          f"perlu ditinjau {data.perlu_tinjau.sum()}.")

    with threadpool_limits(limits=1):
        ringkasan, fold = cross_validation(data)
        kurva = kurva_belajar(data, fold)
        # Model demo dilatih setelah validasi, dengan seluruh komentar berlabel AI.
        model = latih_model(data)

    model.sumber_label_ = "AI"
    model.versi_latih_ = versi_latih(data)
    model.versi_rancangan_ = versi_rancangan()
    hasil = pd.DataFrame(ringkasan)
    hasil["accuracy"] = (hasil.tp + hasil.tn) / len(data)
    paths.HASIL_AI.mkdir(parents=True, exist_ok=True)
    hasil.to_csv(paths.HASIL_AI / "hasil.csv", index=False)
    fold.to_csv(paths.HASIL_AI / "fold.csv", index=False)
    kurva.to_csv(paths.HASIL_AI / "kurva.csv", index=False)
    sementara = paths.MODEL_AI.with_suffix(".tmp")
    joblib.dump(model, sementara)
    sementara.replace(paths.MODEL_AI)
    print(hasil[["model", "precision", "recall", "f1", "accuracy", "tn", "fp", "fn", "tp"]]
          .round(4).to_string(index=False))
    print(fold.loc[fold.model == SISTEM, ["fold", "fold_internal", "C", "test_size", "f1_latih", "f1", "fp", "fn", "tp"]]
          .round(4).to_string(index=False))
    print(f"Model demo memakai C = {model[-1].C} dari {model.jumlah_fold_internal_} fold internal.")
    print("Hasil sementara terhadap label AI tersimpan di artifacts/ai/.")


if __name__ == "__main__":
    try:
        jalankan()
    except (ValueError, FileNotFoundError) as masalah:
        raise SystemExit(str(masalah))
