"""RFC 6902 JSON Patch operation models."""
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


class PatchOp(str, Enum):
    ADD = "add"
    REMOVE = "remove"
    REPLACE = "replace"
    TEST = "test"
    MOVE = "move"
    COPY = "copy"


class JsonPatchOperation(BaseModel):
    model_config = {"populate_by_name": True}

    op: PatchOp
    path: str = Field(..., description="RFC 6901 JSON pointer path, e.g. /lines/0/uom")
    value: Optional[Any] = Field(None, description="Value to insert or replace")
    from_: Optional[str] = Field(None, alias="from", description="Source path for move/copy")
