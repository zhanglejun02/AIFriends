"""Compatibility import. Identity now resolves the Django user."""

from identity.services import DjangoIdentityService, get_identity_service

StubIdentityService = DjangoIdentityService

__all__ = ["DjangoIdentityService", "StubIdentityService", "get_identity_service"]
