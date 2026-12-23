"""Semua lokasi berkas dihitung dari folder proyek, di mana pun perintah dijalankan."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
MODEL = ARTIFACTS / "model.joblib"
RESULTS = ARTIFACTS / "results.csv"
FOLDS = ARTIFACTS / "folds.csv"
MODEL_MANUAL = ARTIFACTS / "model_manual.joblib"
HASIL_MANUAL = ARTIFACTS / "hasil_manual.csv"
FOLD_MANUAL = ARTIFACTS / "fold_manual.csv"


def model_demo():
    return MODEL_MANUAL if MODEL_MANUAL.exists() else MODEL
