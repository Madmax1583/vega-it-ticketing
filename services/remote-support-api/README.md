# VEGA Remote Support Control Plane

Phase 1 local scaffold for a separate FastAPI service. This service is intentionally
isolated from the Streamlit ticketing application.

## Current scope

- Minimal FastAPI application.
- Non-sensitive liveness endpoint: `GET /health`.
- Scaffold-only readiness endpoint: `GET /ready`.
- Basic API tests.

## Not implemented

There is no database connection, operator authentication, device enrollment,
credential issuance, heartbeat, revocation, WebSocket signaling, screen capture,
remote input, file transfer, or unattended access in this scaffold.

The `/ready` response means only that the scaffold is running. It does not
represent readiness for production or pilot use.

## Local setup (PowerShell)

```powershell
cd services/remote-support-api
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:PYTHONPATH = (Get-Location).Path
uvicorn app.main:app --host 127.0.0.1 --port 8001
```

OpenAPI docs are available at `http://127.0.0.1:8001/docs` during local development.

## Run tests

From `services/remote-support-api` with the virtual environment activated:

```powershell
$env:PYTHONPATH = (Get-Location).Path
pytest -q
```

Bind to loopback for local development. Do not expose this service publicly or
connect it to production data until the Phase 1 security gates are completed.
