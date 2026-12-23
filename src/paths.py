"""Semua lokasi berkas dihitung dari folder proyek, di mana pun perintah dijalankan."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
MODEL = ARTIFACTS / "model.joblib"
RESULTS = ARTIFACTS / "results.csv"
FOLDS = ARTIFACTS / "folds.csv"
