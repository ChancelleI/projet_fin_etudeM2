import pandas as pd
import os
import re
from dotenv import load_dotenv

load_dotenv("config/.env")

RAW_TEXT  = os.getenv("RAW_TEXT",  "data/raw/text")
PROCESSED = os.getenv("PROCESSED", "data/processed")

# ── Paramètres chunking ───────────────────────────────────────────────────────
CHUNK_SIZE    = 300   # mots par chunk
CHUNK_OVERLAP = 50    # chevauchement

def nettoyer_texte(texte):
    if not isinstance(texte, str):
        return ""
    texte = re.sub(r'<[^>]+>', ' ', texte)       # supprimer balises HTML
    texte = re.sub(r'[^\w\s\.\,\!\?\-]', ' ', texte)  # caractères spéciaux
    texte = re.sub(r'\s+', ' ', texte)            # espaces multiples
    return texte.strip()

def chunker(texte, chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP):
    mots = texte.split()
    chunks = []
    i = 0
    while i < len(mots):
        chunk = " ".join(mots[i:i+chunk_size])
        if chunk:
            chunks.append(chunk)
        i += chunk_size - overlap
    return chunks

# ── DS2 — CFPB Complaints ─────────────────────────────────────────────────────
def traiter_ds2():
    print("Traitement DS2 — CFPB Complaints...")
    df = pd.read_csv(f"{RAW_TEXT}/CFPB_Consumer_Complaints_2024.csv")
    print(f"Lignes avant nettoyage : {len(df)}")

    # Supprimer lignes sans texte de réclamation
    df = df.dropna(subset=["consumer_complaint_narrative"])
    print(f"Lignes avec texte : {len(df)}")

    # Supprimer colonnes inutiles
    cols_suppr = ["tags", "consumer_disputed", "company_public_response"]
    df = df.drop(columns=[c for c in cols_suppr if c in df.columns])

    # Remplir valeurs manquantes
    df["subproduct"] = df["subproduct"].fillna("Unknown")
    df["subissue"]   = df["subissue"].fillna("Unknown")
    df["state"]      = df["state"].fillna("Unknown")
    df["zip_code"]   = df["zip_code"].fillna("Unknown")

    # Convertir date
    df["date_received"] = pd.to_datetime(df["date_received"], errors="coerce")

    # Nettoyer le texte
    df["consumer_complaint_narrative"] = df["consumer_complaint_narrative"].apply(nettoyer_texte)

    # Générer les chunks
    chunks_ds2 = []
    for _, row in df.iterrows():
        texte = row["consumer_complaint_narrative"]
        for chunk in chunker(texte):
            chunks_ds2.append({
                "source":   "cfpb_complaints",
                "text":     chunk,
                "product":  row.get("product", "Unknown"),
                "issue":    row.get("issue",   "Unknown"),
                "date":     str(row.get("date_received", "")),
            })

    df_chunks = pd.DataFrame(chunks_ds2)
    print(f"Chunks générés DS2 : {len(df_chunks)}")
    return df_chunks

# ── DS3 — Bitext Insurance ────────────────────────────────────────────────────
def traiter_ds3():
    print("\nTraitement DS3 — Bitext Insurance...")
    df = pd.read_csv(f"{RAW_TEXT}/bitext-insurance-llm-chatbot-training-dataset.csv")
    print(f"Lignes : {len(df)}")

    # Supprimer colonne tags
    df = df.drop(columns=["tags"], errors="ignore")

    # Créer colonne texte combinée instruction + response
    df["text"] = df["instruction"].fillna("") + " " + df["response"].fillna("")
    df["text"] = df["text"].apply(nettoyer_texte)

    # Générer les chunks
    chunks_ds3 = []
    for _, row in df.iterrows():
        texte = row["text"]
        for chunk in chunker(texte):
            chunks_ds3.append({
                "source":   "bitext_insurance",
                "text":     chunk,
                "intent":   row.get("intent",   "Unknown"),
                "category": row.get("category", "Unknown"),
                "date":     "",
            })

    df_chunks = pd.DataFrame(chunks_ds3)
    print(f"Chunks générés DS3 : {len(df_chunks)}")
    return df_chunks

# ── MAIN ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    os.makedirs(PROCESSED, exist_ok=True)

    chunks_ds2 = traiter_ds2()
    chunks_ds3 = traiter_ds3()

    # Fusionner et sauvegarder
    tous_chunks = pd.concat([chunks_ds2, chunks_ds3], ignore_index=True)
    tous_chunks.to_csv(f"{PROCESSED}/chunks_textuels.csv", index=False)

    print(f"\nTotal chunks générés : {len(tous_chunks)}")
    print(f"Sauvegardé dans data/processed/chunks_textuels.csv")
    print("ETL textuel terminé avec succès !")