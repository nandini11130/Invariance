"""Vector retrieval over the catalog/topology/postal ground truth + knowledge-base docs."""
from dataclasses import dataclass
from typing import List

from app.core.rag.embeddings import embed, similarity
from app.core.rag.indexer import get_index


@dataclass
class RetrievedChunk:
    source: str
    text: str
    score: float


def retrieve(query: str, top_k: int = 3) -> List[RetrievedChunk]:
    query_vector = embed(query)
    scored = [
        RetrievedChunk(source=chunk.source, text=chunk.text, score=similarity(query_vector, chunk.vector))
        for chunk in get_index()
    ]
    scored.sort(key=lambda c: c.score, reverse=True)
    return scored[:top_k]
