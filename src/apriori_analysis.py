"""Modul Market Basket Analysis menggunakan algoritma Apriori (mlxtend)."""

from typing import Tuple

import pandas as pd
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder

from src.config import DEFAULT_MIN_CONFIDENCE, DEFAULT_MIN_SUPPORT


def run_apriori_analysis(
    df: pd.DataFrame,
    min_support: float = DEFAULT_MIN_SUPPORT,
    min_confidence: float = DEFAULT_MIN_CONFIDENCE,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Menjalankan algoritma Apriori dan menghasilkan frequent itemsets serta aturan asosiasi.

    Returns:
        Tuple berisi (frequent_itemsets, rules_df).
    """
    transactions = df.groupby("ID_Transaksi")["Nama_barang"].apply(list).tolist()

    te = TransactionEncoder()
    te_ary = te.fit(transactions).transform(transactions)
    df_encoded = pd.DataFrame(te_ary, columns=te.columns_)

    frequent_itemsets = apriori(df_encoded, min_support=min_support, use_colnames=True)
    if frequent_itemsets.empty:
        return frequent_itemsets, pd.DataFrame()

    rules_df = association_rules(
        frequent_itemsets,
        metric="confidence",
        min_threshold=min_confidence,
    )
    if rules_df.empty:
        return frequent_itemsets, rules_df

    rules_df = rules_df.sort_values(
        by=["confidence", "lift"], ascending=[False, False]
    ).reset_index(drop=True)

    rules_df["antecedents_str"] = rules_df["antecedents"].apply(
        lambda items: ", ".join(sorted(list(items)))
    )
    rules_df["consequents_str"] = rules_df["consequents"].apply(
        lambda items: ", ".join(sorted(list(items)))
    )

    return frequent_itemsets, rules_df
