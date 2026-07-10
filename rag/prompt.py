def construire_prompt(question, contexte):
    """
    Assemble la question + le contexte récupéré
    en un prompt structuré pour Mistral
    """

    # Formater les chunks ChromaDB
    chunks_text = ""
    for i, chunk in enumerate(contexte["chunks"], 1):
        chunks_text += f"\n[Source {i} — {chunk['source']}]\n{chunk['texte']}\n"

    # Formater les données PostgreSQL
    sinistres_text = ""
    for s in contexte["sinistres"]:
        sinistres_text += f"\n• {s}"

    # Construire le prompt final
    prompt = f"""
Tu es un assistant CRM pour une compagnie d'assurance.
Réponds en français, de façon concise et professionnelle.
Base ta réponse UNIQUEMENT sur le contexte fourni ci-dessous.
Si l'information n'est pas dans le contexte, dis-le clairement.

=== QUESTION DU CONSEILLER ===
{question}

=== RÉCLAMATIONS ET CONVERSATIONS CLIENTS (ChromaDB) ===
{chunks_text}

=== HISTORIQUE DES SINISTRES (PostgreSQL) ===
{sinistres_text}

=== RÉPONSE ===
"""
    return prompt


if __name__ == "__main__":
    # Test avec un contexte fictif
    question = "Quels clients ont eu des sinistres graves récemment ?"

    contexte = {
        "chunks": [
            {"texte": "Client très mécontent du délai de remboursement.", "source": "cfpb_complaints"},
            {"texte": "Je voudrais négocier mon règlement de sinistre.", "source": "bitext_insurance"},
        ],
        "sinistres": [
            "Police: 981123 | Date: 2015-03-01 | Type: Multi-vehicle Collision | Sévérité: Major Damage | Montant: 57720$",
            "Police: 583169 | Date: 2015-03-01 | Type: Multi-vehicle Collision | Sévérité: Total Loss | Montant: 64800$",
        ]
    }

    prompt = construire_prompt(question, contexte)
    print(prompt)