"""Semua lokasi berkas dihitung dari folder proyek, di mana pun perintah dijalankan."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
MODEL_MANUAL = ARTIFACTS / "model_manual.joblib"
HASIL_MANUAL = ARTIFACTS / "hasil_manual.csv"
FOLD_MANUAL = ARTIFACTS / "fold_manual.csv"


def model_demo():
    if not MODEL_MANUAL.exists():
        raise SystemExit("Model belum tersedia. Selesaikan menu 4 lalu latih model lewat menu 5.")
    return MODEL_MANUAL
