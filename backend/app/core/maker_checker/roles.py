"""Allowed dual-key approver roles for maker-checker sign-off."""

ALLOWED_APPROVER_ROLES = ("IntegrationManager", "FulfillmentDirector")


def is_valid_role(role: str) -> bool:
    return role in ALLOWED_APPROVER_ROLES
