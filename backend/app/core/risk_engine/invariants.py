"""Path-based risk invariants: JSON-pointer regex -> (score, rationale)."""

PATH_RISK_MAP = [
    # Critical / Fiscal / State (Score 80-100)
    (r"^/lines/\d+/(unit_price|price|tax_amount)$", 95, "Direct mutation to order economics / fiscal fields."),
    (r"^/lines/\d+/(quantity|uom|sku)$", 80, "Alters physical inventory count or SKU identity."),
    (r"^/fulfillment_node_id$", 85, "Changes warehouse or dark store physical fulfillment route."),
    # Moderate / Operational (Score 30-50)
    (r"^/priority_tier$", 45, "Alters SLA processing schedule."),
    (r"^/shipping_address/country_code$", 50, "Changes international customs jurisdiction."),
    # Low / Structural / Formatting (Score 5-25)
    (r"^/shipping_address/(postal_code|zip)$", 15, "Postal code normalization."),
    (r"^/shipping_address/(address_line_1|address_line_2|city)$", 20, "Street address standardization."),
    (r"^/timestamps/.*$", 10, "ISO date-time normalization."),
]

UNMAPPED_PATH_RISK = 75
