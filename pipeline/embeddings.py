import pandas as pd
import chromadb
import os
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv("config/.env")

CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", 8000))
PROCESSED   = os.getenv("PROCESSED", "data/processed")

# Connexion ChromaDB
client = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT)

# Modèle d'embedding local
print("Chargement du modèle d'embedding...")
model = SentenceTransformer("all-MiniLM-L6-v2")
print("Modèle chargé !")

def charger_chromadb():
    print("\nLecture des chunks...")
    df = pd.read_csv(f"{PROCESSED}/chunks_textuels.csv")
    print(f"Total chunks à indexer : {len(df)}")

    # Créer les deux collections
    col_complaints    = client.get_or_create_collection("collection_complaints")
    col_conversations = client.get_or_create_collection("collection_conversations")

    # Séparer DS2 et DS3
    df_complaints    = df[df["source"] == "cfpb_complaints"].reset_index(drop=True)
    df_conversations = df[df["source"] == "bitext_insurance"].reset_index(drop=True)

    print(f"\nIndexation collection_complaints ({len(df_complaints)} chunks)...")
    charger_collection(col_complaints, df_complaints, "complaint")

    print(f"\nIndexation collection_conversations ({len(df_conversations)} chunks)...")
    charger_collection(col_conversations, df_conversations, "conversation")

    print("\nChargement ChromaDB terminé !")

def charger_collection(collection, df, prefix, batch_size=100):
    total = len(df)
    for i in range(0, total, batch_size):
        batch = df.iloc[i:i+batch_size]

        textes   = batch["text"].tolist()
        ids      = [f"{prefix}_{i+j}" for j in range(len(batch))]

        # Générer les embeddings
        embeddings = model.encode(textes, show_progress_bar=False).tolist()

        # Métadonnées
        metadatas = batch.drop(columns=["text"]).fillna("Unknown").to_dict(orient="records")

        # Ajouter dans ChromaDB
        collection.add(
            ids        = ids,
            embeddings = embeddings,
            documents  = textes,
            metadatas  = metadatas
        )

        print(f"  Batch {i//batch_size + 1}/{(total//batch_size)+1} indexé ({min(i+batch_size, total)}/{total})")

if __name__ == "__main__":
    charger_chromadb()
    print("\nEmbeddings générés et chargés dans ChromaDB avec succès !")