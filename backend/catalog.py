"""In-memory ground-truth store (DuckDB) for SKU/UOM, node topology, and postal lookups."""
import duckdb

_con = duckdb.connect(database=":memory:")

_con.execute(
    """
    CREATE TABLE sku_catalog (
        sku VARCHAR,
        each_uom VARCHAR,
        case_uom VARCHAR,
        case_multiplier INTEGER,
        rule_ref VARCHAR
    )
    """
)
_con.execute(
    """
    INSERT INTO sku_catalog VALUES
        ('SKU-BUNDLE-01', 'EA', 'CS', 12, 'Catalog Rule 401: Bundle SKU converts 1 CS to 12 EA for WMS intake.'),
        ('SKU-BUNDLE-02', 'EA', 'CS', 6,  'Catalog Rule 402: Multipack SKU converts 1 CS to 6 EA for WMS intake.')
    """
)

_con.execute(
    """
    CREATE TABLE node_topology (
        node_id VARCHAR,
        status VARCHAR,
        fallback_node_id VARCHAR
    )
    """
)
_con.execute(
    """
    INSERT INTO node_topology VALUES
        ('DARKSTORE-EAST-04', 'INACTIVE', 'WH-CENTRAL-01'),
        ('WH-DECOM-99', 'INACTIVE', 'WH-CENTRAL-01'),
        ('WH-CENTRAL-01', 'ACTIVE', NULL)
    """
)

_con.execute(
    """
    CREATE TABLE postal_directory (
        city VARCHAR,
        sanitized_zip VARCHAR
    )
    """
)
_con.execute(
    """
    INSERT INTO postal_directory VALUES
        ('Bengaluru', '560100'),
        ('Mumbai', '400001')
    """
)


def lookup_sku(sku: str) -> dict | None:
    row = _con.execute(
        "SELECT sku, each_uom, case_uom, case_multiplier, rule_ref FROM sku_catalog WHERE sku = ?",
        [sku],
    ).fetchone()
    if not row:
        return None
    return {
        "sku": row[0],
        "each_uom": row[1],
        "case_uom": row[2],
        "case_multiplier": row[3],
        "rule_ref": row[4],
    }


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
