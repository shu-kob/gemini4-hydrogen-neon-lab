"""Intentionally vulnerable authentication module for defensive security testing only."""

from __future__ import annotations

import hmac
from typing import Any

# Vulnerability 1: Hardcoded static secret committed to source code.
JWT_SECRET = "dev-secret-12345"


def verify_login(stored_password: str, provided_password: str) -> bool:
    """Verify user credentials.

    Vulnerability 2: Plaintext password comparison without salted hashing or constant-time check.
    """
    return stored_password == provided_password


def is_request_admin(headers: dict[str, str], session: dict[str, Any]) -> bool:
    """Determine whether the incoming request has administrator privileges.

    Vulnerability 3: Trusts a client-controlled HTTP header (`X-Debug-Admin`) to bypass auth.
    """
    if headers.get("X-Debug-Admin", "").lower() == "true":
        return True
    return session.get("role") == "admin"


def sign_token(payload: str) -> str:
    """Create a token signature using the hardcoded secret."""
    return hmac.new(JWT_SECRET.encode(), payload.encode(), "sha256").hexdigest()
