import requests
from typing import TypedDict
from langgraph.graph import StateGraph, END
from tools.hunter_client import trouver_decideur
from tools.tavily_client import espionner_sur_le_web
from tools.outreach_mcp import generate_outreach_message  # Import MCP

class AgentState(TypedDict):
    entreprise: str
    contact_info: dict
    contexte_web: dict
    strategie_finale: str

def noeud_recherche(state: AgentState):
    """Étape 1 : Hunter cherche le contact structuré"""
    print(f"🔎 Recherche Hunter pour : {state['entreprise']}")
    res = trouver_decideur(state['entreprise'])
    return {"contact_info": res}

def noeud_espionnage(state: AgentState):
    """Étape 2 : Tavily cherche le contexte (même si Hunter échoue)"""
    contact = state['contact_info']
    
    nom_cible = contact.get('nom')
    if not nom_cible or "None" in str(nom_cible) or "Responsable" in str(nom_cible):
        nom_cible = f"CEO de {state['entreprise']}"
    
    print(f"🕵️ Recherche Web pour : {nom_cible}")
    res = espionner_sur_le_web(nom_cible, state['entreprise'])
    return {"contexte_web": res}

def noeud_ia(state: AgentState):
    """Étape 3 : Synthèse finale via MCP (Prioritaire) ou Ollama (Fallback)"""
    contact = state['contact_info']
    contexte = state['contexte_web']
    
    prospect_name = contact.get('nom') or f"Décideur chez {state['entreprise']}"
    prospect_role = contact.get('titre') or "Décideur"
    has_email = bool(contact.get('email'))

    # --- Tentative via MCP ---
    try:
        print("🚀 Tentative via module Outreach MCP...")
        text = generate_outreach_message(
            target_prospect=prospect_name,
            target_company=state['entreprise'],
            prospect_role=prospect_role,
            has_email=has_email,
        )
    except Exception as exc:
        print(f"⚠️ MCP indisponible ({exc}), bascule sur Ollama...")
        
        # --- Fallback sur Ollama avec ton Prompt Spécifique ---
        prompt = f"""
        Tu es un expert en intelligence commerciale B2B. Analyse ce prospect de manière approfondie.
        PROSPECT : {prospect_name} ({prospect_role}) chez {state['entreprise']}.
        INFOS WEB : {contexte.get('profil_brut')}

        CONSIGNES DE STRATÉGIE :
        1. Analyse le niveau d'activité LinkedIn. Si le prospect est actif (plus de 70%), privilégie LinkedIn pour le premier contact. Sinon, privilégie l'email professionnel ({contact.get('email')}).
        2. Déduis une estimation réaliste du timing basée sur son métier et son secteur.
        3. Rédige un plan de suivi détaillé (étapes précises).

        FORMAT RÉPONSE OBLIGATOIRE :
        ### 👤 PERSONNALITÉ
        - **Nom identifié :** (Confirme le nom complet)
        - **Style & Ton :** (Analyse précise du profil : académique, décisionnaire, technique, etc.)
        - **Traits dominants :** (Explique comment aborder cette personne selon son caractère détecté)

        ### 📊 ANALYSE D'ACTIVITÉ & TIMING
        - **Score d'activité LinkedIn :** (Ex: 85% - Très actif)
        - **Habitudes de publication :** (Détaille quand cette personne est visible en ligne)
        - **Fenêtre de tir idéale :** (Donne l'heure exacte et explique pourquoi par rapport à son poste)

        ### 🛡️ PLAN D'ACTION STRATÉGIQUE (DÉTAILLÉ)
        - **Étape 1 (Premier Contact) :** (Détaille quel canal utiliser en PREMIER selon son activité et explique pourquoi ce choix)
        - **Étape 2 (Contenu de l'approche) :** (Explique quels points techniques ou intérêts spécifiques aborder pour capter son attention sans rédiger le message)
        - **Étape 3 (Le Suivi/Follow-up) :** (Détaille la chronologie précise : quand relancer, sur quel canal secondaire et comment varier l'approche)
        - **Étape 4 (Alternative de secours) :** (Que faire si le prospect reste injoignable après 3 tentatives ?)
        """
        
        try:
            r = requests.post(
                'http://localhost:11434/api/generate',
                json={"model": "mistral", "prompt": prompt, "stream": False},
                timeout=45
            )
            text = r.json().get('response')
        except Exception:
            text = "❌ Erreur critique : MCP et Ollama sont tous deux injoignables."

    return {"strategie_finale": text}

# Configuration du Workflow
workflow = StateGraph(AgentState)
workflow.add_node("recherche", noeud_recherche)
workflow.add_node("espionnage", noeud_espionnage)
workflow.add_node("ia", noeud_ia)

workflow.set_entry_point("recherche")
workflow.add_edge("recherche", "espionnage")
workflow.add_edge("espionnage", "ia")
workflow.add_edge("ia", END)

app = workflow.compile()