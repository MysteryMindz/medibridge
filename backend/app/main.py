from uuid import uuid4
from fastapi import FastAPI, Request
from .core.models import Envelope
from .core.database import Database
from .api.workflow import router, Failure
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from datetime import datetime, timezone
from pathlib import Path
import json


def create_app(database_path='.local/medibridge.db', sessions=None, clock=None):
    app = FastAPI(title="MediBridge", version="0.1.0")
    app.state.database = Database(database_path)
    path = Path('.local/sessions.json')
    app.state.sessions = sessions if sessions is not None else (json.loads(path.read_text()) if path.exists() else {})
    app.state.clock = clock or (lambda: datetime.now(timezone.utc))

    @app.exception_handler(Failure)
    async def workflow_error(request: Request, exc: Failure):
        return JSONResponse(status_code=exc.status, content={'request_id':request.state.request_id,'code':exc.code,'details':exc.details})

    @app.exception_handler(RequestValidationError)
    async def malformed(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422,content={'request_id':request.state.request_id,'code':'INVALID_REQUEST','details':[]})

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        request.state.request_id = str(uuid4())
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.get("/api/v1/health", response_model=Envelope)
    def health(request: Request):
        return {"request_id": request.state.request_id, "data": {"status": "ok", "provider_mode": "fixture"}}

    app.include_router(router)
    return app


app = create_app()
