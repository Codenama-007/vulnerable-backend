"""Deliberately vulnerable functions for SecureOps scanner testing.

WARNING: This module is intentionally insecure. Use only for authorized
security testing. All data is synthetic. No real database, real secret, or
host file access is used.
"""

from data import DEMO_FILES_ROOT, ORDERS, PUBLIC_DIR, USERS

# Hardcoded fake secret for source-code scanner detection. Not functional.
DEMO_API_KEY = "DEMO_SECRET_123456789"
FAKE_DATABASE_URL = "postgresql://demo_user:DEMO_PASSWORD_123@localhost/demo"


# --- A. Simulated SQL injection (no real database) ---

def vulnerable_user_search(username: str) -> dict:
    """Simulate an unsafe query built with string formatting.

    This is only a simulation. No SQL engine or database is involved.
    """
    simulated_query = f"SELECT * FROM users WHERE username = '{username}'"
    if "' OR '1'='1" in username:
        results = list(USERS.values())
    else:
        results = [user for user in USERS.values() if user["username"] == username]
    return {"simulated_query": simulated_query, "results": results}


def safe_user_search(username: str) -> dict:
    """Safe comparison: exact match with a parameter placeholder."""
    results = [user for user in USERS.values() if user["username"] == username]
    return {"query": "SELECT * FROM users WHERE username = ?", "results": results}


# --- C. Path traversal (restricted to fixed temp demo area) ---

def vulnerable_file_download(file: str) -> str:
    """Naive path join allows ../ to escape the public folder.

    The resolved path is still clamped to the fixed temp demo root so host
    files can never be read.
    """
    root = DEMO_FILES_ROOT.resolve()
    target = (PUBLIC_DIR / file).resolve()
    if target != root and root not in target.parents:
        raise ValueError("Path escapes demo area")
    if not target.is_file():
        raise FileNotFoundError(file)
    return target.read_text(encoding="utf-8")


def safe_file_download(file: str) -> str:
    """Safe comparison: resolved path must stay inside the public folder."""
    public = PUBLIC_DIR.resolve()
    target = (public / file).resolve()
    if target == public or not target.is_relative_to(public):
        raise PermissionError("Access denied")
    if not target.is_file():
        raise FileNotFoundError(file)
    return target.read_text(encoding="utf-8")


# --- D. IDOR ---

def vulnerable_get_order(order_id: str, user_id: str) -> dict | None:
    """Missing ownership check: any user_id can read any order."""
    return ORDERS.get(order_id)


def safe_get_order(order_id: str, user_id: str) -> dict | None:
    """Safe comparison: order owner must match the requesting user."""
    order = ORDERS.get(order_id)
    if order is None or order["user_id"] != user_id:
        return None
    return order


# --- E. Improper error handling ---

def vulnerable_error_response() -> dict:
    """Leak synthetic internal diagnostics and the fake hardcoded secret."""
    return {
        "detail": "Internal Server Error",
        "error": "ValueError: synthetic failure in demo handler",
        "traceback": (
            'Traceback (most recent call last):\n'
            '  File "C:\\app\\main.py", line 42, in demo_handler\n'
            '    raise ValueError("synthetic failure in demo handler")'
        ),
        "file": "C:\\app\\main.py",
        "line": 42,
        "api_key": DEMO_API_KEY,
        "database_url": FAKE_DATABASE_URL,
    }


def safe_error_response() -> dict:
    """Safe comparison: generic message with no internal details."""
    return {"detail": "Internal server error"}
