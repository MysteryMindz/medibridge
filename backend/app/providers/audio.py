"""Offline-first candidate audio preparation; never approves or publishes assets."""
import hashlib
import io
import json
import re
import wave
from dataclasses import dataclass
import httpx
from .gemini import ProviderUnavailable


@dataclass(frozen=True)
class AudioRequest:
    script: str
    version_id: str
    item_id: str
    dimension: str
    language: str
    voice_id: str
    model_id: str

    def validate(self):
        if not self.script.strip() or len(self.script) > 3000:
            raise ValueError("A bounded nonempty script is required")
        if self.language not in {"en", "ta"} or self.dimension not in {"package", "quantity", "time"}:
            raise ValueError("Only scoped English/Tamil demonstration variants are supported")
        for value in (self.version_id, self.item_id, self.voice_id, self.model_id):
            if not re.fullmatch(r"[A-Za-z0-9._-]{1,120}", value):
                raise ValueError("Invalid scoped audio identifier")

    def cache_key(self):
        self.validate()
        return hashlib.sha256(json.dumps(self.__dict__, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def candidate_manifest(request: AudioRequest, wav_bytes: bytes, *, source: str) -> dict:
    request.validate()
    if source not in {"local_recording", "elevenlabs_candidate"}:
        raise ValueError("Unknown audio provenance")
    if len(wav_bytes) > 8 * 1024 * 1024:
        raise ValueError("Audio too large")
    try:
        with wave.open(io.BytesIO(wav_bytes), "rb") as wav:
            frames, rate = wav.getnframes(), wav.getframerate()
            if (wav.getnchannels() not in (1, 2) or wav.getsampwidth() not in (1, 2, 3, 4)
                    or not 8000 <= rate <= 96000 or not frames
                    or not 0 < frames / rate <= 180 or wav.getcomptype() != "NONE"):
                raise ValueError("Invalid audio duration/encoding")
            if len(wav.readframes(frames)) != frames * wav.getsampwidth() * wav.getnchannels():
                raise ValueError("Truncated audio")
            duration = frames / rate
    except (wave.Error, EOFError, ZeroDivisionError):
        raise ValueError("Valid PCM WAV required") from None
    return {**request.__dict__, "cache_key": request.cache_key(),
            "audio_sha256": hashlib.sha256(wav_bytes).hexdigest(), "duration_seconds": duration,
            "source": source, "review_status": "pending", "reviewer": None,
            "clinical_review": "not_performed", "linguistic_review": "not_performed"}


class ElevenLabsSpeech:
    def __init__(self, api_key: str, *, transport=None, timeout: float = 20):
        if not api_key:
            raise ValueError("API key required")
        self._key, self._transport, self.timeout = api_key, transport, timeout

    async def synthesize(self, request: AudioRequest) -> tuple[bytes, dict]:
        request.validate()
        try:
            async with httpx.AsyncClient(transport=self._transport, timeout=self.timeout,
                                         follow_redirects=False, trust_env=False) as client:
                response = await client.post(
                    f"https://api.elevenlabs.io/v1/text-to-speech/{request.voice_id}",
                    params={"output_format": "pcm_22050"}, headers={"xi-api-key": self._key},
                    json={"text": request.script, "model_id": request.model_id, "language_code": request.language})
                response.raise_for_status()
            pcm = response.content
            if not pcm or len(pcm) % 2 or len(pcm) > 22050 * 2 * 180:
                raise ValueError("Invalid PCM response")
            output = io.BytesIO()
            with wave.open(output, "wb") as wav:
                wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(22050); wav.writeframes(pcm)
            data = output.getvalue()
            manifest=candidate_manifest(request, data, source="elevenlabs_candidate")
            cost=response.headers.get("character-cost", "")
            manifest["provider_reported_character_cost"]=int(cost) if cost.isdigit() else None
            manifest["provider_request_id"]=response.headers.get("request-id")
            return data, manifest
        except (httpx.HTTPError, ValueError) as exc:
            raise ProviderUnavailable("Speech generation unavailable; use a reviewed local recording") from None
