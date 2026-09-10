from app.core.audit.summarizer import summarize_for_approval
from app.core.risk_engine.scorer import evaluate_patch_risk
from app.models.patch_models import JsonPatchOperation


def test_deterministic_summary_mentions_risk_and_paths(monkeypatch):
    from app.core.audit import summarizer

    monkeypatch.setattr(summarizer, "USE_LLM", False)
    patch = [JsonPatchOperation(op="replace", path="/lines/0/quantity", value=12)]
    policy = evaluate_patch_risk(patch)
    summary = summarize_for_approval("Case pack drift", patch, policy)
    assert summary is not None
    assert "/lines/0/quantity" in summary
    assert "RED" in summary
