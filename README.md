# CRM Intelligent basé sur une Architecture RAG
### Analyse des Interactions Clients & Aide à la Décision — Secteur Assurance
> Master 2 Data Engineering — 2025/2026

---

## 📋 Description

Ce projet implémente un CRM intelligent basé sur une architecture RAG (Retrieval-Augmented Generation) permettant à un conseiller CRM du secteur de l'assurance d'interroger l'historique des interactions clients en langage naturel et d'obtenir des recommandations d'aide à la décision en temps réel.

---

## 🛠️ Stack Technique

| Technologie | Rôle |
|---|---|
| Python 3.11 | Langage principal |
| LangChain | Orchestration du pipeline RAG |
| Mistral 7B (Ollama) | LLM local — génération des réponses |
| ChromaDB | Vector store — recherche sémantique |
| PostgreSQL 15 | Base relationnelle — données structurées |
| FastAPI | API REST — exposition du moteur RAG |
| Streamlit | Interface conseiller CRM |
| Docker Desktop | Conteneurisation de toute la stack |

---

## ✅ Prérequis

Avant de lancer le projet, assure-toi d'avoir installé :

- [Docker Desktop](https://www.docker.com/products/docker-desktop)
- [Python 3.11](https://www.python.org/downloads/release/python-3119/)
- [VS Code](https://code.visualstudio.com/)

---

## 🚀 Installation et Lancement
> Les identifiants PostgreSQL du `docker-compose.yml` (admin / admin123) sont des valeurs de démonstration pour un usage local uniquement.
> Pour la configuration, copiez `config/.env.example` vers `config/.env`.

### Étape 1 — Cloner le projet

```bash
git clone <url-du-projet>
cd projet_fin_etude
```

### Étape 2 — Installer les dépendances Python

```bash
pip install pandas sqlalchemy psycopg2-binary chromadb langchain langchain-community sentence-transformers ollama python-dotenv fastapi uvicorn streamlit
```

### Étape 3 — Lancer les services Docker

```bash
docker-compose up -d
```

### Étape 4 — Télécharger le modèle Mistral

```bash
docker exec -it crm_ollama ollama pull mistral
```

### Étape 5 — Lancer le pipeline d'ingestion

```bash
# ETL données structurées → PostgreSQL
py pipeline/etl_structured.py

# ETL données textuelles → chunks
py pipeline/etl_text.py

# Génération embeddings → ChromaDB
py pipeline/embeddings.py

# Vérification
py pipeline/verif.py
```

### Étape 6 — Lancer l'API FastAPI

```bash
py -m uvicorn api.main:app --reload --port 8080
```

### Étape 7 — Lancer l'interface Streamlit

```bash
py -m streamlit run interface/app.py
```

---

## 🌐 Accès aux Services

| Service | URL |
|---|---|
| Interface conseiller | http://localhost:8501 |
| API REST | http://localhost:8080 |
| Documentation Swagger | http://localhost:8080/docs |
| ChromaDB | http://localhost:8000 |

---

## 📁 Structure du Projet

projet_fin_etude/
├── data/
│ ├── raw/
│ │ ├── structured/ # DS1 — insurance_claims.csv
│ │ └── text/ # DS2 — CFPB · DS3 — Bitext
│ └── processed/ # Données nettoyées
├── pipeline/
│ ├── etl_structured.py # ETL données structurées
│ ├── etl_text.py # ETL données textuelles
│ ├── embeddings.py # Génération embeddings
│ └── verif.py # Vérification infrastructure
├── rag/
│ ├── retriever.py # Retriever ChromaDB + PostgreSQL
│ ├── llm.py # Connexion Mistral via Ollama
│ ├── prompt.py # Prompt engineering
│ └── rag_engine.py # Moteur RAG complet
├── api/
│ └── main.py # API FastAPI
├── interface/
│ └── app.py # Interface Streamlit
├── config/
│ └── .env # Configuration
├── notebooks/ # Analyse exploratoire
├── docker-compose.yml # Orchestration Docker
├── Dockerfile.api # Container API
├── Dockerfile.interface # Container Interface
└── README.md # Ce fichier


---

## 💬 Utilisation

### Via l'interface Streamlit
1. Ouvre http://localhost:8501
2. Clique sur **Assistant RAG**
3. Pose ta question en français
4. Clique sur **Interroger le RAG**

### Via l'API directement
```bash
curl -X POST http://localhost:8080/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Quels clients risquent de résilier ?"}'
```

### Via le terminal
```bash
py rag/rag_engine.py
```

---

## 📊 Résultats

| Indicateur | Résultat |
|---|---|
| Chunks indexés dans ChromaDB | 39 237 |
| Lignes clients dans PostgreSQL | 1 000 |
| Cas d'usage CRM validés | 6 / 6 |
| Services Docker | 5 containers |
| Déploiement | 100% local — sans cloud |

---

## 👤 Auteur

**Chancelle Icare Kenkem Fongang**
Master 2 Data Engineering — 2025/2026
