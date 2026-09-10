from app.core.rag.retriever import retrieve


def test_retrieve_finds_relevant_sku_chunk():
    hits = retrieve("INVALID_UOM SKU-BUNDLE-01", top_k=3)
    assert hits
    assert any("SKU-BUNDLE-01" in h.text for h in hits)


def test_retrieve_finds_relevant_node_chunk():
    hits = retrieve("NODE_INACTIVE DARKSTORE-EAST-04", top_k=3)
    assert hits
    assert any("DARKSTORE-EAST-04" in h.text for h in hits)


def test_retrieve_scores_are_non_negative():
    hits = retrieve("some unrelated gibberish query zzz", top_k=5)
    assert all(h.score >= 0 for h in hits)
