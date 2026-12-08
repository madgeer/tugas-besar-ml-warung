"""Fungsi pembersihan data (data cleaning) dan rekayasa fitur (feature engineering)."""

from pathlib import Path
from typing import Dict, Tuple

import pandas as pd

from src.config import DATA_PATH, PRODUCT_TYPO_MAPPING


def load_and_clean_data(csv_path: Path | str = DATA_PATH) -> pd.DataFrame:
    """Memuat dataset transaksi dan menerapkan pembersihan data standar."""
    df = pd.read_csv(csv_path)

    # 1. Konversi pemisah desimal koma menjadi titik pada kolom Jumlah
    df["Jumlah"] = df["Jumlah"].astype(str).str.replace(",", ".", regex=False)
    df["Jumlah"] = pd.to_numeric(df["Jumlah"], errors="coerce").fillna(0.0)

    # 2. Standarisasi typo nama produk & bedakan produk satuan 'Batang'
    df["Nama_barang"] = df["Nama_barang"].replace(PRODUCT_TYPO_MAPPING)
    batang_mask = df["Satuan"] == "Batang"
    df.loc[batang_mask, "Nama_barang"] = df.loc[batang_mask, "Nama_barang"] + " (batang)"

    # 3. Parsing fitur tanggal
    df["tanggal_parsed"] = pd.to_datetime(df["Tanggal"])
    df["tahun"] = df["tanggal_parsed"].dt.year
    df["bulan"] = df["tanggal_parsed"].dt.month
    df["hari"] = df["tanggal_parsed"].dt.day

    return df


def build_product_id_mapping(df: pd.DataFrame) -> Dict[str, int]:
    """Membangun pemetaan konsisten dari nama produk ke ID numerik (1-indexed)."""
    unique_items = df["Nama_barang"].unique()
    return {name: idx + 1 for idx, name in enumerate(unique_items)}


def prepare_regression_dataset(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Mengagregasi transaksi menjadi dataset penjualan mingguan beserta lag feature bulanan."""
    df_prep = df.copy()

    # Menentukan minggu ke berapa dalam bulan (1 s/d 5)
    df_prep["minggu_ke"] = (((df_prep["hari"] - 1) // 7) + 1).clip(1, 5)

    # Encoding nama barang menjadi ID numerik
    item_to_id = build_product_id_mapping(df_prep)
    df_prep["barang_id"] = df_prep["Nama_barang"].map(item_to_id)

    # Agregasi penjualan per minggu per produk
    dataset = (
        df_prep.groupby(["tahun", "bulan", "minggu_ke", "barang_id"])
        .agg(jumlah_terjual=("Jumlah", "sum"))
        .reset_index()
    )

    # Hitung total penjualan bulanan untuk lag feature (bulan sebelumnya)
    monthly_sales = (
        df_prep.groupby(["tahun", "bulan", "barang_id"])["Jumlah"]
        .sum()
        .reset_index()
        .rename(columns={"Jumlah": "penjualan_bulan_lalu"})
    )

    dataset["tahun_lalu"] = dataset["tahun"]
    dataset["bulan_lalu"] = dataset["bulan"] - 1

    jan_mask = dataset["bulan"] == 1
    dataset.loc[jan_mask, "tahun_lalu"] = dataset["tahun"] - 1
    dataset.loc[jan_mask, "bulan_lalu"] = 12

    dataset = pd.merge(
        dataset,
        monthly_sales,
        left_on=["tahun_lalu", "bulan_lalu", "barang_id"],
        right_on=["tahun", "bulan", "barang_id"],
        how="left",
        suffixes=("", "_temp"),
    )

    dataset.drop(
        columns=["tahun_temp", "bulan_temp", "tahun_lalu", "bulan_lalu"],
        errors="ignore",
        inplace=True,
    )
    dataset["penjualan_bulan_lalu"] = dataset["penjualan_bulan_lalu"].fillna(0.0)
    dataset = dataset.sort_values(
        by=["tahun", "bulan", "minggu_ke", "barang_id"]
    ).reset_index(drop=True)

    return dataset, item_to_id
