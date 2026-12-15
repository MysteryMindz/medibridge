from uuid import uuid4
from fastapi import FastAPI, Request
from .core.models import Envelope
from .core.database import Database
from .api.workflow import router, Failure, event
from .api.onboarding import Handoffs, router as onboarding_router
from .api.caregiver_intelligence import router as caregiver_intelligence_router
from .api.appearance import router as appearance_router
from .api.review import router as review_router
from .api.teachback import router as teachback_router
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from datetime import datetime, timezone
from pathlib import Path
import json
import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse


def create_app(database_path=None, sessions=None, clock=None, extractor=None, selector=None, *, provider_status=None):
    app = FastAPI(title="MediBridge", version="0.1.0")
    root = Path(__file__).resolve().parents[2]
    data_dir = Path(os.environ.get("MEDIBRIDGE_DATA_DIR",str(root/".local")))
    app.state.database = Database(database_path or data_dir/"medibridge.db")
    app.state.handoffs = Handoffs()
    app.state.extractor = extractor
    app.state.selector = selector
    app.state.provider_status = provider_status or {
        "provider_mode": "adapter_injected" if extractor else "manual",
        "selector_mode": "adapter_injected" if selector else "rules",
    }
    path = data_dir/'sessions.json'
    app.state.sessions = sessions if sessions is not None else (json.loads(path.read_text()) if path.exists() else {})
    app.state.clock = clock or (lambda: datetime.now(timezone.utc))

    @app.exception_handler(Failure)
    async def workflow_error(request: Request, exc: Failure):
        actor = getattr(request.state, 'identity', None)
        if actor:
            with app.state.database.transaction() as db:
                event(db, actor, 'BLOCKED_'+exc.code, request.url.path, app.state.clock())
        return JSONResponse(status_code=exc.status, content={'request_id':request.state.request_id,'code':exc.code,'details':exc.details})

    @app.exception_handler(RequestValidationError)
    async def malformed(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422,content={'request_id':request.state.request_id,'code':'INVALID_REQUEST','details':[]})

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        request.state.request_id = str(uuid4())
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.get("/api/v1/health", response_model=Envelope)
    def health(request: Request):
        return {"request_id": request.state.request_id, "data": {"status": "ok", **app.state.provider_status}}

    app.include_router(caregiver_intelligence_router)
    app.include_router(appearance_router)
    app.include_router(review_router)
    app.include_router(teachback_router)
    app.include_router(onboarding_router)
    app.include_router(router)
    frontend = root/"frontend"/"dist"
    if (frontend/"index.html").exists():
        app.mount("/assets", StaticFiles(directory=frontend/"assets"), name="frontend-assets")
        @app.get("/sw.js", include_in_schema=False)
        def service_worker():
            return FileResponse(frontend/"sw.js", media_type="text/javascript")

        @app.get("/", include_in_schema=False)
        @app.get("/reviewer", include_in_schema=False)
        @app.get("/patient", include_in_schema=False)
        @app.get("/caregiver", include_in_schema=False)
        def index():
            return FileResponse(frontend/"index.html")
    return app


def create_runtime_app(database_path=None, sessions=None, clock=None):
    """Process-environment wiring; configuring an adapter is not a live test.

    create_app stays injection-only so tests never inherit real provider access.
    No provider request is made while constructing the application.
    """
    from .providers.factory import build_extractor, build_selector

    extractor = build_extractor()
    selector = build_selector()
    return create_app(
        database_path, sessions, clock, extractor, selector,
        provider_status={
            "provider_mode": "gemini_configured" if extractor else "manual",
            "selector_mode": getattr(selector, "status", "rules"),
            "live_provider_verified": False,
        },
    )


app = create_runtime_app()
