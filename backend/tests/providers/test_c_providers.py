import asyncio
import io
import json
import wave
import httpx
import pytest
from app.core.ports import SelectionContext
from app.providers.rules import RulesSelector
from app.providers.factory import build_extractor
from app.providers.gemini import GeminiExtractor, ProviderUnavailable
from app.providers.audio import AudioRequest, ElevenLabsSpeech, candidate_manifest


def run(awaitable):
    return asyncio.run(awaitable)


def context(**overrides):
    return SelectionContext(**dict(dict(version_id="v1", item_id="i1", dimension="quantity",
        allowed_variant_ids=["v-a", "v-b"]), **overrides))


def response(payload, finish="STOP"):
    return {"candidates": [{"finishReason": finish, "content": {"parts": [{"text": json.dumps(payload)}]}}]}


def extractor(body, status=200):
    return GeminiExtractor("test-not-a-key", "test-model", transport=httpx.MockTransport(
        lambda request: httpx.Response(status, json=body)))


def test_rules_use_only_allowed_unused_and_help():
    selector = RulesSelector()
    assert run(selector.select(context())).variant_id == "v-a"
    assert run(selector.select(context(attempts=[{"variant_id":"v-a"}]))).variant_id == "v-b"
    assert run(selector.select(context(allowed_variant_ids=[]))).variant_id is None
    assert run(selector.select(context(attempts=[{}, {}, {}]))).variant_id is None
    assert run(selector.select(context())).mode == "rules"


def test_factory_is_opt_in(monkeypatch):
    for key in ["MEDIBRIDGE_GEMINI_API_KEY", "GEMINI_API_KEY", "MEDIBRIDGE_GEMINI_MODEL"]:
        monkeypatch.delenv(key, raising=False)
    assert build_extractor() is None
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    assert build_extractor() is None
    monkeypatch.setenv("MEDIBRIDGE_GEMINI_MODEL", "test-model")
    assert isinstance(build_extractor(), GeminiExtractor)


def test_nullable_extraction_keeps_unknown_and_review_gate():
    result = run(extractor(response({"items":[{"item_id":"source-1", "quantity":None,
        "evidence":"fictional label unreadable"}]})).extract(b"fake", "image/png"))
    assert result.items[0].quantity is None
    assert result.items[0].times == []
    assert "AI_EXTRACTED_REVIEW_REQUIRED" in result.unresolved_flags


@pytest.mark.parametrize("body", [
    {}, {"promptFeedback":{"blockReason":"SAFETY"}},
    response({"items":[{"item_id":"x"}]}, "MAX_TOKENS"),
    response({"items":[{"item_id":"x", "quantity":True}]}),
    response({"items":[{"item_id":"x"}], "approved":True}),
    response({"items":[{"item_id":"x"},{"item_id":"x"}]}),
])
def test_bad_output_fails_closed(body):
    with pytest.raises(ProviderUnavailable):
        run(extractor(body).extract(b"fake", "image/png"))


def test_http_failure_sanitized():
    with pytest.raises(ProviderUnavailable) as error:
        run(extractor({"secret":"do-not-log"}, 429).extract(b"fake", "image/png"))
    assert "do-not-log" not in str(error.value)


def test_timeout_sanitized():
    def fail(request):
        raise httpx.ReadTimeout("private token")
    with pytest.raises(ProviderUnavailable) as error:
        run(GeminiExtractor("secret", "test", transport=httpx.MockTransport(fail)).extract(b"fake", "image/png"))
    assert "private" not in str(error.value)


def test_request_contract_and_no_key_in_url():
    def handler(request):
        assert "test-key" not in str(request.url)
        assert request.headers["x-goog-api-key"] == "test-key"
        payload = json.loads(request.content)
        assert payload["generationConfig"]["responseMimeType"] == "application/json"
        assert payload["contents"][0]["parts"][0]["inlineData"]["mimeType"] == "image/png"
        return httpx.Response(200, json=response({"items":[{"item_id":"x"}]}))
    result = run(GeminiExtractor("test-key","test",transport=httpx.MockTransport(handler)).extract(b"fake","image/png"))
    assert "x:SOURCE_EVIDENCE_REQUIRED" in result.unresolved_flags


def request():
    return AudioRequest("மீண்டும் கேளுங்கள்", "v1", "i1", "quantity", "ta", "test-voice", "eleven_v3")


def wav_data():
    data=io.BytesIO()
    with wave.open(data,"wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(22050); wav.writeframes(b"\0\0"*100)
    return data.getvalue()


def test_manifest_pending_and_scope_bound():
    req=request(); manifest=candidate_manifest(req,wav_data(),source="local_recording")
    assert manifest["review_status"] == "pending" and manifest["reviewer"] is None
    assert manifest["linguistic_review"] == "not_performed"
    changed=AudioRequest(**{**req.__dict__,"version_id":"v2"})
    assert req.cache_key() != changed.cache_key()
    with pytest.raises(ValueError): candidate_manifest(req,b"bad",source="local_recording")
    with pytest.raises(ValueError): candidate_manifest(req,wav_data()[:-1],source="local_recording")


def test_speech_mock_returns_candidate_not_approved():
    def handler(http_request):
        assert http_request.url.params["output_format"] == "pcm_22050"
        assert json.loads(http_request.content)["language_code"] == "ta"
        return httpx.Response(200, content=b"\0\0"*100)
    data, manifest=run(ElevenLabsSpeech("fake",transport=httpx.MockTransport(handler)).synthesize(request()))
    assert data.startswith(b"RIFF")
    assert manifest["review_status"] == "pending"


def test_speech_bad_bytes_fail_closed():
    with pytest.raises(ProviderUnavailable):
        run(ElevenLabsSpeech("fake",transport=httpx.MockTransport(
            lambda req:httpx.Response(200,content=b"odd"))).synthesize(request()))


def test_candidate_cli_never_overwrites_review(tmp_path):
    from app.providers.audio_candidate import main
    source=tmp_path / "request.json"; wav=tmp_path / "clip.wav"; output=tmp_path / "candidate.json"
    source.write_text(json.dumps(request().__dict__))
    wav.write_bytes(wav_data())
    main([str(source),str(wav),str(output)])
    assert json.loads(output.read_text(encoding="utf-8"))["review_status"] == "pending"
    with pytest.raises(FileExistsError): main([str(source),str(wav),str(output)])

def test_english_speech_preserves_language_and_pending_review():
    import dataclasses
    english=dataclasses.replace(request(),language='en',script='Show one dot in this exercise.')
    def handler(http_request):
        body=json.loads(http_request.content)
        assert body['language_code']=='en'
        assert body['text']==english.script
        return httpx.Response(200,content=b'\0\0'*100,headers={'character-cost':'15','request-id':'fictional-test'})
    data,manifest=run(ElevenLabsSpeech('fake',transport=httpx.MockTransport(handler)).synthesize(english))
    assert manifest['language']=='en' and manifest['review_status']=='pending'
    assert manifest['provider_reported_character_cost']==15


def test_fallback_keeps_review_gate():
    paths = []
    def handler(request):
        paths.append(request.url.path)
        if len(paths) < 3:
            return httpx.Response(503)
        return httpx.Response(200, json=response({"items": [{"item_id": "source-1", "evidence": "fixture"}]}))

    adapter = GeminiExtractor("fake", "primary", transport=httpx.MockTransport(handler))
    result = run(adapter.extract(b"fake", "image/png"))
    assert paths[0] == paths[1]
    assert paths[2].endswith("/gemini-3.1-flash-lite:generateContent")
    assert "AI_EXTRACTED_REVIEW_REQUIRED" in result.unresolved_flags


def test_hydrogen_bounded_transcription_timeout(caplog):
    calls = []
    def delay(req):
        calls.append(json.loads(req.content)["generationConfig"])
        raise httpx.ReadTimeout("private payload")
    adapter = GeminiExtractor("fake", "gemini-4-hydrogen", transport=httpx.MockTransport(delay))
    with pytest.raises(TimeoutError):
        run(adapter.extract(b"fake", "image/png"))
    assert len(calls) == 3
    assert "thinkingConfig" not in calls[-1]
    assert calls[0]["thinkingConfig"]["thinkingLevel"] == "LOW"
    assert "private payload" not in caplog.text
