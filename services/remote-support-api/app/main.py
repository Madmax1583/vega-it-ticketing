"""Minimal Phase 1 control-plane scaffold.

No database, identity provider, device enrollment, or remote-control
capabilities are connected in this initial scaffold.
"""
from fastapi import FastAPI

app = FastAPI(
    title="VEGA Remote Support Control Plane",
    version="0.1.0",
    docs_url="/docs",
    redoc_url=None,
)


@app.get("/health", tags=["operations"])
def health() -> dict[str, str]:
    """Liveness endpoint; intentionally returns no infrastructure details."""
    return {"status": "ok"}


@app.get("/ready", tags=["operations"])
def readiness() -> dict[str, str]:
    """Scaffold readiness only; does not imply database/identity readiness."""
    return {"status": "scaffold-ready"}
