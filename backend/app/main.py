from uuid import uuid4
from fastapi import FastAPI, Request
from .core.models import Envelope
from .core.database import Database


def create_app(database_path='.local/medibridge.db'):
    app = FastAPI(title="MediBridge", version="0.1.0")
    app.state.database = Database(database_path)

    @app.middleware("http")
    async def request_id(request: Request, call_next):
        request.state.request_id = str(uuid4())
        response = await call_next(request)
        response.headers["X-Request-ID"] = request.state.request_id
        return response

    @app.get("/api/v1/health", response_model=Envelope)
    def health(request: Request):
        return {"request_id": request.state.request_id, "data": {"status": "ok", "provider_mode": "fixture"}}

    return app


app = create_app()
