import asyncio
import json
import os
from typing import Any

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools

OUTREACH_MCP_URL = os.environ.get("OUTREACH_MCP_URL", "http://localhost:8000/mcp")
OUTREACH_TOOL_NAME = os.environ.get("OUTREACH_MCP_TOOL_NAME", "generate_outreach")
OUTREACH_DEFAULT_COMPANY_NAME = os.environ.get(
    "OUTREACH_SENDER_COMPANY_NAME", "Prospect Strategy Engine"
)
OUTREACH_DEFAULT_OFFER_NAME = os.environ.get(
    "OUTREACH_OFFER_NAME", "Stratégie de prospection B2B personnalisée"
)
OUTREACH_DEFAULT_ELEVATOR_PITCH = os.environ.get(
    "OUTREACH_ELEVATOR_PITCH",
    "Nous générons des messages de prospection B2B hyper-personnalisés pour obtenir des réponses de décideurs.",
)
OUTREACH_DEFAULT_SOLUTION_SUMMARY = os.environ.get(
    "OUTREACH_SOLUTION_SUMMARY",
    "Un service d'engagement commercial qui transforme l'analyse de prospect en messages de contact adaptés.",
)
OUTREACH_DEFAULT_CTA = os.environ.get(
    "OUTREACH_CTA",
    "Réponds pour planifier un échange rapide et voir comment nous pouvons collaborer.",
)


def _extract_text(data: Any) -> str:
    if isinstance(data, str):
        return data
    if isinstance(data, dict):
        if "message" in data:
            return str(data["message"])
        return json.dumps(data, ensure_ascii=False, indent=2)
    if isinstance(data, list):
        if len(data) == 1:
            return _extract_text(data[0])
        return "\n".join(_extract_text(item) for item in data)
    if hasattr(data, "text"):
        return str(data.text)
    return str(data)


async def _call_generate_outreach(payload: dict) -> Any:
    client = MultiServerMCPClient(
        {
            "outreach": {
                "url": OUTREACH_MCP_URL,
                "transport": "sse",
            }
        }
    )

    async with client.session("outreach") as session:
        tools = await load_mcp_tools(session)
        tool = next((t for t in tools if t.name == OUTREACH_TOOL_NAME), None)
        if tool is None:
            raise RuntimeError(f"MCP tool '{OUTREACH_TOOL_NAME}' not found at {OUTREACH_MCP_URL}")

        return await tool.ainvoke(payload)


def generate_outreach_message(
    target_prospect: str,
    target_company: str,
    prospect_role: str | None = None,
    has_email: bool = False,
) -> str:
    channel = "email" if has_email else "linkedin_dm"
    payload = {
        "target_prospect": target_prospect,
        "target_company": target_company,
        "prospect_role": prospect_role or "Décideur",
        "channel": channel,
        "stage": "first_touch",
        "intent": "direct_outreach",
        "company_name": OUTREACH_DEFAULT_COMPANY_NAME,
        "elevator_pitch": OUTREACH_DEFAULT_ELEVATOR_PITCH,
        "offer_name": OUTREACH_DEFAULT_OFFER_NAME,
        "solution_summary": OUTREACH_DEFAULT_SOLUTION_SUMMARY,
        "cta": OUTREACH_DEFAULT_CTA,
    }

    result = asyncio.run(_call_generate_outreach(payload))
    text = _extract_text(result)

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict) and "message" in parsed:
            return str(parsed["message"])
    except json.JSONDecodeError:
        pass

    return text
