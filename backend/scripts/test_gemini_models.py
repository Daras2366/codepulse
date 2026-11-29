"""Opt-in Gemini capability probe. Run from backend with --list, then --models ID.

Each selected model consumes one request per selected capability. No retries.
"""
import argparse
import os
import time
from pathlib import Path
from types import SimpleNamespace

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)


def error_detail(exc):
    status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    if status == 429:
        return "HTTP 429 quota/rate limit"
    if status == 503:
        return "HTTP 503 provider overload"
    if status == 404:
        return "HTTP 404 model unavailable"
    if status in (401, 403):
        return f"HTTP {status} authentication/access"
    if status == 400:
        return "HTTP 400 unsupported capability or invalid request"
    return f"HTTP {status} provider error" if status else type(exc).__name__


def probe(label, call):
    start = time.monotonic()
    try:
        result = call()
        if label == "interactions":
            valid = bool(result.output_text)
        elif label == "tools":
            valid = bool(getattr(result, "function_calls", None))
        elif label == "structured":
            import json
            valid = bool(json.loads(result.text).get("ok"))
        else:
            valid = bool(getattr(result, "text", None))
        if not valid:
            raise ValueError("Empty response or unsupported capability")
        outcome = "OK"
    except Exception as exc:
        # Never print raw exception text: SDK errors can contain request URLs.
        detail = error_detail(exc)
        if isinstance(exc, ValueError):
            detail = "unsupported or empty response"
        outcome = "FAIL " + detail
    print(f"  {label:14} {outcome:35} {time.monotonic() - start:.2f}s")
    return outcome == "OK"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List models; no generation calls")
    parser.add_argument("--models", nargs="+", metavar="ID", help="Exact model IDs to test")
    parser.add_argument("--capabilities", nargs="+", choices=["text", "stream", "interactions", "structured", "tools"],
                        default=["text", "stream", "interactions", "structured", "tools"])
    args = parser.parse_args()
    if not args.list and not args.models:
        parser.error("Use --list or --models; generation is never started implicitly")
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        parser.error("GEMINI_API_KEY is missing from the environment or backend/.env")
    client = genai.Client(api_key=key, http_options={"timeout": 30000, "retry_options": {"attempts": 1}})
    if args.list:
        try:
            for model in client.models.list():
                print(model.name)
        except Exception as exc:
            print(f"Model listing failed: {error_detail(exc)}")
            return 1
    if not args.models:
        return 0
    summary = {}
    for model in args.models:
        print(f"Model: {model}")
        def stream_call():
            chunks = client.models.generate_content_stream(model=model, contents="Reply with OK.")
            return SimpleNamespace(text="".join(chunk.text or "" for chunk in chunks))

        calls = {
            "text": lambda: client.models.generate_content(model=model, contents="Reply with OK."),
            "stream": stream_call,
            "interactions": lambda: client.interactions.create(model=model, input="Reply with OK.", store=False),
            "structured": lambda: client.models.generate_content(model=model, contents="Return {\"ok\":true}.",
                config=types.GenerateContentConfig(response_mime_type="application/json",
                    response_schema={"type": "OBJECT", "properties": {"ok": {"type": "BOOLEAN"}}, "required": ["ok"]})),
            "tools": lambda: client.models.generate_content(model=model, contents="Call check_ready now.",
                config=types.GenerateContentConfig(
                    tools=[types.Tool(function_declarations=[types.FunctionDeclaration(
                        name="check_ready", description="Check readiness", parameters={"type": "object", "properties": {}})])],
                    tool_config=types.ToolConfig(function_calling_config=types.FunctionCallingConfig(mode="ANY")),
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))),
        }
        summary[model] = {name: probe(name, calls[name]) for name in args.capabilities}
    print("\nCompatibility (selected probes only):")
    for model, results in summary.items():
        chat = results.get("tools") and results.get("stream")
        recs = results.get("tools") and results.get("structured")
        print(f"  {model}: streaming chat {'likely' if chat else 'unverified'}; recommendations {'likely' if recs else 'unverified'}; legacy Interactions {'yes' if results.get('interactions') else 'no/unverified'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
