"""Agentic CTF setup check.

Usage:  python check_setup.py ROLL_NUMBER SETUP_CODE
(or .\\check.ps1 / ./check.sh, which set up .venv first)

Checks Python, ADK, your API key and one real Gemini call, then reports the result to
the event platform. Your API key never leaves this laptop: the report holds only your
roll number, setup code, Python and ADK versions, and whether the model call worked.
"""
import http.client
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

PLATFORM_URL = "https://ctf-web-744436426679.asia-south1.run.app"  # CTF_PLATFORM_URL overrides it
MODEL = os.environ.get("CTF_MODEL", "gemini-2.5-flash")
ENV_FILE = Path(__file__).resolve().parent / ".env"
EXAMPLE_KEY = "paste-your-ai-studio-key-here"
MIN_PYTHON = (3, 11)  # google-adk 2.x requires Python 3.11+
UPDATE_HINT = "update this folder (git pull, or download the ZIP again)"


def _pass(what: str) -> None:
    print(f"[PASS] {what}")


def _fail(what: str, fix: str) -> None:
    print(f"[FAIL] {what} — {fix}")


def _real_model_call(prompt: str) -> str:
    from google import genai

    reply = genai.Client().models.generate_content(model=MODEL, contents=prompt)
    return reply.text or ""


def _real_post(url: str, payload: dict) -> tuple[int, dict]:
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:  # the platform answered with an error message
        try:
            return e.code, json.load(e)
        except ValueError:
            return e.code, {"message": f"Platform error {e.code}"}


def _model_error_hint(exc: Exception) -> str:
    code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    if code in (400, 401, 403):
        return "key rejected — create a new key in AI Studio with a personal Gmail"
    if code == 404:
        return f"model not available — {UPDATE_HINT}, then run again"
    if code == 429:
        return "quota hit — wait a minute and run again"
    if isinstance(exc, (ConnectionError, OSError)) or "connect" in type(exc).__name__.lower():
        return "no internet — check your connection and run again"
    return f"model call failed ({type(exc).__name__}) — ask in the help group"


def main(argv: list[str], model_call=None, post=None) -> int:
    if len(argv) != 2:
        print(r"Usage: powershell -ExecutionPolicy Bypass -File .\check.ps1 ROLL_NUMBER SETUP_CODE")
        print("   or: ./check.sh ROLL_NUMBER SETUP_CODE   (your setup code is on your Team page)")
        return 2
    roll, code = argv
    model_call = model_call or _real_model_call
    post = post or _real_post
    local_ok = True

    # 1. Python
    py = ".".join(map(str, sys.version_info[:3]))
    if tuple(sys.version_info[:2]) >= MIN_PYTHON:
        _pass(f"Python {py}")
    else:
        local_ok = False
        _fail(f"Python {py}", "install Python 3.11 or newer")

    # 2. ADK
    adk = ""
    try:
        import importlib.metadata

        import google.adk  # noqa: F401

        adk = importlib.metadata.version("google-adk")
        _pass(f"Google ADK {adk}")
    except Exception:
        local_ok = False
        _fail("Google ADK", "run: python -m pip install -r requirements.txt")

    # 3. API key
    try:
        from dotenv import load_dotenv

        load_dotenv(ENV_FILE, override=False)
    except ImportError:
        pass
    key = os.environ.get("GOOGLE_API_KEY", "").strip()
    has_key = bool(key) and key != EXAMPLE_KEY
    if has_key:
        _pass(f"Gemini API key found ({len(key)} characters)")
    else:
        local_ok = False
        _fail("Gemini API key", "copy .env.example to .env and paste your AI Studio key")

    # 4. One real model call
    model_ok = False
    if has_key:
        try:
            model_ok = "ok" in model_call("Reply with the word OK").lower()
            if model_ok:
                _pass(f"Gemini replied ({MODEL})")
            else:
                _fail("Gemini reply", "the model answered oddly — run again")
        except Exception as e:  # report every failure as a hint, never a traceback
            _fail("Gemini call", _model_error_hint(e))
    else:
        print("[SKIP] Gemini call — needs an API key first")
    local_ok = local_ok and model_ok

    # 5. Report to the platform
    base = os.environ.get("CTF_PLATFORM_URL", PLATFORM_URL).rstrip("/")
    if "REPLACE-AFTER-DEPLOY" in base:
        print("Platform not live yet — your laptop is "
              + ("ready" if local_ok else "not ready yet")
              + f". Once registration opens, {UPDATE_HINT} and run this again to get verified.")
        return 0 if local_ok else 1
    payload = {"roll": roll, "code": code, "python": py, "adk": adk, "model_ok": model_ok}
    try:
        status, body = post(f"{base}/api/setup-check", payload)
    except OSError:
        print(f"Could not reach the platform at {base} — check your internet and run again.")
        return 1
    except (ValueError, http.client.HTTPException):  # e.g. a Wi-Fi login page instead of JSON
        print(f"Got an unexpected reply from {base} — if your Wi-Fi needs a login, sign in and run again.")
        return 1
    if not isinstance(body, dict):
        print(f"Got an unexpected reply from {base} — ask in the help group.")
        return 1
    print(f"Platform: {body.get('message', 'no message')}")
    return 0 if local_ok and status == 200 and body.get("status") == "verified" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
