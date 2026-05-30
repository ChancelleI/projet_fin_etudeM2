import pandas as pd
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv

# Charger la configuration
load_dotenv("config/.env")

POSTGRES_USER     = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST     = os.getenv("POSTGRES_HOST")
POSTGRES_PORT     = os.getenv("POSTGRES_PORT")
POSTGRES_DB       = os.getenv("POSTGRES_DB")

engine = create_engine(
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

def nettoyer_claims():
    print("Lecture du fichier DS1...")
    df = pd.read_csv("data/raw/structured/insurance_claims.csv")
    print(f"Lignes avant nettoyage : {len(df)} | Colonnes : {df.shape[1]}")

    # 1 — Supprimer colonne _c39 (100% vide)
    if "_c39" in df.columns:
        df = df.drop(columns=["_c39"])
        print("Colonne _c39 supprimée")

    # 2 — Remplir les 91 valeurs manquantes de authorities_contacted
    df["authorities_contacted"] = df["authorities_contacted"].fillna("Unknown")
    print(f"Valeurs manquantes après nettoyage : {df.isnull().sum().sum()}")

    # 3 — Convertir les dates
    df["incident_date"]    = pd.to_datetime(df["incident_date"],    errors="coerce")
    df["policy_bind_date"] = pd.to_datetime(df["policy_bind_date"], errors="coerce")
    print("Dates converties")

    # 4 — Convertir fraud_reported en booléen
    df["fraud_reported"] = df["fraud_reported"].map({"Y": True, "N": False})
    print("fraud_reported converti en booléen")

    # 5 — Normaliser les noms de colonnes
    df.columns = df.columns.str.lower().str.strip()

    print(f"Lignes après nettoyage : {len(df)} | Colonnes : {df.shape[1]}")

    # Sauvegarde
    os.makedirs("data/processed", exist_ok=True)
    df.to_csv("data/processed/insurance_claims_clean.csv", index=False)
    print("Fichier nettoyé sauvegardé dans data/processed/")

    return df

def charger_postgres(df):
    print("\nChargement dans PostgreSQL...")

    with engine.connect() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS clients (
                policy_number VARCHAR(50) PRIMARY KEY,
                insured_sex VARCHAR(10),
                insured_education_level VARCHAR(50),
                insured_occupation VARCHAR(100),
                insured_relationship VARCHAR(50),
                months_as_customer INTEGER,
                age INTEGER
            )
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sinistres (
                id SERIAL PRIMARY KEY,
                policy_number VARCHAR(50),
                incident_date DATE,
                incident_type VARCHAR(100),
                incident_severity VARCHAR(50),
                total_claim_amount FLOAT,
                fraud_reported BOOLEAN,
                incident_state VARCHAR(50),
                incident_city VARCHAR(100),
                authorities_contacted VARCHAR(50)
            )
        """))
        conn.commit()

    # Chargement clients
    clients_cols = ["policy_number", "insured_sex", "insured_education_level",
                    "insured_occupation", "insured_relationship",
                    "months_as_customer", "age"]
    cols = [c for c in clients_cols if c in df.columns]
    df[cols].to_sql("clients", engine, if_exists="replace", index=False)
    print(f"Table clients : {len(df)} lignes")

    # Chargement sinistres
    sinistres_cols = ["policy_number", "incident_date", "incident_type",
                      "incident_severity", "total_claim_amount",
                      "fraud_reported", "incident_state",
                      "incident_city", "authorities_contacted"]
    cols = [c for c in sinistres_cols if c in df.columns]
    df[cols].to_sql("sinistres", engine, if_exists="replace", index=False)
    print(f"Table sinistres : {len(df)} lignes")

    print("Chargement PostgreSQL terminé !")

if __name__ == "__main__":
    df = nettoyer_claims()
    charger_postgres(df)
    print("\nETL structuré terminé avec succès !")