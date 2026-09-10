"""3 canned NACK scenarios spanning GREEN / AMBER / RED risk tiers, loaded from /mock_data."""
import json
from pathlib import Path

from app.models.risk_models import RiskTier
from app.models.schemas import Scenario

MOCK_DATA_DIR = Path(__file__).resolve().parents[3] / "mock_data"
POISON_DIR = MOCK_DATA_DIR / "poison_payloads"


def _load(name: str) -> dict:
    with open(POISON_DIR / name, encoding="utf-8") as f:
        return json.load(f)


_postal = _load("bad_postal_code.json")
_node = _load("node_inactive.json")
_uom = _load("uom_drift_bundle_sku.json")

SCENARIOS = [
    Scenario(
        id="postal-green",
        title="Truncated Postal Code",
        description="Shipping address postal code failed carrier validation.",
        order_id=_postal["order_id"],
        nack_reason=_postal["nack_reason"],
        original_payload=_postal["payload"],
        expected_tier=RiskTier.GREEN,
    ),
    Scenario(
        id="node-amber",
        title="Dark Store Node Decommissioned",
        description="Order routed to a fulfillment node that is no longer active.",
        order_id=_node["order_id"],
        nack_reason=_node["nack_reason"],
        original_payload=_node["payload"],
        expected_tier=RiskTier.AMBER,
    ),
    Scenario(
        id="uom-red",
        title="Black Friday Bundle UOM Drift",
        description="Bundle SKU submitted as case-pack; WMS requires each-level inventory units.",
        order_id=_uom["order_id"],
        nack_reason=_uom["nack_reason"],
        original_payload=_uom["payload"],
        expected_tier=RiskTier.RED,
    ),
]


def get_scenario(scenario_id: str) -> Scenario | None:
    for s in SCENARIOS:
        if s.id == scenario_id:
            return s
    return None
