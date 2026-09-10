from app.core.patch_proposer.rfc6902_builder import propose_deterministic


def test_uom_drift_proposes_case_to_each_conversion():
    payload = {"lines": [{"sku": "SKU-BUNDLE-01", "uom": "CS", "quantity": 1, "unit_price": 8999.0}]}
    _root_cause, patch_ops, rule_cited, confidence = propose_deterministic(
        "ORD-1", payload, "INVALID_UOM: line 0 unit of measure not accepted by WMS intake"
    )
    assert patch_ops
    assert any(op["path"] == "/lines/0/uom" and op["value"] == "EA" for op in patch_ops)
    assert rule_cited is not None
    assert confidence > 0.5


def test_unknown_nack_reason_proposes_nothing():
    _root_cause, patch_ops, rule_cited, confidence = propose_deterministic("ORD-2", {}, "UNKNOWN_REASON")
    assert patch_ops == []
