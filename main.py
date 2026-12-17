"""Deliberately vulnerable FastAPI demo app for SecureOps scanner testing.

WARNING: Intentionally insecure software. Use only for authorized security
testing. All data is synthetic and no database is used.
"""

from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse

from data import setup_demo_files
from vulnerabilities import (
    safe_error_response,
    safe_file_download,
    safe_get_order,
    safe_user_search,
    vulnerable_error_response,
    vulnerable_file_download,
    vulnerable_get_order,
    vulnerable_user_search,
)

setup_demo_files()

app = FastAPI(
    title="Vulnerable Backend Demo",
    description="Intentionally vulnerable FastAPI app for SecureOps testing.",
    version="1.0.0",
)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


# --- A. Simulated SQL injection ---

@app.get("/api/users/search")
def search_users(username: str = Query(...), safe: bool = False):
    if safe:
        return safe_user_search(username)
    return vulnerable_user_search(username)


# --- C. Path traversal ---

@app.get("/api/files/download")
def download_file(file: str = Query(...), safe: bool = False):
    try:
        content = safe_file_download(file) if safe else vulnerable_file_download(file)
    except PermissionError:
        return JSONResponse(status_code=403, content={"detail": "Access denied"})
    except ValueError as exc:
        return JSONResponse(status_code=400, content={"detail": str(exc)})
    except FileNotFoundError:
        return JSONResponse(status_code=404, content={"detail": "File not found"})
    return {"file": file, "content": content}


# --- D. IDOR ---

@app.get("/api/orders/{order_id}")
def get_order(order_id: str, user_id: str = Query(...), safe: bool = False):
    if safe:
        order = safe_get_order(order_id, user_id)
    else:
        order = vulnerable_get_order(order_id, user_id)
    if order is None:
        return JSONResponse(status_code=404, content={"detail": "Order not found"})
    return order


# --- E. Improper error handling ---

@app.get("/api/debug/error")
def debug_error(safe: bool = False):
    if safe:
        return JSONResponse(status_code=500, content=safe_error_response())
    return JSONResponse(status_code=500, content=vulnerable_error_response())
