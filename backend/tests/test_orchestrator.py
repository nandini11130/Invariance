from app.core.patch_proposer import orchestrator


def test_propose_patch_falls_back_to_deterministic_when_llm_disabled(monkeypatch):
    monkeypatch.setattr(orchestrator, "USE_LLM", False)
    payload = {"lines": [{"sku": "SKU-BUNDLE-01", "uom": "CS", "quantity": 1, "unit_price": 8999.0}]}
    root_cause, patch_ops, rule_cited, confidence, trace = orchestrator.propose_patch(
        "ORD-1", payload, "INVALID_UOM: line 0 unit of measure not accepted by WMS intake"
    )
    assert patch_ops
    assert rule_cited is not None
    assert confidence > 0.5
    assert root_cause
    assert trace == []
