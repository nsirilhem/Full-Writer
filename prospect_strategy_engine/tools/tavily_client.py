import requests
import os
from dotenv import load_dotenv

load_dotenv()
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

def espionner_sur_le_web(nom_personne: str, nom_entreprise: str) -> dict:
    if not TAVILY_API_KEY:
        return {"succes": False, "erreur": "Clé API Tavily introuvable"}

    # --- CHANGEMENT ICI : Gestion du cas où le nom est inconnu ---
    # Si on n'a pas de nom, on cherche le poste de direction par défaut
    # --- DANS tools/tavily_client.py ---
    
    if not nom_personne or "None" in str(nom_personne):
        requete = f"Qui est le dirigeant de {nom_entreprise} ? Résumé professionnel, niveau d'activité sur LinkedIn et habitudes de publication."
    else:
        # ON AJOUTE LA RECHERCHE SUR LE TIMING ET L'ACTIVITÉ
        requete = f"Profil web et LinkedIn de {nom_personne} chez {nom_entreprise}. Résumé professionnel, publications, habitudes horaires de publication sur les réseaux sociaux, et niveau d'activité LinkedIn."
    url = "https://api.tavily.com/search"
    
    data = {
        "api_key": TAVILY_API_KEY,
        "query": requete,
        "search_depth": "advanced",
        "include_answer": True,
        "max_results": 3
    }

    try:
        response = requests.post(url, json=data)
        if not response.ok:
            return {"succes": False, "erreur": f"Erreur Tavily ({response.status_code})"}
            
        resultats = response.json()
        resume = resultats.get("answer", "Pas de résumé automatique disponible.")
        
        texte_brut = ""
        for source in resultats.get("results", []):
            # On limite la taille du contenu pour ne pas saturer la mémoire d'Ollama
            contenu = source.get('content', '')[:1500] 
            texte_brut += f"- Source ({source.get('url')}): {contenu}\n\n"

        texte_pour_ia = f"RÉSUMÉ DU PROFIL :\n{resume}\n\nEXTRAITS DU WEB :\n{texte_brut}"

        return {
            "succes": True,
            "profil_brut": texte_pour_ia,
            "nom_detecte": resume.split(' ')[0:2] # Optionnel : aider à retrouver le nom
        }

    except Exception as e:
        return {"succes": False, "erreur": str(e)}

if __name__ == "__main__":
    import json
    
    # On donne à Tavily le nom que Hunter vient de trouver
    nom_trouve = "Yosr Ghozzi"
    entreprise = "Esprit"
    
    print(f"🕵️ Test de l'Agent Tavily (Enquête sur {nom_trouve} chez {entreprise})...")
    
    # On passe le nom en paramètre !
    resultat = espionner_sur_le_web(nom_trouve, entreprise)
    
    if resultat["succes"]:
        print("\n✅ RÉSUMÉ TROUVÉ PAR TAVILY :\n")
        print(resultat["profil_brut"].split("EXTRAITS DU WEB")[0]) 
    else:
        print(f"❌ Erreur : {resultat.get('erreur')}")