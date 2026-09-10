"""Embedding backends: OpenAI embeddings when USE_LLM, else a deterministic
bag-of-words vectorizer so retrieval still works end-to-end without network access.
"""
import math
import re
from collections import Counter
from typing import List, Union

from app.config import USE_LLM

_TOKEN_RE = re.compile(r"[a-z0-9]+")

Vector = Union[List[float], Counter]


def _tokenize(text: str) -> List[str]:
    return _TOKEN_RE.findall(text.lower())


def _bow_vector(text: str) -> Counter:
    return Counter(_tokenize(text))


def embed(text: str) -> Vector:
    """Returns an opaque vector representation used only for similarity scoring."""
    if USE_LLM:
        try:
            from openai import OpenAI

            client = OpenAI()
            resp = client.embeddings.create(model="text-embedding-3-small", input=text)
            return list(resp.data[0].embedding)
        except Exception:
            # Never let a flaky embeddings call break retrieval; fall back to bag-of-words.
            pass
    return _bow_vector(text)


def similarity(vec_a: Vector, vec_b: Vector) -> float:
    if isinstance(vec_a, Counter) or isinstance(vec_b, Counter):
        a = vec_a if isinstance(vec_a, Counter) else Counter()
        b = vec_b if isinstance(vec_b, Counter) else Counter()
        common = set(a) & set(b)
        dot = sum(a[t] * b[t] for t in common)
        norm_a = math.sqrt(sum(v * v for v in a.values()))
        norm_b = math.sqrt(sum(v * v for v in b.values()))
        return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0

    dot = sum(x * y for x, y in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(x * x for x in vec_a))
    norm_b = math.sqrt(sum(y * y for y in vec_b))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0
