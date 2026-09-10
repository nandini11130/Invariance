from app.core.risk_engine.scorer import evaluate_patch_risk
from app.models.patch_models import JsonPatchOperation
from app.models.risk_models import RiskTier


def test_postal_code_patch_is_green():
    patch = [JsonPatchOperation(op="replace", path="/shipping_address/postal_code", value="560100")]
    result = evaluate_patch_risk(patch)
    assert result.tier == RiskTier.GREEN
    assert not result.requires_maker_checker


def test_quantity_patch_is_red():
    patch = [JsonPatchOperation(op="replace", path="/lines/0/quantity", value=12)]
    result = evaluate_patch_risk(patch)
    assert result.tier == RiskTier.RED
    assert result.requires_maker_checker


def test_unmapped_path_defaults_high_risk():
    patch = [JsonPatchOperation(op="replace", path="/some/unknown/path", value="x")]
    result = evaluate_patch_risk(patch)
    assert result.risk_score >= 70
