"""In-memory ground-truth store (DuckDB) for SKU/UOM, node topology, and postal lookups.

Seed data lives in /mock_data so it can be edited without touching code.
"""
import json
from pathlib import Path

import duckdb

MOCK_DATA_DIR = Path(__file__).resolve().parents[4] / "mock_data"

_con = duckdb.connect(database=":memory:")


def _load_json(name: str) -> dict:
    with open(MOCK_DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


_catalog = _load_json("catalog.json")
_nodes = _load_json("dark_store_nodes.json")
_postal = _load_json("postal_directory.json")

_con.execute(
    "CREATE TABLE sku_catalog (sku VARCHAR, each_uom VARCHAR, case_uom VARCHAR, "
    "case_multiplier INTEGER, rule_ref VARCHAR)"
)
for sku, row in _catalog.items():
    _con.execute(
        "INSERT INTO sku_catalog VALUES (?, ?, ?, ?, ?)",
        [sku, row["each_uom"], row["case_uom"], row["case_multiplier"], row["rule_ref"]],
    )

_con.execute("CREATE TABLE node_topology (node_id VARCHAR, status VARCHAR, fallback_node_id VARCHAR)")
for node_id, row in _nodes.items():
    _con.execute(
        "INSERT INTO node_topology VALUES (?, ?, ?)",
        [node_id, row["status"], row.get("fallback_node_id")],
    )

_con.execute("CREATE TABLE postal_directory (city VARCHAR, sanitized_zip VARCHAR)")
for city, zip_code in _postal.items():
    _con.execute("INSERT INTO postal_directory VALUES (?, ?)", [city, zip_code])


def lookup_sku(sku: str) -> dict | None:
    row = _con.execute(
        "SELECT sku, each_uom, case_uom, case_multiplier, rule_ref FROM sku_catalog WHERE sku = ?",
        [sku],
    ).fetchone()
    if not row:
        return None
    return {"sku": row[0], "each_uom": row[1], "case_uom": row[2], "case_multiplier": row[3], "rule_ref": row[4]}


def lookup_node(node_id: str) -> dict | None:
    row = _con.execute(
        "SELECT node_id, status, fallback_node_id FROM node_topology WHERE node_id = ?",
        [node_id],
    ).fetchone()
    if not row:
        return None
    return {"node_id": row[0], "status": row[1], "fallback_node_id": row[2]}


def lookup_postal(city: str) -> dict | None:
    row = _con.execute(
        "SELECT city, sanitized_zip FROM postal_directory WHERE city = ?",
        [city],
    ).fetchone()
    if not row:
        return None
    return {"city": row[0], "sanitized_zip": row[1]}


def iter_catalog() -> dict:
    """Raw SKU -> catalog row mapping, for RAG indexing (not for lookup; use lookup_sku)."""
    return _catalog


def iter_nodes() -> dict:
    """Raw node_id -> topology row mapping, for RAG indexing (not for lookup; use lookup_node)."""
    return _nodes


def iter_postal() -> dict:
    """Raw city -> sanitized zip mapping, for RAG indexing (not for lookup; use lookup_postal)."""
    return _postal

