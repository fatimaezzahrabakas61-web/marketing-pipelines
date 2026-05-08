import pandas as pd
from sqlalchemy import create_engine , types
from pathlib import Path
import numpy as np

DB_URL = "postgresql://postgres:postgres@warehouse_db:5432/warehouse_db"
# ==============================
# 1. CHARGEMENT DEPUIS POSTGRESQL (RAW)
# ==============================
def charger_donnees(engine):
    """
    Charge les données depuis la table raw.marketing_data dans PostgreSQL.
    """
    df = pd.read_sql("SELECT * FROM raw.marketing_data", engine)
    print(f"✅ Données chargées depuis raw.marketing_data : {df.shape[0]} lignes, {df.shape[1]} colonnes")
    return df


# ==============================
# 2. CONVERSION DES DATES
# ==============================
def convertir_dates(df, date_cols):
    """
    Convertit les colonnes de dates en datetime.
    errors='coerce' transforme les dates invalides en NaT (Not a Time).
    dayfirst=True pour gérer le format JJ/MM/AA.
    """
    for col in date_cols:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=True)
            nb_invalides = df[col].isna().sum()
            if nb_invalides > 0:
                print(f"   ⚠️  {col} : {nb_invalides} dates invalides converties en NaT")
    return df


# ==============================
# 3. NETTOYAGE MARKETING
# ==============================
def nettoyer_marketing(df):
    """
    Gère les valeurs manquantes dans les colonnes marketing.
    """
    # marketing_channel : valeurs manquantes → "Unknown"
    if "marketing_channel" in df.columns:
        nb_manquants = df["marketing_channel"].isna().sum()
        df["marketing_channel"] = df["marketing_channel"].fillna("Unknown")
        if nb_manquants > 0:
            print(f"   🔧 marketing_channel : {nb_manquants} valeurs manquantes → 'Unknown'")

    # converted : valeurs manquantes → False (booléen)
    if "converted" in df.columns:
        nb_manquants = df["converted"].isna().sum()
        df["converted"] = df["converted"].fillna(False).astype(bool)
        if nb_manquants > 0:
            print(f"   🔧 converted : {nb_manquants} valeurs manquantes → False")

    return df


# ==============================
# 4. LOGIQUE ABONNEMENT
# ==============================
def gerer_abonnement(df):
    """
    Gère les colonnes liées à l'abonnement.
    Les valeurs manquantes sont normales dans un funnel (utilisateurs non convertis).
    """
    # subscribing_channel : NaN → "Not Subscribed"
    if "subscribing_channel" in df.columns:
        nb_manquants = df["subscribing_channel"].isna().sum()
        df["subscribing_channel"] = df["subscribing_channel"].fillna("Not Subscribed")
        if nb_manquants > 0:
            print(f"   🔧 subscribing_channel : {nb_manquants} valeurs manquantes → 'Not Subscribed'")

    # is_retained : NaN → False
    if "is_retained" in df.columns:
        nb_manquants = df["is_retained"].isna().sum()
        df["is_retained"] = df["is_retained"].fillna(False).astype(bool)
        if nb_manquants > 0:
            print(f"   🔧 is_retained : {nb_manquants} valeurs manquantes → False")

    return df


# ==============================
# 5. STATUT ABONNEMENT (Feature Engineering)
# ==============================
def creer_statut_abonnement(df):
    """
    Crée subscription_status basée sur date_subscribed.
    Plus facile à filtrer/groupby qu'une date.
    """
    if "date_subscribed" in df.columns:
        df["subscription_status"] = df["date_subscribed"].apply(
            lambda x: "Subscribed" if pd.notnull(x) else "Not Subscribed"
        )
        print(f"   ✨ subscription_status créée")
    return df


# ==============================
# 6. STATUT RÉSILIATION (Feature Engineering)
# ==============================
def creer_statut_resiliation(df):
    """
    Crée cancellation_status avec logique cohérente :
    - Non abonné → "N/A"
    - Abonné sans date_canceled → "Active"
    - Abonné avec date_canceled → "Canceled"
    """
    if "date_subscribed" in df.columns and "date_canceled" in df.columns:
        def get_status(row):
            if pd.isnull(row["date_subscribed"]):
                return "N/A"
            return "Canceled" if pd.notnull(row["date_canceled"]) else "Active"

        df["cancellation_status"] = df.apply(get_status, axis=1)
        print(f"   ✨ cancellation_status créée")
    return df


# ==============================
# 7. NETTOYAGE AGE_GROUP
# ==============================
def nettoyer_age_group(df, colonne="age_group"):
    """
    Transforme les tranches d'âge en valeurs numériques exploitables.
    """
    if colonne not in df.columns:
        return df

    df[colonne] = df[colonne].astype(str)
    df[colonne] = df[colonne].str.replace(" years", "", regex=False)

    # Extraction des bornes avec regex
    df["age_min"] = df[colonne].str.extract(r"^(\d+)-")[0]
    df["age_max"] = df[colonne].str.extract(r"-(\d+)$")[0]

    # Cas spécial "55+"
    plus_mask = df[colonne].str.contains(r"\+", na=False, regex=True)
    if plus_mask.any():
        df.loc[plus_mask, "age_min"] = df.loc[plus_mask, colonne].str.extract(r"(\d+)")[0]
        df.loc[plus_mask, "age_max"] = 90
        print(f"   🔧 {plus_mask.sum()} valeurs '55+' traitées")

    # Conversion en numérique
    df["age_min"] = pd.to_numeric(df["age_min"], errors="coerce")
    df["age_max"] = pd.to_numeric(df["age_max"], errors="coerce")
    df["age_mean"] = (df["age_min"] + df["age_max"]) / 2

    print(f"   ✨ age_min, age_max, age_mean créées")
    return df





# ==============================
# 9. NETTOYAGE LANGUE
# ==============================
def nettoyer_langue(df):
    """
    Standardise les colonnes de langue (minuscules, sans espaces).
    """
    for col in ["language_displayed", "language_preferred"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.lower()
    return df


# ==============================
# 10. FEATURE ENGINEERING - TEMPS (NOUVEAU)
# ==============================
def feature_engineering_temps(df):
    """
    Crée des features temporelles pour l'analyse :
    - subscription_month : mois de l'abonnement (1-12)
    - subscription_year : année de l'abonnement
    - cancellation_flag : True si l'utilisateur a résilié
    - customer_lifetime_days : durée de vie client en jours
    """
    if "date_subscribed" in df.columns:
        # Mois et année de l'abonnement
        df["subscription_month"] = df["date_subscribed"].dt.month
        df["subscription_year"] = df["date_subscribed"].dt.year
        print(f"   ✨ subscription_month, subscription_year créées")

    if "date_canceled" in df.columns:
        # Flag de résiliation (True/False)
        df["cancellation_flag"] = df["date_canceled"].notna()
        print(f"   ✨ cancellation_flag créée")

    # Durée de vie client (jours entre abonnement et résiliation)
    if "date_subscribed" in df.columns and "date_canceled" in df.columns:
        mask = df["date_canceled"].notna() & df["date_subscribed"].notna()
        df.loc[mask, "customer_lifetime_days"] = (
            df.loc[mask, "date_canceled"] - df.loc[mask, "date_subscribed"]
        ).dt.days
        nb_calcules = mask.sum()
        if nb_calcules > 0:
            print(f"   ✨ customer_lifetime_days calculée pour {nb_calcules} clients")

    return df


# ==============================
# 11. CHARGEMENT DANS POSTGRESQL (ANALYTICS)
# ==============================
def charger_dans_warehouse(df, engine):
    """
    Charge le DataFrame nettoyé dans analytics.marketing_cleaned.
    Définit explicitement les types SQL pour optimiser la base.
    """
    dtype_mapping = {
        "user_id": types.VARCHAR(50),
        "date_served": types.DATE,
        "marketing_channel": types.VARCHAR(50),
        "variant": types.VARCHAR(50),
        "converted": types.BOOLEAN,
        "language_displayed": types.VARCHAR(20),
        "language_preferred": types.VARCHAR(20),
        "age_group": types.VARCHAR(20),
        "date_subscribed": types.DATE,
        "date_canceled": types.DATE,
        "subscribing_channel": types.VARCHAR(50),
        "is_retained": types.BOOLEAN,
        "subscription_status": types.VARCHAR(20),
        "cancellation_status": types.VARCHAR(20),
        "age_min": types.INTEGER,
        "age_max": types.INTEGER,
        "age_mean": types.FLOAT,
        "subscription_month": types.INTEGER,
        "subscription_year": types.INTEGER,
        "cancellation_flag": types.BOOLEAN,
        "customer_lifetime_days": types.INTEGER,
    }

    df.to_sql(
        "marketing_cleaned",
        engine,
        schema="analytics",
        if_exists="replace",
        index=False,
        dtype=dtype_mapping
    )

    print(f"\n💾 Table créée : analytics.marketing_cleaned")
    print(f"   {len(df)} lignes × {len(df.columns)} colonnes")
    return df


# ==============================
# PIPELINE PRINCIPAL
# ==============================
def pipeline_transform():
    """
    Orchestration complète : RAW → Cleaning → Feature Eng → ANALYTICS
    """
    print("=" * 60)
    print("🚀 PIPELINE DE TRANSFORMATION - RAW → ANALYTICS")
    print("=" * 60)

    # Connexion
    engine = create_engine(DB_URL)
    print(f"\n🔗 Connexion à {DB_URL}")

    # Étape 1 : Chargement depuis RAW
    print("\n📥 Étape 1 : Chargement depuis raw.marketing_data")
    df = charger_donnees(engine)

    # Étape 2 : Dates
    print("\n📅 Étape 2 : Conversion des dates")
    date_cols = ["date_served", "date_subscribed", "date_canceled"]
    df = convertir_dates(df, date_cols)

    # Étape 3 : Marketing
    print("\n📢 Étape 3 : Nettoyage marketing")
    df = nettoyer_marketing(df)

    # Étape 4 : Abonnement
    print("\n💳 Étape 4 : Gestion des abonnements")
    df = gerer_abonnement(df)

    # Étape 5 : Statuts
    print("\n✨ Étape 5 : Feature Engineering (statuts)")
    df = creer_statut_abonnement(df)
    df = creer_statut_resiliation(df)

    # Étape 6 : Age
    print("\n🎂 Étape 6 : Nettoyage des tranches d'âge")
    df = nettoyer_age_group(df)

    # Étape 7 : Langue
    print("\n🌐 Étape 7 : Standardisation des langues")
    df = nettoyer_langue(df)

   

    # Étape 9 : Features temporelles (NOUVEAU)
    print("\n📊 Étape 9 : Feature Engineering temporel")
    df = feature_engineering_temps(df)

    # Étape 10 : Chargement dans ANALYTICS
    print("\n💾 Étape 10 : Chargement dans analytics.marketing_cleaned")
    df = charger_dans_warehouse(df, engine)

    # Résumé final
    print("\n" + "=" * 60)
    print("📊 RÉSUMÉ DE LA TRANSFORMATION")
    print("=" * 60)
    print(f"\nColonnes finales ({len(df.columns)}) :")
    for i, col in enumerate(df.columns, 1):
        dtype = str(df[col].dtype)
        print(f"   {i:2d}. {col:<28} ({dtype})")

    print(f"\n📈 Valeurs manquantes restantes :")
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if len(missing) > 0:
        for col, val in missing.items():
            print(f"   • {col}: {val} ({val/len(df)*100:.1f}%)")
    else:
        print("   ✅ Aucune valeur manquante !")

    print("\n✅ Transformation terminée avec succès !")
    print("=" * 60)

    return df


# ==============================
# EXÉCUTION
# ==============================
if __name__ == "__main__":
    df_final = pipeline_transform()

    import os

    output_dir = "app/data/csv"
    os.makedirs(output_dir, exist_ok=True)

    output_path = f"{output_dir}/marketing_clean.csv"
    df_final.to_csv(output_path, index=False)

    print(f"CSV généré : {output_path}")