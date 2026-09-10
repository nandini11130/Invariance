"""Prompt templates for the LLM patch-proposer reasoning step."""

SYSTEM_PROMPT = (
    "You are an OMS-to-WMS integration diagnostician. Given a NACK reason and the "
    "original order payload, propose the minimal RFC 6902 JSON Patch that fixes the "
    "rejection. Never rewrite the full object; only emit targeted patch operations."
)


def build_user_prompt(order_id: str, nack_reason: str, payload: dict) -> str:
    return f"order_id={order_id}\nnack_reason={nack_reason}\npayload={payload}"
