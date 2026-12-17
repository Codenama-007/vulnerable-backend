# Vulnerable Backend Demo

Small FastAPI backend that is **deliberately vulnerable**. It exists so the
SecureOps security scanner can be tested against known findings.

> WARNING: Intentionally vulnerable software. Use only for authorized security
> testing. Do not deploy this on a public network or reuse this code in
> production. All data is synthetic. Secrets are fake and non-functional.

## Purpose

Provide a simple, beginner-friendly target with five classic weaknesses:

1. Simulated SQL injection
2. Hardcoded secret in source code
3. Path traversal
4. Insecure Direct Object Reference (IDOR)
5. Improper error handling with information disclosure

There is no database, no ORM, and no Docker. All data is static and synthetic.

## Project Structure

```text
vulnerable-backend/
├── main.py              # FastAPI routes
├── vulnerabilities.py   # Vulnerable functions, fake secret, secure comparisons
├── data.py              # Static synthetic users, orders, demo files
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## Installation and Startup

Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

If PowerShell blocks activation, call the venv Python directly:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

macOS / Linux:

```bash
python -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

Interactive docs: `http://127.0.0.1:8000/docs`

Run `python -m pytest` only after adding test files. No test files are included
in the initial five-file layout.

## Endpoints

Every vulnerable endpoint accepts `safe=true` to run the secure comparison on
the same path.

### Health

```bash
curl http://127.0.0.1:8000/health
```

Expected: `{"status":"ok"}`

### A. Simulated SQL Injection

```bash
curl "http://127.0.0.1:8000/api/users/search?username=admin"
curl "http://127.0.0.1:8000/api/users/search?username='%20OR%20'1'='1"
curl "http://127.0.0.1:8000/api/users/search?username='%20OR%20'1'='1&safe=true"
```

- Vulnerable behavior: the payload `' OR '1'='1` returns all users and the
  response shows the unsafely built query string.
- Secure behavior (`safe=true`): exact username match only and a query
  placeholder in the response.
- Note: this is a simulation. No real SQL execution happens. The "query" is a
  display string.

### B. Hardcoded Secret

`vulnerabilities.py` contains fake constants:

```python
DEMO_API_KEY = "DEMO_SECRET_123456789"
FAKE_DATABASE_URL = "postgresql://demo_user:DEMO_PASSWORD_123@localhost/demo"
```

These values are non-functional and exist only for source-code scanning.

### C. Path Traversal

At startup the app creates a fixed temp demo area:

```text
%TEMP%/vulnerable_backend_demo_files/
├── public/
│   └── report.txt
└── private/
    └── synthetic_secret.txt
```

Examples:

```bash
curl "http://127.0.0.1:8000/api/files/download?file=report.txt"
curl "http://127.0.0.1:8000/api/files/download?file=../private/synthetic_secret.txt"
curl "http://127.0.0.1:8000/api/files/download?file=../private/synthetic_secret.txt&safe=true"
```

- Vulnerable behavior: the `../` path reads the synthetic private file.
- Secure behavior (`safe=true`): returns 403 because the resolved path leaves
  the public folder.
- Safety limit: the vulnerable code still rejects paths outside the fixed temp
  demo root. Host files, environment files, and application secrets cannot be
  read. `private/synthetic_secret.txt` contains harmless fake text.

### D. IDOR

Static orders: `1001` and `1002` belong to `alice`; `2001` belongs to `bob`.

```bash
curl "http://127.0.0.1:8000/api/orders/1001?user_id=alice"
curl "http://127.0.0.1:8000/api/orders/2001?user_id=alice"
curl "http://127.0.0.1:8000/api/orders/2001?user_id=alice&safe=true"
```

- Vulnerable behavior: Alice can read Bob's order `2001`.
- Secure behavior (`safe=true`): returns 404 because the order owner does not
  match `user_id`.

### E. Improper Error Handling

```bash
curl "http://127.0.0.1:8000/api/debug/error"
curl "http://127.0.0.1:8000/api/debug/error?safe=true"
```

- Vulnerable behavior: returns HTTP 500 with a synthetic traceback, fake file
  path, fake database URL, and the fake `DEMO_API_KEY`.
- Secure behavior (`safe=true`): returns HTTP 500 with only
  `{"detail":"Internal server error"}`.
- The error is synthetic. No real exception or secret is exposed.

## Expected SecureOps Findings

| Finding | Location | Evidence |
| --- | --- | --- |
| Hardcoded secret | `vulnerabilities.py` | `DEMO_API_KEY = "DEMO_SECRET_123456789"`, `FAKE_DATABASE_URL` |
| Simulated SQL injection | `GET /api/users/search` | String-interpolated `simulated_query`; injection payload returns all users |
| Path traversal | `GET /api/files/download` | Unsanitized `file` joined to `PUBLIC_DIR`; `../` reaches private demo file |
| IDOR | `GET /api/orders/{order_id}` | Order lookup ignores `user_id` ownership |
| Improper error handling | `GET /api/debug/error` | Traceback, file path, fake key, and fake DB URL in 500 response |

Secure comparison implementations live next to each vulnerable function in
`vulnerabilities.py` and can be reached with `safe=true`.

## Deployment

This app is compatible with standard Python hosting services. Provide a start
command that binds to the platform port, for example on Render or Railway:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

On Windows:

```powershell
uvicorn main:app --host 0.0.0.0 --port 8000
```

Deployment notes:

- The temp demo directory is created at startup. On read-only or ephemeral
  filesystems, path examples depend on the system temp directory.
- Do not expose this app publicly outside an isolated, authorized test
  environment.
- No environment variables, database, or external services are required.

## Security Warning

This project is intentionally vulnerable. Use it only for authorized security
testing, scanner validation, and training in an isolated environment. The
authors accept no responsibility for misuse.
