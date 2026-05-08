import pandas as pd


def load_and_preprocess(file_path):
    """
    Charge le dataset nettoyé et applique les derniers traitements
    nécessaires pour Streamlit.
    """
    df = pd.read_csv(file_path)

    # Colonnes booléennes
    bool_cols = ["converted", "is_retained"]

    for col in bool_cols:
        if col in df.columns:
            df[col] = df[col].fillna(False).astype(bool)

    # Colonnes dates
    date_cols = ["date_served", "date_subscribed", "date_canceled"]

    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    # marketing_channel
    if "marketing_channel" in df.columns:
        df["marketing_channel"] = df["marketing_channel"].fillna("Unknown")

    # subscribing_channel
    if "subscribing_channel" in df.columns:
        df["subscribing_channel"] = df["subscribing_channel"].fillna(
            "Not Subscribed"
        )

    return df