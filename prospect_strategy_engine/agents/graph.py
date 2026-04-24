from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from agents.state import AgentState, StrategyOutput

# ---------------------------------------------------------
# 1. INITIALISATION DU MODÈLE (L'IA)
# ---------------------------------------------------------
# On utilise llama3.1, qui excelle pour cracher des données structurées.
llm = ChatOllama(model="llama3.1:8b", temperature=0.1)
# On force l'IA à cracher UNIQUEMENT notre structure Pydantic (le Plan)
structured_llm = llm.with_structured_output(StrategyOutput)

# ---------------------------------------------------------
# 2. LE NŒUD DE DÉCISION (L'Agent Stratège)
# ---------------------------------------------------------
def generate_strategy(state: AgentState):
    """
    Cette fonction est le cerveau. Elle prend les données du prospect (state)
    et applique des règles métier pour générer le plan.
    """
    prompt = ChatPromptTemplate.from_messages([
        ("system", """Tu es un expert en Growth Hacking B2B et en conception de séquences de prospection.
        Ton rôle est d'analyser les données disponibles sur un prospect et de générer un plan d'action strict.

        TES RÈGLES DE DÉCISION (TRÈS IMPORTANT) :
        1. CANAUX : 
           - Si le prospect a un téléphone (has_phone=True), intègre le canal 'SMS' ou 'Appel' dans la séquence.
           - S'il n'a qu'un email (has_email=True) et pas de téléphone, concentre-toi sur 'Email' et 'LinkedIn'.
        2. COMPORTEMENT : 
           - Analyse les 'Posts récents'. S'il utilise des emojis et un ton léger, recommande une approche décontractée.
           - S'il n'a pas de posts récents ou un ton très formel, recommande une approche très corporative.
        3. DÉLAIS :
           - Espace les actions (J+0, J+2, J+5...).
        
        Ne rédige pas les messages. Génère uniquement la séquence des actions stratégiques et justifie chaque choix en français.
        """),
        ("user", """
        Voici les données brutes du prospect :
        - Nom : {prospect_name}
        - Email disponible : {has_email}
        - Téléphone disponible : {has_phone}
        - Contexte des posts récents : {recent_posts_context}
        
        Génère le plan d'action optimal selon les règles.
        """)
    ])

    chain = prompt | structured_llm
    
    result = chain.invoke({
        "prospect_name": state["prospect_name"],
        "has_email": state["has_email"],
        "has_phone": state["has_phone"],
        "recent_posts_context": state["recent_posts_context"]
    })

    return {"final_plan": result}

# ---------------------------------------------------------
# 3. CONSTRUCTION DU GRAPHE (Le Workflow LangGraph)
# ---------------------------------------------------------
workflow = StateGraph(AgentState)
workflow.add_node("strategist", generate_strategy)
workflow.set_entry_point("strategist")
workflow.add_edge("strategist", END)

app = workflow.compile()