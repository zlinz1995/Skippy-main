from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse

from ..recovery import process_recovery_request
from .schemas import RecoveryRequest, RecoveryResult
from .ui import INDEX_HTML


def create_app() -> FastAPI:
    app = FastAPI(
        title="Identity Recovery Web Interface",
        docs_url=None,
        redoc_url=None,
        openapi_url=None,
    )

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        return HTMLResponse(INDEX_HTML)

    @app.get("/healthz")
    def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/api/recovery", response_model=RecoveryResult)
    def submit_recovery_request(payload: RecoveryRequest):
        try:
            return process_recovery_request(**payload.to_engine_kwargs())
        except (TypeError, ValueError) as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    return app


app = create_app()

__all__ = ["app", "create_app"]
