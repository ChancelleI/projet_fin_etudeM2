import chromadb
from sqlalchemy import create_engine, text
from sentence_transformers import SentenceTransformer
import os
from dotenv import load_dotenv

load_dotenv("config/.env")

# Connexions
chroma = chromadb.HttpClient(host="localhost", port=8000)
engine = create_engine(
    f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
)

# Modèle d'embedding
model = SentenceTransformer("all-MiniLM-L6-v2")

# Collections ChromaDB
col_complaints    = chroma.get_or_create_collection("collection_complaints")
col_conversations = chroma.get_or_create_collection("collection_conversations")

def recherche_chromadb(question, n_results=3):
    """Recherche sémantique dans ChromaDB"""
    vecteur = model.encode(question).tolist()

    resultats = []
    for collection in [col_complaints, col_conversations]:
        res = collection.query(
            query_embeddings=[vecteur],
            n_results=n_results
        )
        if res["documents"]:
            for doc, meta in zip(res["documents"][0], res["metadatas"][0]):
                resultats.append({
                    "texte":  doc,
                    "source": meta.get("source", "inconnu")
                })
    return resultats

def recherche_postgres(question):
    """Récupère les données structurées pertinentes depuis PostgreSQL"""
    with engine.connect() as conn:
        # Récupère les 5 derniers sinistres
        sinistres = conn.execute(text("""
            SELECT s.policy_number, s.incident_date, s.incident_type,
                   s.incident_severity, s.total_claim_amount, s.fraud_reported
            FROM sinistres s
            ORDER BY s.incident_date DESC
            LIMIT 5
        """)).fetchall()

        resultats = []
        for row in sinistres:
            resultats.append(
                f"Sinistre — Police: {row[0]} | Date: {row[1]} | "
                f"Type: {row[2]} | Sévérité: {row[3]} | "
                f"Montant: {row[4]}$ | Fraude: {row[5]}"
            )
    return resultats

def retriever(question):
    """Combine ChromaDB + PostgreSQL et retourne le contexte complet"""
    print(f"\nQuestion : {question}")
    print("Recherche en cours...")

    # Recherche sémantique
    chunks    = recherche_chromadb(question)
    # Données structurées
    sinistres = recherche_postgres(question)

    contexte = {
        "chunks":    chunks,
        "sinistres": sinistres
    }

    print(f"Chunks trouvés    : {len(chunks)}")
    print(f"Sinistres trouvés : {len(sinistres)}")

    return contexte

if __name__ == "__main__":
    # Test rapide du retriever
    contexte = retriever("client insatisfait réclamation assurance")
    print("\n--- Chunks ChromaDB ---")
    for c in contexte["chunks"]:
        print(f"[{c['source']}] {c['texte'][:100]}...")
    print("\n--- Données PostgreSQL ---")
    for s in contexte["sinistres"]:
        print(s)