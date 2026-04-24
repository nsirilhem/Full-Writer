from typing import TypedDict, List, Optional
from pydantic import BaseModel, Field

# ---------------------------------------------------------
# 1. CE QUE L'IA DOIT NOUS SORTIR (Le format du Plan)
# ---------------------------------------------------------
class ActionPlan(BaseModel):
    etape: int = Field(description="Le numéro chronologique de l'étape (ex: 1, 2, 3)")
    canal: str = Field(description="Le canal choisi (ex: 'LinkedIn', 'Email', 'SMS', 'Ignorer')")
    action_recommandee: str = Field(description="L'action précise à faire (ex: 'Liker le dernier post et envoyer une invitation', 'Envoyer un email formel')")
    delai: str = Field(description="L'attente avant cette action (ex: 'J+0', 'J+2')")
    justification: str = Field(description="Pourquoi tu as choisi cette stratégie par rapport au profil de la cible ?")

class StrategyOutput(BaseModel):
    sequence: List[ActionPlan] = Field(description="La liste des étapes de prospection générée")

# ---------------------------------------------------------
# 2. CE QU'ON DONNE À L'IA (La mémoire du Graphe)
# ---------------------------------------------------------
class AgentState(TypedDict):
    # Les entrées (Inputs)
    prospect_name: str
    has_email: bool
    has_phone: bool
    recent_posts_context: str  # Le résumé ou le texte de ses posts LinkedIn
    
    # La sortie (Output)
    final_plan: Optional[StrategyOutput]