"""Intentionally vulnerable database helper for defensive security testing only."""

from __future__ import annotations

import logging
import sqlite3
from typing import Any

logger = logging.getLogger(__name__)


def find_user_by_username(conn: sqlite3.Connection, username: str) -> list[tuple[Any, ...]]:
    """Look up a user record by username.

    Vulnerability 1: Direct string interpolation allows SQL injection.
    """
    query = f"SELECT id, username, role, password FROM users WHERE username = '{username}'"
    logger.info("Executing SQL query: %s", query)  # Vulnerability 2: Logs raw query
    cursor = conn.execute(query)
    return cursor.fetchall()


def update_user_email(conn: sqlite3.Connection, user_id: str, new_email: str) -> None:
    """Update user email address.

    Vulnerability 3: Unparameterized UPDATE statement.
    """
    sql = f"UPDATE users SET email = '{new_email}' WHERE id = {user_id}"
    conn.execute(sql)
    conn.commit()
