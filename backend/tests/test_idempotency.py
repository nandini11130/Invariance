from app.core.idempotency.cache_store import check_and_register


def test_first_commit_has_no_conflict():
    conflict, _, _ = check_and_register("ORD-TEST-1", "WH-CENTRAL-01", "rev-1")
    assert conflict is False


def test_duplicate_commit_is_flagged_as_conflict():
    check_and_register("ORD-TEST-2", "WH-CENTRAL-01", "rev-1")
    conflict, message, _ = check_and_register("ORD-TEST-2", "WH-CENTRAL-01", "rev-1")
    assert conflict is True
    assert "ghost allocation" in message.lower()
