"""3 canned NACK scenarios spanning GREEN / AMBER / RED risk tiers for the live demo."""
from schemas import RiskTier, Scenario

SCENARIOS = [
    Scenario(
        id="postal-green",
        title="Truncated Postal Code",
        description="Shipping address postal code failed carrier validation.",
        order_id="ORD-100245",
        nack_reason="INVALID_ZIP: postal_code failed carrier validation",
        original_payload={
            "order_id": "ORD-100245",
            "fulfillment_node_id": "WH-CENTRAL-01",
            "shipping_address": {
                "address_line_1": "221B MG Road",
                "city": "Bengaluru",
                "postal_code": "56010",
                "country_code": "IN",
            },
            "lines": [{"sku": "SKU-EA-01", "uom": "EA", "quantity": 2, "unit_price": 499.0}],
        },
        expected_tier=RiskTier.GREEN,
    ),
    Scenario(
        id="node-amber",
        title="Dark Store Node Decommissioned",
        description="Order routed to a fulfillment node that is no longer active.",
        order_id="ORD-100311",
        nack_reason="NODE_INACTIVE: fulfillment_node_id is decommissioned",
        original_payload={
            "order_id": "ORD-100311",
            "fulfillment_node_id": "DARKSTORE-EAST-04",
            "shipping_address": {
                "address_line_1": "44 Marine Drive",
                "city": "Mumbai",
                "postal_code": "400001",
                "country_code": "IN",
            },
            "lines": [{"sku": "SKU-EA-02", "uom": "EA", "quantity": 1, "unit_price": 1299.0}],
        },
        expected_tier=RiskTier.AMBER,
    ),
    Scenario(
        id="uom-red",
        title="Black Friday Bundle UOM Drift",
        description="Bundle SKU submitted as case-pack; WMS requires each-level inventory units.",
        order_id="ORD-100488",
        nack_reason="INVALID_UOM: line 0 unit of measure not accepted by WMS intake",
        original_payload={
            "order_id": "ORD-100488",
            "fulfillment_node_id": "WH-CENTRAL-01",
            "shipping_address": {
                "address_line_1": "9 Residency Road",
                "city": "Bengaluru",
                "postal_code": "560100",
                "country_code": "IN",
            },
            "lines": [{"sku": "SKU-BUNDLE-01", "uom": "CS", "quantity": 1, "unit_price": 8999.0}],
        },
        expected_tier=RiskTier.RED,
    ),
]


def get_scenario(scenario_id: str) -> Scenario | None:
    for s in SCENARIOS:
        if s.id == scenario_id:
            return s
    return None
