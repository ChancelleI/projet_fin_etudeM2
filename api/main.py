import sys
import os
sys.path.insert(0, os.path.abspath("."))

from fastapi import FastAPI
from pydantic import BaseModel
from rag.rag_engine import rag
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv("config/.env")

# ── Initialisation FastAPI ────────────────────────────────────────────────────
app = FastAPI(
    title="CRM Intelligent RAG Assurance",
    description="API REST pour interroger le moteur RAG CRM Assurance",
    version="1.0.0"
)

# ── Connexion PostgreSQL ──────────────────────────────────────────────────────
engine = create_engine(
    f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
)

# ── Modèle de requête ─────────────────────────────────────────────────────────
class Question(BaseModel):
    question: str

# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/")
def accueil():
    return {"message": "CRM Intelligent RAG Assurance — API opérationnelle"}

@app.get("/health")
def health():
    return {
        "status": "ok",
        "services": {
            "api":      "running",
            "postgres": "running",
            "chromadb": "running",
            "ollama":   "running"
        }
    }

@app.post("/ask")
def poser_question(body: Question):
    """Pose une question au moteur RAG et retourne la réponse"""
    reponse = rag(body.question)
    return {
        "question": body.question,
        "reponse":  reponse
    }

@app.get("/clients")
def liste_clients():
    """Retourne la liste des clients depuis PostgreSQL"""
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT policy_number, insured_sex, insured_occupation, age, months_as_customer FROM clients LIMIT 20"
        )).fetchall()
    return {"clients": [dict(row._mapping) for row in rows]}

@app.get("/sinistres")
def liste_sinistres():
    """Retourne les derniers sinistres depuis PostgreSQL"""
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT policy_number, incident_date, incident_type, incident_severity, total_claim_amount, fraud_reported FROM sinistres ORDER BY incident_date DESC LIMIT 20"
        )).fetchall()
    return {"sinistres": [dict(row._mapping) for row in rows]}

@app.get("/sinistres/fraude")
def sinistres_fraude():
    """Retourne les sinistres suspects de fraude"""
    with engine.connect() as conn:
        rows = conn.execute(text(
            "SELECT policy_number, incident_date, incident_type, total_claim_amount FROM sinistres WHERE fraud_reported = TRUE"
        )).fetchall()
    return {"sinistres_fraude": [dict(row._mapping) for row in rows]}