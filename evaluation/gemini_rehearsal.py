"""Bounded extraction rehearsal; offline unless TWO explicit live flags are supplied."""
import argparse
from datetime import datetime, timedelta, timezone
import asyncio
import io
import json
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import httpx
from PIL import Image, ImageDraw
from app.providers.gemini import GeminiExtractor, ProviderUnavailable


def fictional_png():
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()
    image = Image.new("RGB", (800, 180), "white")
    draw = ImageDraw.Draw(image)
    for y, text in enumerate([
        "FICTIONAL DEMO ONLY - NOT A PRESCRIPTION",
        "Item: Demo Circle tablet. Quantity: 1. Time: 08:00.",
        f"Start: {today.isoformat()}. End: {(today + timedelta(days=1)).isoformat()}.",
        "No patient. No clinician. Never use for medical care.",
    ]):
        draw.text((20, 20 + y * 35), text, fill="black", font_size=20)
    output = io.BytesIO()
    image.save(output, format="PNG")
    return output.getvalue()


def offline_response(request):
    payload = {"items": [{"item_id": "source-1", "quantity": None,
                          "evidence": "FICTIONAL DEMO ONLY - NOT A PRESCRIPTION"}]}
    return httpx.Response(200, json={"candidates": [{"finishReason": "STOP",
        "content": {"parts": [{"text": json.dumps(payload)}]}}]})


async def rehearse(*, live=False, authorized=False, environ=None, transport=None):
    # Do not even read account configuration until explicit opt-in is complete.
    if live and not authorized:
        raise ValueError("Live mode requires --authorize-provider-request; it may incur provider charges")
    if not live and authorized:
        raise ValueError("Authorization flag requires --live")
    if live:
        env = os.environ if environ is None else environ
        key = env.get("MEDIBRIDGE_GEMINI_API_KEY") or env.get("GEMINI_API_KEY")
        model = env.get("MEDIBRIDGE_GEMINI_MODEL")
        if not key or not model:
            raise ValueError("Set an authorized Gemini key and explicit MEDIBRIDGE_GEMINI_MODEL locally")
        client = GeminiExtractor(key, model, transport=transport, retry_transient=False)
    else:
        # Never use real credentials or a caller's network transport in offline mode.
        client = GeminiExtractor("offline-placeholder", "offline-fixture",
                                 transport=httpx.MockTransport(offline_response))
    result = await asyncio.wait_for(client.extract(fictional_png(), "image/png"), timeout=105)
    return {"mode": "live" if live else "offline_mock", "provider_requests": 1 if live else 0,
            "fixture": "generated-fictional-png-v1", "item_count": len(result.items),
            "review_required": True, "published": False,
            "review_gate_present": "AI_EXTRACTED_REVIEW_REQUIRED" in result.unresolved_flags,
            "limitations": "Connectivity/schema rehearsal only; not extraction accuracy or clinical validation"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Send one fictional PNG to Gemini")
    parser.add_argument("--authorize-provider-request", action="store_true",
                        help="Confirm you authorize this one request and possible provider charges")
    parser.add_argument("--write-fixture", metavar="NEW.png", help="Offline only: exclusively create fictional PNG for reviewer UI")
    args = parser.parse_args(argv)
    if args.write_fixture:
        if args.live or args.authorize_provider_request:
            parser.error("--write-fixture is offline only and cannot be combined with live flags")
        try:
            with open(args.write_fixture, "xb") as destination:
                destination.write(fictional_png())
        except OSError:
            print(json.dumps({"status": "fixture_not_written", "hint": "Choose a new writable filename; existing files are never overwritten"}))
            return 1
        print(json.dumps({"status": "fictional_fixture_written", "provider_requests": 0, "review_required": True}))
        return 0
    try:
        report = asyncio.run(rehearse(live=args.live, authorized=args.authorize_provider_request))
    except (ValueError, ProviderUnavailable, TimeoutError):
        # Never print exception payloads, provider bodies, environment values, or keys.
        print(json.dumps({"status": "blocked_or_unavailable", "published": False,
            "hint": "Check both live flags, authorized key/model and provider access; manual review remains available"}))
        return 1
    print(json.dumps(report, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
