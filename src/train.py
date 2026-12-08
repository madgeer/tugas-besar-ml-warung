"""Script training dan evaluasi pipeline Decision Tree Regressor (5-Fold CV)."""

import argparse
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeRegressor

from src.config import CV_SPLITS, DATA_PATH, DT_PARAMS, MODEL_FEATURES, MODEL_PATH
from src.preprocessing import load_and_clean_data, prepare_regression_dataset


def build_pipeline() -> Pipeline:
    """Membangun pipeline StandardScaler + DecisionTreeRegressor."""
    return Pipeline(
        [
            ("scaler", StandardScaler()),
            ("regressor", DecisionTreeRegressor(**DT_PARAMS)),
        ]
    )


def train_and_save_model(
    data_path: Path = DATA_PATH,
    model_path: Path = MODEL_PATH,
) -> dict:
    """Melatih, mengevaluasi (5-Fold CV), dan menyimpan pipeline model ke disk."""
    df = load_and_clean_data(data_path)
    dataset, _ = prepare_regression_dataset(df)

    print(
        f"Dataset dimuat: {len(df)} baris transaksi, "
        f"{df['Nama_barang'].nunique()} produk unik, "
        f"{len(dataset)} baris agregasi mingguan."
    )

    X = dataset[MODEL_FEATURES].values
    y = dataset["jumlah_terjual"].values

    kf = KFold(n_splits=CV_SPLITS, shuffle=True, random_state=42)
    mae_scores = []

    for fold, (train_idx, test_idx) in enumerate(kf.split(X), 1):
        pipeline = build_pipeline()
        pipeline.fit(X[train_idx], y[train_idx])
        preds = pipeline.predict(X[test_idx])
        mae = mean_absolute_error(y[test_idx], preds)
        mae_scores.append(mae)
        print(f"Fold {fold} - MAE: {mae:.4f} unit")

    mean_mae = float(np.mean(mae_scores))
    print(f"\nRata-rata MAE ({CV_SPLITS}-Fold CV): {mean_mae:.4f} unit")

    final_pipeline = build_pipeline()
    final_pipeline.fit(X, y)

    model_path.parent.mkdir(parents=True, exist_ok=True)
    model_data = {
        "pipeline": final_pipeline,
        "features": MODEL_FEATURES,
        "mean_mae": mean_mae,
        "data_count": len(dataset),
    }
    joblib.dump(model_data, model_path)
    print(f"Model berhasil disimpan ke: {model_path}")
    return model_data


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Latih pipeline Decision Tree Regressor untuk prediksi stok mingguan."
    )
    parser.add_argument("--data", type=Path, default=DATA_PATH, help="Path ke dataset CSV.")
    parser.add_argument("--output", type=Path, default=MODEL_PATH, help="Path output model .joblib.")
    args = parser.parse_args()

    train_and_save_model(data_path=args.data, model_path=args.output)


if __name__ == "__main__":
    main()
