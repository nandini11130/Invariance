"""Builds the in-memory RAG index from /mock_data ground truth + knowledge_base docs.

Each catalog/topology/postal row is rendered as a natural-language sentence so it can be
matched against free-text NACK reasons and order context via vector similarity, in addition
to the curated knowledge_base/*.md specs.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

from app.core.catalog.store import iter_catalog, iter_nodes, iter_postal
from app.core.rag.embeddings import Vector, embed

KNOWLEDGE_BASE_DIR = Path(__file__).resolve().parent / "knowledge_base"


@dataclass
class IndexedChunk:
    id: str
    source: str
    text: str
    vector: Vector


def _catalog_sentences() -> List[Tuple[str, str]]:
    sentences = []
    for sku, row in iter_catalog().items():
        sentences.append(
            (
                f"catalog:{sku}",
                f"{sku} is a bundle SKU: 1 {row['case_uom']} converts to {row['case_multiplier']} "
                f"{row['each_uom']}. {row['rule_ref']}",
            )
        )
    return sentences


def _topology_sentences() -> List[Tuple[str, str]]:
    sentences = []
    for node_id, row in iter_nodes().items():
        detail = f"is {row['status']}"
        fallback = row.get("fallback_node_id")
        if fallback:
            detail += f" and falls back to node {fallback}"
        sentences.append((f"node:{node_id}", f"Fulfillment node {node_id} {detail}."))
    return sentences


def _postal_sentences() -> List[Tuple[str, str]]:
    return [
        (f"postal:{city}", f"City {city} normalizes to sanitized postal code {zip_code}.")
        for city, zip_code in iter_postal().items()
    ]


def _knowledge_base_docs() -> List[Tuple[str, str]]:
    docs = []
    if KNOWLEDGE_BASE_DIR.exists():
        for path in sorted(KNOWLEDGE_BASE_DIR.glob("*.md")):
            docs.append((f"doc:{path.stem}", path.read_text(encoding="utf-8")))
    return docs


def build_index() -> List[IndexedChunk]:
    chunks: List[IndexedChunk] = []
    sources = (
        ("catalog", _catalog_sentences),
        ("topology", _topology_sentences),
        ("postal", _postal_sentences),
        ("knowledge_base", _knowledge_base_docs),
    )
    for source, sentences_fn in sources:
        for chunk_id, text in sentences_fn():
            chunks.append(IndexedChunk(id=chunk_id, source=source, text=text, vector=embed(text)))
    return chunks


_INDEX = build_index()


def get_index() -> List[IndexedChunk]:
    return _INDEX
