import asyncio
import base64
import importlib.util
import io
import json
from pathlib import Path
import httpx
from PIL import Image
import pytest

SPEC = importlib.util.spec_from_file_location("rehearsal", Path(__file__).resolve().parents[3] / "evaluation/gemini_rehearsal.py")
m = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(m)


def test_offline_ignores_keys_and_transport():
    def forbidden(request):
        pytest.fail("offline mode attempted supplied transport")
    result = asyncio.run(m.rehearse(environ={"MEDIBRIDGE_GEMINI_API_KEY": "secret"},
                                   transport=httpx.MockTransport(forbidden)))
    assert result["mode"] == "offline_mock"
    assert result["provider_requests"] == 0
    assert result["review_required"] and result["review_gate_present"]
    assert result["published"] is False


@pytest.mark.parametrize("args", [{"live": True}, {"authorized": True},
    {"live": True, "authorized": True, "environ": {}},
    {"live": True, "authorized": True, "environ": {"MEDIBRIDGE_GEMINI_API_KEY": "secret", "MEDIBRIDGE_GEMINI_MODEL": "../invalid"}}])
def test_gates_before_request(args):
    with pytest.raises(ValueError):
        asyncio.run(m.rehearse(**args, transport=httpx.MockTransport(lambda r: pytest.fail("request sent"))))


def test_opt_in_sends_exactly_one_generated_png_and_keeps_review():
    calls = []
    def handler(request):
        calls.append(request)
        body = json.loads(request.content)
        data = body["contents"][0]["parts"][0]["inlineData"]
        assert data["mimeType"] == "image/png"
        assert base64.b64decode(data["data"]) == m.fictional_png()
        assert Image.open(io.BytesIO(base64.b64decode(data["data"]))).size == (800, 180)
        assert request.headers["x-goog-api-key"] == "canonical-test"
        return m.offline_response(request)
    result = asyncio.run(m.rehearse(live=True, authorized=True,
        environ={"MEDIBRIDGE_GEMINI_API_KEY": "canonical-test", "GEMINI_API_KEY": "legacy-test",
                 "MEDIBRIDGE_GEMINI_MODEL": "test-model"}, transport=httpx.MockTransport(handler)))
    assert len(calls) == 1
    assert result["review_required"] and result["review_gate_present"]
    assert "canonical-test" not in json.dumps(result)


def test_cli_default_and_gate(capsys):
    assert m.main([]) == 0
    assert '"offline_mock"' in capsys.readouterr().out
    assert m.main(["--live"]) == 1
    assert '"published": false' in capsys.readouterr().out


def test_write_fixture_exclusive_and_offline(tmp_path):
    path = tmp_path / "fictional.png"
    assert m.main(["--write-fixture", str(path)]) == 0
    original = path.read_bytes()
    assert original.startswith(b"\x89PNG")
    assert m.main(["--write-fixture", str(path)]) == 1
    assert path.read_bytes() == original
    with pytest.raises(SystemExit):
        m.main(["--write-fixture", str(path), "--live"])
