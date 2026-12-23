"""Semua lokasi berkas dihitung dari folder proyek, di mana pun perintah dijalankan."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
MODEL_MANUAL = ARTIFACTS / "model_manual.joblib"
HASIL_MANUAL = ARTIFACTS / "hasil_manual.csv"
FOLD_MANUAL = ARTIFACTS / "fold_manual.csv"
HASIL_AI = ARTIFACTS / "ai"
MODEL_AI = HASIL_AI / "model_ai.joblib"


def model_aktif():
    if MODEL_MANUAL.exists():
        return MODEL_MANUAL
    if MODEL_AI.exists():
        return MODEL_AI
    return None


def model_demo():
    berkas = model_aktif()
    if berkas is None:
        raise SystemExit("Model belum tersedia. Selesaikan menu 4 lalu latih model lewat menu 5.")
    return berkas
