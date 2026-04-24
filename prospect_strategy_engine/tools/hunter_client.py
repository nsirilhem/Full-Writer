import requests
import os
from dotenv import load_dotenv

# Charge la clé secrète depuis le fichier .env
load_dotenv()
HUNTER_API_KEY = os.getenv("HUNTER_API_KEY")

def trouver_decideur(domaine_entreprise: str, mot_cle_titre: str = "CEO") -> dict:
    """
    Cherche des contacts d'une entreprise via l'API Hunter.io à partir du nom de domaine (ex: doctolib.fr).
    """
    if not HUNTER_API_KEY:
        return {"succes": False, "erreur": "Clé API Hunter introuvable dans le fichier .env"}

    # On prépare la requête pour l'API de Hunter
    url = f"https://api.hunter.io/v2/domain-search"
    params = {
        "domain": domaine_entreprise,
        "api_key": HUNTER_API_KEY,
        "limit": 10 # On récupère les 10 premiers emails pour avoir le choix
    }

    try:
        response = requests.get(url, params=params)
        
        # Gestion des erreurs (ex: quota dépassé)
        if not response.ok:
            return {"succes": False, "erreur": f"Erreur API Hunter ({response.status_code}): {response.text}"}
            
        resultats = response.json()
        emails_trouves = resultats.get('data', {}).get('emails', [])
        nom_orga = resultats.get('data', {}).get('organization', domaine_entreprise)
        
        if not emails_trouves:
            return {"succes": False, "erreur": f"Aucun email public trouvé pour le domaine {domaine_entreprise}."}

        # On cherche la personne dont le poste correspond à ce qu'on cherche (ex: CEO)
        for contact in emails_trouves:
            poste = contact.get('position', '')
            if poste and mot_cle_titre.lower() in poste.lower():
                
                # --- NOUVELLE LOGIQUE ROBUSTE POUR LE NOM ---
                prenom = contact.get('first_name') or ""
                nom = contact.get('last_name') or ""
                nom_complet = f"{prenom} {nom}".strip()

                if not nom_complet:
                    nom_complet = f"Responsable {contact.get('position') or 'Stratégie'}"
                # --------------------------------------------

                return {
                    "succes": True,
                    "nom": nom_complet,
                    "titre": contact.get('position'),
                    "linkedin_url": contact.get('linkedin'),
                    "email": contact.get('value'),
                    "entreprise": nom_orga
                }
                
        # Plan B : Si on ne trouve pas de "CEO", on renvoie le premier contact trouvé pour ne pas bloquer l'IA
        premier_contact = emails_trouves[0]
        
        # --- NOUVELLE LOGIQUE ROBUSTE POUR LE NOM (Plan B) ---
        prenom = premier_contact.get('first_name') or ""
        nom = premier_contact.get('last_name') or ""
        nom_complet = f"{prenom} {nom}".strip()

        if not nom_complet:
            nom_complet = f"Responsable {premier_contact.get('position') or 'Stratégie'}"
        # -----------------------------------------------------

        return {
            "succes": True,
            "nom": nom_complet,
            "titre": premier_contact.get('position', 'Employé (Titre inconnu)'),
            "linkedin_url": premier_contact.get('linkedin'),
            "email": premier_contact.get('value'),
            "entreprise": nom_orga,
            "avertissement": f"Nous n'avons pas trouvé de {mot_cle_titre}, voici un autre contact."
        }

    except Exception as e:
        return {"succes": False, "erreur": str(e)}

# --- ZONE DE TEST INDÉPENDANTE ---
if __name__ == "__main__":
    print("🤖 Test de l'Agent Chercheur Hunter.io...")
    # Remplace par n'importe quel domaine d'entreprise que tu veux tester !
    domaine_test = "actia.com"
    print(f"Recherche de contacts chez {domaine_test}...")
    
    resultat = trouver_decideur(domaine_test, "CEO")
    
    # On affiche le résultat de manière lisible
    import json
    print(json.dumps(resultat, indent=4, ensure_ascii=False))