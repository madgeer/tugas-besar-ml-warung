"""Dashboard Streamlit untuk Prediksi Restock (Decision Tree) & Cross-Selling (Apriori)."""

from datetime import datetime

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from src.apriori_analysis import run_apriori_analysis
from src.config import DATA_PATH, DEFAULT_MIN_CONFIDENCE, DEFAULT_MIN_SUPPORT, MODEL_PATH
from src.preprocessing import build_product_id_mapping, load_and_clean_data

# 1. Konfigurasi Halaman Streamlit
st.set_page_config(
    page_title="Sistem Pendukung Keputusan - Toko Setia Ciawi",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 2. Custom CSS Styling
st.markdown(
    """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .premium-card {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #e9ecef;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.02);
        margin-bottom: 1rem;
    }

    h1, h2, h3 {
        color: #0f4c81;
    }

    .badge-ml {
        background-color: #e3faf2;
        color: #0ca678;
        padding: 0.3rem 0.6rem;
        border-radius: 6px;
        font-weight: 600;
        font-size: 12px;
        display: inline-block;
    }
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_data
def get_data() -> pd.DataFrame | None:
    if not DATA_PATH.exists():
        return None
    return load_and_clean_data(DATA_PATH)


@st.cache_resource
def get_model() -> dict | None:
    if not MODEL_PATH.exists():
        return None
    return joblib.load(MODEL_PATH)


df = get_data()
model_data = get_model()

# --- Sidebar Navigasi ---
st.sidebar.markdown(
    "<h2 style='text-align: center; color: #00CDFF;'>Toko Setia Ciawi</h2>",
    unsafe_allow_html=True,
)
st.sidebar.markdown(
    "<p style='text-align: center; color: #D9D9D9;'>Sistem Pendukung Keputusan Penjualan</p>",
    unsafe_allow_html=True,
)
st.sidebar.write("---")

menu = st.sidebar.radio(
    "Navigasi Menu",
    [
        "Dashboard & Dataset",
        "Prediksi Restock (Decision Tree)",
        "Rekomendasi Cross-Selling (Apriori)",
    ],
)

if df is None:
    st.error(
        f"File dataset `{DATA_PATH.name}` tidak ditemukan di `{DATA_PATH}`. "
        "Silakan pastikan file dataset tersedia terlebih dahulu."
    )
else:
    product_to_id = build_product_id_mapping(df)
    unique_products = list(product_to_id.keys())

    # --- MENU 1: DASHBOARD & DATASET ---
    if menu == "Dashboard & Dataset":
        st.title("Ringkasan Dataset Transaksi")
        st.markdown("Analisis deskriptif dataset historis penjualan Toko Setia Ciawi.")

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(
                f"""
            <div class="premium-card" style="text-align: center;">
                <span style="color: #666; font-size: 14px;">Total Baris Transaksi</span>
                <h2 style="margin: 0.5rem 0; color: #0f4c81;">{len(df):,} Baris</h2>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with col2:
            st.markdown(
                f"""
            <div class="premium-card" style="text-align: center;">
                <span style="color: #666; font-size: 14px;">Variasi Produk</span>
                <h2 style="margin: 0.5rem 0; color: #0f4c81;">{len(unique_products)} Jenis</h2>
            </div>
            """,
                unsafe_allow_html=True,
            )
        with col3:
            st.markdown(
                f"""
            <div class="premium-card" style="text-align: center;">
                <span style="color: #666; font-size: 14px;">Total Nota Transaksi</span>
                <h2 style="margin: 0.5rem 0; color: #0f4c81;">{df['ID_Transaksi'].nunique():,} Nota</h2>
            </div>
            """,
                unsafe_allow_html=True,
            )

        st.write("")
        st.markdown("### Preview Data Transaksi (`data/data.csv`)")
        st.dataframe(
            df[["ID_Transaksi", "Tanggal", "Nama_barang", "Jumlah", "Satuan"]].head(100),
            use_container_width=True,
        )

    # --- MENU 2: PREDIKSI RESTOCK (DECISION TREE) ---
    elif menu == "Prediksi Restock (Decision Tree)":
        st.title("Prediksi Penjualan & Rekomendasi Restock")
        st.markdown(
            "Gunakan model **Decision Tree Regressor** untuk memprediksi "
            "penjualan produk dan menghitung rekomendasi restock bulanan."
        )

        if model_data is None:
            st.warning(
                "Model `models/model.joblib` belum ditemukan. "
                "Jalankan `python -m src.train` terlebih dahulu untuk melatih dan menyimpan model."
            )
        else:
            col_in1, col_in2 = st.columns([1.5, 1])

            with col_in1:
                with st.container(border=True):
                    st.markdown("### Input Parameter Prediksi")

                    selected_product = st.selectbox("Pilih Produk", unique_products)

                    col_m, col_y = st.columns(2)
                    with col_m:
                        months = {
                            1: "Januari",
                            2: "Februari",
                            3: "Maret",
                            4: "April",
                            5: "Mei",
                            6: "Juni",
                            7: "Juli",
                            8: "Agustus",
                            9: "September",
                            10: "Oktober",
                            11: "November",
                            12: "Desember",
                        }
                        target_month = st.selectbox(
                            "Bulan Target",
                            list(months.keys()),
                            format_func=lambda x: months[x],
                            index=datetime.now().month % 12,
                        )
                    with col_y:
                        target_year = st.selectbox("Tahun Target", [2026, 2027])

                    col_s1, col_s2 = st.columns(2)
                    with col_s1:
                        sisa_stok = st.number_input(
                            "Sisa Stok Saat Ini (Fisik)", min_value=0.0, step=1.0, value=10.0
                        )
                    with col_s2:
                        safety_stock = st.number_input(
                            "Batas Stok Aman (Safety Stock)", min_value=0.0, step=5.0, value=20.0
                        )

                    predict_btn = st.button(
                        "Hitung Estimasi & Rekomendasi Restock", use_container_width=True
                    )

            with col_in2:
                with st.container(border=True):
                    st.markdown("### Informasi Model Terbaca (.joblib)")
                    st.write(f"- **Metrik Rata-rata Error (MAE):** `{model_data['mean_mae']:.4f} unit`")
                    st.write(f"- **Jumlah Data Latih:** `{model_data['data_count']} baris`")
                    st.write("- **Preprocessing:** `StandardScaler()` (Aktif)")
                    st.write("- **Estimator:** `DecisionTreeRegressor(max_depth=3, min_samples_split=20)`")
                    st.write("- **Sumber Model:** `models/model.joblib`")

            if predict_btn:
                prev_month = target_month - 1
                prev_year = target_year
                if prev_month == 0:
                    prev_month = 12
                    prev_year = target_year - 1

                product_sales = df[df["Nama_barang"] == selected_product]
                penjualan_bulan_lalu = product_sales[
                    (product_sales["tahun"] == prev_year) & (product_sales["bulan"] == prev_month)
                ]["Jumlah"].sum()

                barang_id = product_to_id[selected_product]
                pipeline = model_data["pipeline"]
                weekly_predictions = []

                for week in range(1, 6):
                    input_features = np.array(
                        [[barang_id, target_month, week, penjualan_bulan_lalu]]
                    )
                    pred = pipeline.predict(input_features)[0]
                    weekly_predictions.append(max(0.0, round(float(pred), 2)))

                total_prediksi = round(sum(weekly_predictions), 2)
                rekomendasi_beli = max(0.0, total_prediksi + safety_stock - sisa_stok)

                st.write("---")
                st.markdown(f"## Hasil Analisis: **{selected_product}**")

                col_c1, col_c2, col_c3 = st.columns(3)
                with col_c1:
                    st.metric("Estimasi Produk Laku (1 Bulan)", f"{total_prediksi} unit")
                with col_c2:
                    st.metric("Sisa Stok Fisik Saat Ini", f"{sisa_stok} unit")
                with col_c3:
                    st.metric("Safety Stock Diterapkan", f"{safety_stock} unit")

                st.write("")
                st.markdown("#### Detail Prediksi Mingguan:")
                df_weekly = pd.DataFrame(
                    {
                        "Minggu": [f"Minggu {i}" for i in range(1, 6)],
                        "Estimasi Jumlah Penjualan (Unit)": weekly_predictions,
                    }
                )
                st.dataframe(df_weekly, use_container_width=True, hide_index=True)

                if rekomendasi_beli > 0:
                    st.markdown(
                        f"""
                    <div style="background-color: #e3faf2; border-left: 6px solid #12b886; padding: 1.5rem; border-radius: 8px; margin-top: 1.5rem;">
                        <h3 style="color: #0ca678; margin-top: 0;">Rekomendasi Tindakan: PERLU PEMBELIAN STOK</h3>
                        <p style="font-size: 16px; margin-bottom: 0;">
                            Berdasarkan estimasi penjualan sebesar <strong>{total_prediksi} unit</strong> dan batas safety stock
                            <strong>{safety_stock} unit</strong>, dengan sisa stok fisik saat ini <strong>{sisa_stok} unit</strong>.<br>
                            Anda direkomendasikan untuk memesan ulang stok sebanyak:
                            <span style="font-size: 24px; font-weight: bold; color: #0ca678;"><br>BELI LAGI SEBANYAK: {rekomendasi_beli:.1f} UNIT</span>
                        </p>
                    </div>
                    """,
                        unsafe_allow_html=True,
                    )
                else:
                    st.markdown(
                        f"""
                    <div style="background-color: #e8f4fd; border-left: 6px solid #1971c2; padding: 1.5rem; border-radius: 8px; margin-top: 1.5rem;">
                        <h3 style="color: #1971c2; margin-top: 0;">Rekomendasi Tindakan: STOK MASIH AMAN</h3>
                        <p style="font-size: 16px; margin-bottom: 0;">
                            Sisa stok fisik saat ini (<strong>{sisa_stok} unit</strong>) masih mencukupi untuk memenuhi perkiraan penjualan
                            <strong>{total_prediksi} unit</strong> ditambah cadangan stok aman (<strong>{safety_stock} unit</strong>).<br>
                            <span style="font-weight: bold; color: #1971c2;">Anda tidak perlu melakukan pemesanan stok barang untuk bulan depan.</span>
                        </p>
                    </div>
                    """,
                        unsafe_allow_html=True,
                    )

    # --- MENU 3: REKOMENDASI CROSS-SELLING (APRIORI) ---
    elif menu == "Rekomendasi Cross-Selling (Apriori)":
        st.title("Rekomendasi Cross-Selling & Keranjang Belanja")
        st.markdown(
            "Menjalankan algoritma **Apriori** menggunakan library **`mlxtend`** "
            "untuk menemukan aturan asosiasi produk."
        )

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            min_support = st.slider(
                "Batas Minimal Support",
                min_value=0.01,
                max_value=0.10,
                value=DEFAULT_MIN_SUPPORT,
                step=0.01,
                help="Frekuensi minimal kemunculan kombinasi produk dalam seluruh transaksi.",
            )
        with col_p2:
            min_confidence = st.slider(
                "Batas Minimal Confidence",
                min_value=0.10,
                max_value=1.00,
                value=DEFAULT_MIN_CONFIDENCE,
                step=0.05,
                help="Tingkat keyakinan aturan asosiasi (jika beli A, berapa peluang beli B).",
            )

        with st.spinner("Menghitung aturan asosiasi Apriori..."):
            frequent_itemsets, rules_df = run_apriori_analysis(
                df, min_support=min_support, min_confidence=min_confidence
            )

            if frequent_itemsets.empty:
                st.warning(
                    "Tidak ada frequent itemset yang terbentuk dengan batas Support saat ini. "
                    "Silakan turunkan nilainya."
                )
            elif rules_df.empty:
                st.warning("Tidak ada aturan asosiasi yang memenuhi batas Confidence saat ini.")
            else:
                st.write("")
                st.markdown(f"### Aturan Asosiasi Terbentuk ({len(rules_df)} Rules)")

                display_df = rules_df[
                    ["antecedents_str", "consequents_str", "support", "confidence", "lift"]
                ].copy()
                display_df.columns = [
                    "Jika Pelanggan Membeli (Antecedent)",
                    "Maka Juga Membeli (Consequent)",
                    "Nilai Support",
                    "Nilai Confidence",
                    "Lift Ratio",
                ]
                display_df["Nilai Support"] = display_df["Nilai Support"].apply(
                    lambda x: f"{x * 100:.1f}%"
                )
                display_df["Nilai Confidence"] = display_df["Nilai Confidence"].apply(
                    lambda x: f"{x * 100:.1f}%"
                )
                display_df["Lift Ratio"] = display_df["Lift Ratio"].apply(lambda x: f"{x:.2f}")

                st.dataframe(display_df, use_container_width=True, hide_index=True)

                st.write("")
                st.markdown("### Simulasi Rekomendasi Kasir (Cross-Selling)")
                st.markdown(
                    "Pilih produk yang sedang dibeli oleh pelanggan untuk memicu rekomendasi item tambahan:"
                )

                input_product = st.selectbox("Produk yang Dibeli Pelanggan", unique_products)
                recs = rules_df[rules_df["antecedents_str"] == input_product]

                if not recs.empty:
                    st.markdown(f"##### **Rekomendasi Produk Pelengkap untuk '{input_product}':**")
                    for _, r in recs.iterrows():
                        confidence_pct = r["confidence"] * 100
                        st.info(
                            f"Rekomendasikan: **{r['consequents_str']}** "
                            f"(Tingkat Keyakinan/Confidence: **{confidence_pct:.1f}%** | Lift: **{r['lift']:.2f}**)"
                        )
                else:
                    st.warning(
                        f"Tidak ada rekomendasi pelengkap yang kuat untuk '{input_product}' "
                        "pada konfigurasi support/confidence saat ini."
                    )
