from temporalio import activity
from agents.graph import app as decision_engine

@activity.defn
async def generate_strategy_activity(input_data: dict) -> dict:
    """
    Cette activité appelle ton cerveau LangGraph.
    Temporal s'occupe de la surveiller.
    """
    try:
        # On lance l'IA (LangGraph)
        result = decision_engine.invoke(input_data)
        plan = result.get("final_plan")
        
        if plan:
            # On transforme l'objet complexe en dictionnaire simple pour Temporal
            return plan.model_dump()
        return {"error": "L'IA n'a pas renvoyé de plan."}
    except Exception as e:
        return {"error": str(e)}