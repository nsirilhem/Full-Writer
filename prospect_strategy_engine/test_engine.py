from agents.graph import app

def run_tests():
    print("🚀 Démarrage du moteur de décision...\n")

    # ---------------------------------------------------------
    # PROSPECT 1 : Le jeune Tech Lead (Détendu, actif sur LinkedIn, pas de tel)
    # ---------------------------------------------------------
    prospect_1 = {
        "prospect_name": "Thomas (Tech Lead)",
        "has_email": True,
        "has_phone": False,
        "recent_posts_context": "Poste 3 fois par semaine sur l'IA et Python. Utilise beaucoup d'emojis 🚀🔥. Ton très décontracté et technique."
    }

    # ---------------------------------------------------------
    # PROSPECT 2 : La Directrice d'Hôtel (Formelle, inactive sur le web, avec tel)
    # ---------------------------------------------------------
    prospect_2 = {
        "prospect_name": "Mme Dubois (Directrice Palace 5 étoiles)",
        "has_email": True,
        "has_phone": True,
        "recent_posts_context": "Aucun post depuis 2 ans. Profil très institutionnel, sérieux, vouvoiement de rigueur."
    }

    # --- EXÉCUTION DU TEST 1 ---
    print("==================================================")
    print(f"🧠 ANALYSE DU PROSPECT 1 : {prospect_1['prospect_name']}")
    print("==================================================")
    result_1 = app.invoke(prospect_1) # On lance le graphe !
    
    plan_1 = result_1.get("final_plan")
    if plan_1:
        for etape in plan_1.sequence:
            print(f"📍 Étape {etape.etape} | Délai: {etape.delai} | Canal: {etape.canal}")
            print(f"   Action : {etape.action_recommandee}")
            print(f"   💡 Justification : {etape.justification}\n")

    # --- EXÉCUTION DU TEST 2 ---
    print("==================================================")
    print(f"🧠 ANALYSE DU PROSPECT 2 : {prospect_2['prospect_name']}")
    print("==================================================")
    result_2 = app.invoke(prospect_2) # On lance le graphe !
    
    plan_2 = result_2.get("final_plan")
    if plan_2:
        for etape in plan_2.sequence:
            print(f"📍 Étape {etape.etape} | Délai: {etape.delai} | Canal: {etape.canal}")
            print(f"   Action : {etape.action_recommandee}")
            print(f"   💡 Justification : {etape.justification}\n")

if __name__ == "__main__":
    run_tests()