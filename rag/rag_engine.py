import sys
import os
sys.path.insert(0, os.path.abspath("."))

from rag.retriever import retriever
from rag.prompt import construire_prompt
from rag.llm import generer_reponse

def rag(question):
    """
    Pipeline RAG complet :
    1. Retriever — cherche le contexte
    2. Prompt — assemble la question + contexte
    3. LLM — génère la réponse
    """
    print("\n" + "="*50)
    print(f"QUESTION : {question}")
    print("="*50)

    # Étape 1 : Récupérer le contexte
    contexte = retriever(question)

    # Étape 2 : Construire le prompt
    prompt = construire_prompt(question, contexte)

    # Étape 3 : Générer la réponse
    reponse = generer_reponse(prompt)

    print("\n--- RÉPONSE DU SYSTÈME ---")
    print(reponse)
    print("="*50)

    return reponse

# if __name__ == "__main__":
#     rag("Quels sont les sinistres les plus graves récemment ?")
if __name__ == "__main__":
    print("\n🤖 CRM Intelligent RAG — Posez vos questions en français")
    print("(tapez 'quitter' pour arrêter)\n")
    
    while True:
        question = input("💬 Votre question : ")
        if question.lower() == "quitter":
            print("Au revoir !")
            break
        if question.strip() == "":
            continue
        rag(question)