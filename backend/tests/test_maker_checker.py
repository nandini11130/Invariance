import pytest
from fastapi import HTTPException

from app.core.maker_checker.quarantine import enforce_maker_checker


def test_valid_role_and_justification_passes():
    enforce_maker_checker("FulfillmentDirector", "Verified with warehouse ops.")


def test_invalid_role_is_rejected():
    with pytest.raises(HTTPException) as exc:
        enforce_maker_checker("RandomUser", "justification")
    assert exc.value.status_code == 403


def test_missing_justification_is_rejected():
    with pytest.raises(HTTPException) as exc:
        enforce_maker_checker("FulfillmentDirector", "   ")
    assert exc.value.status_code == 400
