import chromadb
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
import requests

load_dotenv("config/.env")

# ── Connexions ────────────────────────────────────────────────────────────────
engine = create_engine(
    f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
)
chroma = chromadb.HttpClient(host="localhost", port=8000)

print("=" * 50)
print("VÉRIFICATION DE L'INFRASTRUCTURE")
print("=" * 50)

# ── 1. PostgreSQL ─────────────────────────────────────────────────────────────
print("\n📊 PostgreSQL :")
with engine.connect() as conn:
    nb_clients  = conn.execute(text("SELECT COUNT(*) FROM clients")).scalar()
    nb_sinistres = conn.execute(text("SELECT COUNT(*) FROM sinistres")).scalar()
    print(f"  Table clients   : {nb_clients} lignes")
    print(f"  Table sinistres : {nb_sinistres} lignes")

# ── 2. ChromaDB ───────────────────────────────────────────────────────────────
print("\n🔵 ChromaDB :")
col1 = chroma.get_or_create_collection("collection_complaints")
col2 = chroma.get_or_create_collection("collection_conversations")
print(f"  collection_complaints    : {col1.count()} chunks")
print(f"  collection_conversations : {col2.count()} chunks")

# ── 3. Ollama ─────────────────────────────────────────────────────────────────
print("\n🤖 Ollama :")
try:
    r = requests.get("http://localhost:11434/api/tags")
    modeles = [m["name"] for m in r.json().get("models", [])]
    print(f"  Modèles disponibles : {modeles}")
except:
    print("  ❌ Ollama non accessible")

print("\n" + "=" * 50)
print("Vérification terminée !")
print("=" * 50)