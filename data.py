"""Synthetic static data for the deliberately vulnerable demo backend.

All users, orders, and files are fake. No database is used.
"""

import tempfile
from pathlib import Path

USERS = {
    "alice": {"id": 1, "username": "alice", "email": "alice@example.test", "role": "user"},
    "bob": {"id": 2, "username": "bob", "email": "bob@example.test", "role": "user"},
    "admin": {"id": 3, "username": "admin", "email": "admin@example.test", "role": "admin"},
}

ORDERS = {
    "1001": {"order_id": "1001", "user_id": "alice", "item": "Demo Notebook", "total": 12.50},
    "1002": {"order_id": "1002", "user_id": "alice", "item": "Demo Pen Set", "total": 4.99},
    "2001": {"order_id": "2001", "user_id": "bob", "item": "Demo Backpack", "total": 39.00},
}

# Fixed temporary test area. All downloadable demo files live here.
DEMO_FILES_ROOT = Path(tempfile.gettempdir()) / "vulnerable_backend_demo_files"
PUBLIC_DIR = DEMO_FILES_ROOT / "public"
PRIVATE_DIR = DEMO_FILES_ROOT / "private"

DEMO_FILES = {
    PUBLIC_DIR / "report.txt": "Synthetic public report. Safe to read.\n",
    PRIVATE_DIR / "synthetic_secret.txt": "Synthetic private note. No real secret.\n",
}


def setup_demo_files() -> None:
    """Create the fixed temp demo area with harmless synthetic files."""
    for path, content in DEMO_FILES.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
