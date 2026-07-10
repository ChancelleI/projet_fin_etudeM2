import ollama
import os
from dotenv import load_dotenv

load_dotenv("config/.env")

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "mistral")

def generer_reponse(prompt):
    """Envoie le prompt à Mistral via Ollama et retourne la réponse"""
    print("Envoi à Mistral...")
    
    reponse = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Tu es un assistant CRM intelligent pour une compagnie d'assurance. "
                    "Tu analyses les interactions clients et tu aides les conseillers à prendre "
                    "de meilleures décisions. Réponds toujours en français, de façon concise "
                    "et professionnelle. Base tes réponses uniquement sur le contexte fourni."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )
    
    return reponse["message"]["content"]

if __name__ == "__main__":
    # Test rapide
    test_prompt = "Explique en une phrase ce qu'est une réclamation d'assurance."
    print(f"Prompt test : {test_prompt}")
    reponse = generer_reponse(test_prompt)
    print(f"Réponse Mistral : {reponse}")