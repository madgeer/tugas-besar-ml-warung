# 🏪 Sistem Pendukung Keputusan Penjualan & Manajemen Stok (Toko Setia Ciawi)

> **Analisis Pola Pembelian Konsumen Menggunakan Algoritma Apriori & Prediksi Penjualan Menggunakan Decision Tree Regressor**

Repositori ini berisi implementasi pipeline *Machine Learning* dan dashboard web interaktif berbasis **Streamlit** untuk membantu pemilik toko kelontong **Toko Setia Ciawi** dalam memprediksi kebutuhan restock barang serta menyusun strategi *cross-selling* di kasir berdasarkan data transaksi historis.

---

## ✨ Fitur Utama

1. **Dashboard Ringkasan Dataset:** Visualisasi statistik deskriptif data transaksi riil (`467` baris transaksi, `292` nota, `95` variasi produk).
2. **Prediksi Penjualan & Rekomendasi Restock (*Decision Tree Regressor*):** Memprediksi estimasi penjualan mingguan hingga 1 bulan ke depan dan menghitung rekomendasi jumlah restock otomatis berbasis *Safety Stock* serta sisa stok fisik.
3. **Analisis Keranjang Belanja & Cross-Selling (*Apriori*):** Menemukan aturan asosiasi produk (*Market Basket Analysis*) dengan parameter `min_support` dan `min_confidence` interaktif, dilengkapi simulasi rekomendasi produk pelengkap di kasir.

---

## 🛠️ Arsitektur & Hasil Evaluasi Model

### 1. Supervised Learning — Prediksi Penjualan Mingguan
* **Pipeline:** `StandardScaler` ➔ `DecisionTreeRegressor(max_depth=3, min_samples_split=20, random_state=42)`
* **Fitur Input:** `barang_id`, `bulan`, `minggu_ke` (1–5), dan `penjualan_bulan_lalu` (*lag feature*).
* **Dataset Teragregasi:** `202` baris penjualan mingguan per produk.
* **Evaluasi (5-Fold Cross Validation):** Rata-rata **MAE = 3.11 unit/minggu** (`3.1083`).

### 2. Unsupervised Learning — Market Basket Analysis
* **Algoritma:** `Apriori` & `Association Rules` (`mlxtend`).
* **Konfigurasi Default:** `min_support = 0.02` (2%), `min_confidence = 0.30` (30%).
* **Hasil:** Menghasilkan `26` *frequent itemsets* dan `10` aturan asosiasi kuat (confidence hingga **100%**, lift ratio hingga **31.29**).

### 3. Pembersihan Data (*Data Cleaning*)
Dikelola secara terpusat di [`src/preprocessing.py`](src/preprocessing.py):
* Normalisasi pemisah desimal koma ke titik pada kolom `Jumlah` (contoh: `3,25` ➔ `3.25`).
* Standarisasi label produk duplikat/typo (contoh: `Rokok Jarum Cokelat` & `Rokok Jarim Coklat` ➔ `Rokok Jarum Coklat`).
* Pemisahan produk satuan eceran (`Batang`) agar tidak tercampur dengan satuan bungkus.

---

## 📂 Struktur Direktori

```text
tugas-besar/
├── app.py                        # Aplikasi dashboard interaktif Streamlit
├── requirements.txt              # Daftar dependensi Python
├── README.md                     # Dokumentasi proyek
├── .gitignore                    # Aturan pengecualian file Git
│
├── data/
│   └── data.csv                  # Dataset historis transaksi kasir
│
├── models/
│   └── model.joblib              # Pipeline model Decision Tree terlatih
│
├── notebooks/
│   ├── 01_decision_tree.ipynb    # Eksplorasi & pemodelan Decision Tree
│   ├── 02_apriori.ipynb          # Eksplorasi & analisis aturan asosiasi Apriori
│   └── full_analysis.ipynb       # Notebook analisis gabungan lengkap
│
└── src/
    ├── __init__.py
    ├── config.py                 # Konfigurasi path, mapping, & hyperparameter
    ├── preprocessing.py          # Data cleaning & feature engineering
    ├── apriori_analysis.py       # Modul Market Basket Analysis (Apriori)
    └── train.py                  # Script CLI training & evaluasi model
```

---

## 💻 Instalasi & Cara Menjalankan

### 1. Prasyarat
Pastikan **Python 3.10+** sudah terinstal. Disarankan menggunakan virtual environment:

```bash
python -m venv .venv
# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate
```

### 2. Instalasi Dependensi
```bash
pip install -r requirements.txt
```

### 3. Melatih Ulang Model (Opsional)
Model terlatih sudah tersedia di `models/model.joblib`. Untuk melatih ulang pipeline dan mengevaluasi skor 5-Fold CV:

```bash
python -m src.train
```

### 4. Menjalankan Dashboard Streamlit
```bash
streamlit run app.py
```
Buka browser pada alamat **`http://localhost:8501`**.
