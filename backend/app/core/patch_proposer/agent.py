"""Bounded tool-calling diagnostic agent.

The agent may only call READ-ONLY grounding tools (catalog/node/postal lookups and RAG
retrieval) to gather context before emitting its final diagnosis. It cannot mutate any
data, decide risk scores, or trigger replay/approval — those stay fully deterministic in
app.core.risk_engine / app.core.maker_checker / app.core.audit. Every tool call is
recorded in a trace returned to the caller for demo transparency.
"""
import json
import logging
from typing import List, Optional, Tuple

from app.core.catalog.store import lookup_node, lookup_postal, lookup_sku
from app.core.patch_proposer.prompt_templates import AGENT_SYSTEM_PROMPT, build_user_prompt
from app.core.rag.retriever import retrieve

logger = logging.getLogger("invariant.patch_proposer.agent")

MAX_TOOL_ROUNDS = 4

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_sku",
            "description": "Look up a SKU's case-to-each UOM conversion rule in the ground-truth catalog.",
            "parameters": {
                "type": "object",
                "properties": {"sku": {"type": "string"}},
                "required": ["sku"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_node",
            "description": "Look up a fulfillment node's active/inactive status and fallback node.",
            "parameters": {
                "type": "object",
                "properties": {"node_id": {"type": "string"}},
                "required": ["node_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_postal",
            "description": "Look up the sanitized postal code for a city.",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "retrieve_knowledge",
            "description": "Vector-search the WMS spec / catalog / topology knowledge base for grounding context.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "top_k": {"type": "integer", "default": 3},
                },
                "required": ["query"],
            },
        },
    },
]


def _dispatch_tool(name: str, args: dict) -> dict:
    if name == "lookup_sku":
        return lookup_sku(args["sku"]) or {"found": False}
    if name == "lookup_node":
        return lookup_node(args["node_id"]) or {"found": False}
    if name == "lookup_postal":
        return lookup_postal(args["city"]) or {"found": False}
    if name == "retrieve_knowledge":
        hits = retrieve(args["query"], top_k=args.get("top_k", 3))
        return {"hits": [{"source": h.source, "text": h.text, "score": round(h.score, 3)} for h in hits]}
    return {"error": f"unknown tool {name}"}


def propose_via_agent(
    order_id: str, payload: dict, nack_reason: str
) -> Tuple[str, List[dict], Optional[str], float, List[dict]]:
    import instructor
    from openai import OpenAI

    from app.models.schemas import LLMPatchProposal

    client = OpenAI()
    messages: List[dict] = [
        {"role": "system", "content": AGENT_SYSTEM_PROMPT},
        {"role": "user", "content": build_user_prompt(order_id, nack_reason, payload)},
    ]
    trace: List[dict] = []

    for _ in range(MAX_TOOL_ROUNDS):
        response = client.chat.completions.create(model="gpt-4o-mini", messages=messages, tools=TOOLS)
        choice = response.choices[0].message

        if not choice.tool_calls:
            messages.append({"role": "assistant", "content": choice.content or ""})
            break

        messages.append(
            {
                "role": "assistant",
                "content": choice.content or "",
                "tool_calls": [tc.model_dump() for tc in choice.tool_calls],
            }
        )
        for tool_call in choice.tool_calls:
            args = json.loads(tool_call.function.arguments or "{}")
            result = _dispatch_tool(tool_call.function.name, args)
            trace.append({"tool": tool_call.function.name, "args": args, "result": result})
            logger.info("agent tool call: %s(%s) -> %s", tool_call.function.name, args, result)
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": json.dumps(result)})
    else:
        logger.warning("Diagnostic agent hit MAX_TOOL_ROUNDS without a final answer for order %s", order_id)

    # Final structured extraction: force the gathered context into a strict RFC 6902 patch.
    # Deliberately uses LLMPatchProposal (no `policy` field) — risk tiering is never the model's call.
    messages.append(
        {
            "role": "user",
            "content": "Using only the tool results above, emit your final structured diagnosis and RFC 6902 patch now.",
        }
    )
    structured_client = instructor.from_openai(client)
    result = structured_client.chat.completions.create(
        model="gpt-4o-mini",
        response_model=LLMPatchProposal,
        messages=messages,
    )
    patch_ops = [op.model_dump(by_alias=True, exclude_none=True) for op in result.proposed_patch]
    return result.root_cause_analysis, patch_ops, result.referenced_catalog_rule, result.confidence_score, trace
