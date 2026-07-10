import sys
import os
sys.path.insert(0, os.path.abspath("."))

from rag.rag_engine import rag

# ── Les 6 cas d'usage CRM définis en Phase 1 ─────────────────────────────────

questions = [
    # CU1 — Interroger l'historique client
    "Quels clients ont eu plusieurs sinistres au cours des dernières années ?",

    # CU2 — Détecter un risque de résiliation
    "Quels clients présentent un risque élevé de résiliation ?",

    # CU3 — Rechercher une clause contractuelle
    "Quelle est la procédure pour déclarer un sinistre auto ?",

    # CU4 — Recommander un produit adapté
    "Quel type de couverture recommander à un client avec un véhicule de haute valeur ?",

    # CU5 — Résumer une interaction client
    "Résume les principales réclamations des clients insatisfaits.",

    # CU6 — Analyser le sentiment d'une réclamation
    "Quels clients semblent les plus frustrés ou mécontents dans leurs réclamations ?",
]

# ── Lancer les tests ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    resultats = []

    for i, question in enumerate(questions, 1):
        print(f"\n{'='*60}")
        print(f"TEST CU{i}")
        print(f"{'='*60}")
        reponse = rag(question)
        resultats.append({
            "cu":       f"CU{i}",
            "question": question,
            "reponse":  reponse
        })

    # Résumé final
    print(f"\n{'='*60}")
    print(f"RÉSUMÉ — {len(resultats)} tests exécutés")
    print(f"{'='*60}")
    for r in resultats:
        print(f"✅ {r['cu']} — {r['question'][:50]}...")