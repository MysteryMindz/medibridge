"""Entry-point wiring and reviewer safety checks; no live provider calls."""
import json

import pytest
from fastapi.testclient import TestClient
from app.main import create_app, create_runtime_app
from app.providers import factory
from app.core.ports import ExtractionResult
from test_workflow import BASE, SESSIONS, call, approve
from test_extensions import image_bytes, upload


def source_draft(client):
    asset = upload(client, image_bytes(), "image/png").json()["data"]["asset_id"]
    return call(client, "POST", "/drafts/from-source", body={"source_id": asset}).json()["data"]


def test_runtime_defaults_are_manual_and_rules(tmp_path, monkeypatch):
    for key in ("MEDIBRIDGE_GEMINI_API_KEY", "GEMINI_API_KEY", "MEDIBRIDGE_GEMINI_MODEL"):
        monkeypatch.delenv(key, raising=False)
    with TestClient(create_runtime_app(tmp_path / "runtime.db", SESSIONS)) as client:
        health = client.get("/api/v1/health").json()["data"]
        assert health == {"status": "ok", "provider_mode": "manual", "selector_mode": "rules", "live_provider_verified": False}
        draft = source_draft(client)
        response = call(client, "POST", f"/drafts/{draft['id']}/extract", body={"expected_revision": 1})
        assert response.status_code == 503
        assert response.json()["code"] == "PROVIDER_UNAVAILABLE"


def test_runtime_factory_uses_adapters_without_claiming_live_verification(tmp_path, monkeypatch):
    class Extractor:
        calls = 0
        async def extract(self, image, mime_type):
            self.calls += 1
            assert mime_type == "image/png"
            return ExtractionResult(items=BASE["items"])
    extractor = Extractor()
    selector = object()
    monkeypatch.setattr(factory, "build_extractor", lambda: extractor)
    monkeypatch.setattr(factory, "build_selector", lambda: selector)
    app = create_runtime_app(tmp_path / "runtime.db", SESSIONS)
    assert app.state.selector is selector
    assert extractor.calls == 0
    with TestClient(app) as client:
        health = client.get("/api/v1/health").json()["data"]
        assert health["provider_mode"] == "gemini_configured"
        assert health["live_provider_verified"] is False
        draft = source_draft(client)
        extracted = call(client, "POST", f"/drafts/{draft['id']}/extract", body={"expected_revision": 1})
        assert extracted.status_code == 200
        assert extracted.json()["data"]["approved"] is False
        assert extractor.calls == 1
        assert call(client, "GET", "/patient/plan", "patient").status_code == 409
        assert approve(client, extracted.json()["data"]).status_code == 200


@pytest.mark.parametrize("failure", ["exception", "invalid"])
def test_bad_provider_preserves_draft_and_does_not_leak_error(tmp_path, failure):
    class Broken:
        async def extract(self, image, mime_type):
            if failure == "exception":
                raise RuntimeError("secret-provider-key-and-source")
            return {"items": [], "unexpected": "secret-provider-key-and-source"}
    with TestClient(create_app(tmp_path / "test.db", SESSIONS, extractor=Broken())) as client:
        draft = source_draft(client)
        response = call(client, "POST", f"/drafts/{draft['id']}/extract", body={"expected_revision": 1})
        assert response.status_code == 503
        assert "secret-provider" not in response.text
        saved = call(client, "GET", f"/drafts/{draft['id']}").json()["data"]
        assert saved["revision"] == 1
        assert saved["items"] == draft["items"]
        assert saved["unresolved_flags"] == draft["unresolved_flags"]
        assert approve(client, saved).status_code == 409
        # Manual correction remains possible after a provider failure.
        patched = call(client, "PATCH", f"/drafts/{draft['id']}", body={**BASE, "source_reference": draft["source_reference"], "expected_revision": 1})
        assert patched.status_code == 200, patched.text
        assert approve(client, patched.json()["data"]).status_code == 200


def test_create_app_stays_injection_only_when_environment_has_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIBRIDGE_GEMINI_API_KEY", "not-a-real-key")
    monkeypatch.setenv("MEDIBRIDGE_GEMINI_MODEL", "explicit-test-model")
    app = create_app(tmp_path / "test.db", SESSIONS)
    assert app.state.extractor is None


def test_data_directory_loads_scoped_sessions(tmp_path, monkeypatch):
    monkeypatch.setenv("MEDIBRIDGE_DATA_DIR", str(tmp_path))
    (tmp_path / "sessions.json").write_text(json.dumps(SESSIONS))
    with TestClient(create_app()) as client:
        assert call(client, "GET", "/session", "reviewer").json()["data"]["role"] == "reviewer"
        assert client.get("/api/v1/session").status_code == 401
    assert (tmp_path / "medibridge.db").exists()


def test_invalid_model_configuration_preserves_manual_runtime(tmp_path, monkeypatch):
    from app.main import create_runtime_app
    from fastapi.testclient import TestClient

    monkeypatch.setenv("MEDIBRIDGE_GEMINI_API_KEY", "fictional-test-key")
    monkeypatch.setenv("MEDIBRIDGE_GEMINI_MODEL", "invalid/model")
    with TestClient(create_runtime_app(tmp_path / "invalid-model.db")) as client:
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["data"]["provider_mode"] == "manual"


@pytest.mark.parametrize("status, clue", [(429, "quota"), (503, "server error"),
                                         (403, "configured model"), (200, "validated")])
def test_provider_guidance_is_sanitized_and_retries_only_transient_errors(tmp_path, status, clue):
    import httpx
    from app.providers.gemini import GeminiExtractor
    calls = []
    def fail(request):
        calls.append(1)
        return httpx.Response(status, json={"error": "private-provider-response"})

    adapter = GeminiExtractor("private-key", "test", transport=httpx.MockTransport(fail))
    with TestClient(create_app(tmp_path / "demo.db", SESSIONS, extractor=adapter)) as client:
        draft = source_draft(client)
        response = call(client, "POST", f"/drafts/{draft['id']}/extract", body={"expected_revision": 1})
        assert response.status_code == 503 and len(calls) == (3 if status in (429, 503) else 1)
        assert clue in response.json()["details"][0]
        assert "private-" not in response.text
        saved = call(client, "GET", f"/drafts/{draft['id']}").json()["data"]
        assert saved["revision"] == 1 and not saved["approved"]
