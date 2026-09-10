"""Mock downstream WMS (Manhattan/Blue Yonder style) intake schema."""
from typing import List, Literal

from pydantic import BaseModel, Field


class WMSIntakeLine(BaseModel):
    sku: str
    uom: Literal["EA", "CS"]
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)


class WMSIntakeAddress(BaseModel):
    address_line_1: str
    city: str
    postal_code: str = Field(min_length=6, max_length=6)
    country_code: str


class WMSIntakeSchema(BaseModel):
    order_id: str
    fulfillment_node_id: str
    shipping_address: WMSIntakeAddress
    lines: List[WMSIntakeLine] = Field(min_length=1)
