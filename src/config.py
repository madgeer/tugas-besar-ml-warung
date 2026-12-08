"""Konfigurasi terpusat untuk path file, data cleaning, dan hyperparameter model."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"

DATA_PATH = DATA_DIR / "data.csv"
MODEL_PATH = MODELS_DIR / "model.joblib"

# Mapping standarisasi typo / duplikat nama produk
PRODUCT_TYPO_MAPPING = {
    "Rokok Jarum Cokelat": "Rokok Jarum Coklat",
    "Rokok Jarim Coklat": "Rokok Jarum Coklat",
    "Jarum Super": "Rokok Jarum Super",
    "Rokok Super": "Rokok Jarum Super",
    "Rokok GGM": "Rokok Garam Merah",
    "Garam": "Rokok Garam Merah",
    "Gula Pasir Pasir": "Gula Pasir",
}

# Fitur model regresi Decision Tree
MODEL_FEATURES = ["barang_id", "bulan", "minggu_ke", "penjualan_bulan_lalu"]

# Hyperparameter Decision Tree Regressor
DT_PARAMS = {
    "max_depth": 3,
    "min_samples_split": 20,
    "random_state": 42,
}

CV_SPLITS = 5

# Default parameter Apriori
DEFAULT_MIN_SUPPORT = 0.02
DEFAULT_MIN_CONFIDENCE = 0.30
