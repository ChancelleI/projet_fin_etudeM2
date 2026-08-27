import streamlit as st
import requests

# ── Configuration ─────────────────────────────────────────────────────────────
API_URL = "http://localhost:8080"

st.set_page_config(
    page_title="CRM Intelligent RAG Assurance",
    page_icon="🏦",
    layout="wide"
)

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🏦 CRM Intelligent — Assurance")
st.markdown("*Posez vos questions en langage naturel — Réponses basées sur les données réelles*")
st.divider()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("📊 Navigation")
    page = st.radio("Choisir une page", [
        "💬 Assistant RAG",
        "👥 Clients",
        "🚗 Sinistres",
        "⚠️ Fraudes"
    ])
    
    st.divider()
    st.markdown("**Stack technique**")
    st.markdown("- 🐍 Python · FastAPI")
    st.markdown("- 🔵 ChromaDB · PostgreSQL")
    st.markdown("- 🤖 Mistral 7B · LangChain")
    st.markdown("- 🐳 Docker Desktop")

# ── Page 1 : Assistant RAG ────────────────────────────────────────────────────
if page == "💬 Assistant RAG":
    st.header("💬 Assistant CRM Intelligent")
    st.markdown("Posez une question sur vos clients, sinistres ou réclamations.")
    
    # Exemples de questions
    st.markdown("**Questions suggérées :**")
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("Quels clients risquent de résilier ?"):
            st.session_state.question = "Quels clients risquent de résilier ?"
    with col2:
        if st.button("Résume les réclamations urgentes"):
            st.session_state.question = "Résume les réclamations des clients insatisfaits"
    with col3:
        if st.button("Sinistres graves récemment ?"):
            st.session_state.question = "Quels sont les sinistres les plus graves récemment ?"

    # Zone de saisie
    question = st.text_input(
        "Votre question :",
        value=st.session_state.get("question", ""),
        placeholder="Ex: Quels clients présentent un risque de résiliation ?"
    )

    if st.button("🔍 Interroger le RAG", type="primary"):
        if question:
            with st.spinner("🤖 Mistral analyse les données..."):
                try:
                    response = requests.post(
                        f"{API_URL}/ask",
                        json={"question": question}
                    )
                    data = response.json()
                    
                    st.success("✅ Réponse générée !")
                    st.markdown("### 📋 Réponse du système")
                    st.markdown(data["reponse"])
                    
                    with st.expander("📌 Détails de la requête"):
                        st.json(data)
                except Exception as e:
                    st.error(f"❌ Erreur : {e}")
        else:
            st.warning("⚠️ Veuillez saisir une question.")

# ── Page 2 : Clients ──────────────────────────────────────────────────────────
elif page == "👥 Clients":
    st.header("👥 Liste des Clients")
    
    with st.spinner("Chargement des clients..."):
        try:
            response = requests.get(f"{API_URL}/clients")
            data = response.json()
            clients = data["clients"]
            
            st.metric("Nombre de clients affichés", len(clients))
            st.dataframe(clients, use_container_width=True)
        except Exception as e:
            st.error(f"❌ Erreur : {e}")

# ── Page 3 : Sinistres ────────────────────────────────────────────────────────
elif page == "🚗 Sinistres":
    st.header("🚗 Historique des Sinistres")
    
    with st.spinner("Chargement des sinistres..."):
        try:
            response = requests.get(f"{API_URL}/sinistres")
            data = response.json()
            sinistres = data["sinistres"]
            
            st.metric("Sinistres affichés", len(sinistres))
            st.dataframe(sinistres, use_container_width=True)
        except Exception as e:
            st.error(f"❌ Erreur : {e}")

# ── Page 4 : Fraudes ──────────────────────────────────────────────────────────
elif page == "⚠️ Fraudes":
    st.header("⚠️ Sinistres Suspects de Fraude")
    
    with st.spinner("Chargement des fraudes..."):
        try:
            response = requests.get(f"{API_URL}/sinistres/fraude")
            data = response.json()
            fraudes = data["sinistres_fraude"]
            
            st.metric("Dossiers suspects", len(fraudes), delta="⚠️ À traiter")
            st.dataframe(fraudes, use_container_width=True)
        except Exception as e:
            st.error(f"❌ Erreur : {e}")