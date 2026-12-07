import urllib.error

import pytest

import check_setup

KEY = "fake-test-key-not-a-real-credential-0001"
LIVE_URL = "https://ctf-web-744436426679.asia-south1.run.app"
PLACEHOLDER_URL = "https://REPLACE-AFTER-DEPLOY.invalid"


class Http429(Exception):
    code = 429


@pytest.fixture(autouse=True)
def env(monkeypatch, tmp_path):
    monkeypatch.setattr(check_setup, "ENV_FILE", tmp_path / ".env")  # no real .env
    monkeypatch.setenv("GOOGLE_API_KEY", KEY)
    monkeypatch.setenv("CTF_PLATFORM_URL", "http://platform.test")


def recorder(status=200, body=None):
    sent = []

    def post(url, payload):
        sent.append((url, payload))
        return status, body or {"status": "verified", "message": "Setup verified. See you on Day 1."}

    post.sent = sent
    return post


def ok_model(prompt):
    return "OK"


def test_all_pass_and_platform_verified_exit_0(capsys):
    post = recorder()
    assert check_setup.main(["24b81a05ma", "k7q2xm"], model_call=ok_model, post=post) == 0
    out = capsys.readouterr().out
    assert out.count("[PASS]") == 4
    url, payload = post.sent[0]
    assert url == "http://platform.test/api/setup-check"
    assert payload["roll"] == "24b81a05ma" and payload["code"] == "k7q2xm"
    assert payload["model_ok"] is True


def test_model_429_prints_quota_hint_and_reports_model_ok_false(capsys):
    def model(prompt):
        raise Http429("Resource exhausted")

    post = recorder(body={"status": "not_verified", "message": "Setup not verified yet."})
    assert check_setup.main(["24B81A05MA", "K7Q2XM"], model_call=model, post=post) == 1
    assert "quota hit — wait a minute and run again" in capsys.readouterr().out
    assert post.sent[0][1]["model_ok"] is False


def test_model_wrong_reply_fails():
    post = recorder(body={"status": "not_verified", "message": "x"})
    assert check_setup.main(["R", "C"], model_call=lambda p: "nope", post=post) == 1
    assert post.sent[0][1]["model_ok"] is False


def test_missing_key_fails_step3_without_printing_any_key(monkeypatch, capsys):
    monkeypatch.delenv("GOOGLE_API_KEY")
    post = recorder(body={"status": "not_verified", "message": "x"})
    calls = []
    assert check_setup.main(["R", "C"], model_call=calls.append, post=post) == 1
    out = capsys.readouterr().out
    assert "[FAIL] Gemini API key" in out and "copy .env.example to .env" in out
    assert calls == []  # no model call without a key


def test_example_placeholder_key_counts_as_missing(monkeypatch, capsys):
    monkeypatch.setenv("GOOGLE_API_KEY", "paste-your-ai-studio-key-here")
    check_setup.main(["R", "C"], model_call=ok_model, post=recorder())
    assert "[FAIL] Gemini API key" in capsys.readouterr().out


def test_platform_unreachable_prints_one_line_exit_1_no_traceback(capsys):
    def post(url, payload):
        raise urllib.error.URLError("connection refused")

    assert check_setup.main(["R", "C"], model_call=ok_model, post=post) == 1
    out = capsys.readouterr().out
    assert "Could not reach the platform" in out and "Traceback" not in out


def test_placeholder_url_exits_0_when_local_checks_pass(monkeypatch, capsys):
    monkeypatch.setenv("CTF_PLATFORM_URL", PLACEHOLDER_URL)
    post = recorder()
    assert check_setup.main(["R", "C"], model_call=ok_model, post=post) == 0
    assert "Platform not live yet" in capsys.readouterr().out
    assert post.sent == []


def test_platform_message_printed_verbatim(capsys):
    post = recorder(status=400, body={"error": "bad_setup_code",
                                      "message": "Roll number or setup code is wrong"})
    assert check_setup.main(["R", "C"], model_call=ok_model, post=post) == 1
    assert "Roll number or setup code is wrong" in capsys.readouterr().out


def test_report_never_contains_the_key(capsys):
    post = recorder()
    check_setup.main(["R", "C"], model_call=ok_model, post=post)
    assert KEY not in repr(post.sent)
    assert KEY not in capsys.readouterr().out


def test_usage_without_args_exit_2(capsys):
    assert check_setup.main([]) == 2
    assert "Usage" in capsys.readouterr().out


# ---- review fixes -------------------------------------------------------------
import http.client  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def test_ps1_files_are_ascii_only():
    for f in ROOT.glob("*.ps1"):
        assert f.read_bytes().isascii(), f"{f.name} must be ASCII for Windows PowerShell 5.1"


@pytest.mark.skipif(not shutil.which("powershell.exe"), reason="needs Windows PowerShell 5.1")
def test_check_ps1_parses_in_windows_powershell_51():
    script = ("$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile("
              f"'{ROOT / 'check.ps1'}', [ref]$null, [ref]$e); $e.Count")
    out = subprocess.run(["powershell.exe", "-NoProfile", "-Command", script],
                         capture_output=True, text=True, timeout=60)
    assert out.stdout.strip() == "0", out.stdout + out.stderr


def test_python_floor_is_3_11(monkeypatch, capsys):
    monkeypatch.setattr(check_setup.sys, "version_info", (3, 10, 12, "final", 0))
    check_setup.main(["R", "C"], model_call=ok_model, post=recorder())
    assert "[FAIL] Python 3.10.12 — install Python 3.11 or newer" in capsys.readouterr().out


class Http404(Exception):
    code = 404


def test_model_404_says_update_folder(capsys):
    def model(prompt):
        raise Http404("model not found")

    check_setup.main(["R", "C"], model_call=model, post=recorder())
    assert "model not available" in capsys.readouterr().out


@pytest.mark.parametrize("exc", [ValueError("Expecting value"), http.client.HTTPException("bad")])
def test_non_json_or_broken_platform_reply_no_traceback(exc, capsys):
    def post(url, payload):
        raise exc

    assert check_setup.main(["R", "C"], model_call=ok_model, post=post) == 1
    out = capsys.readouterr().out
    assert "unexpected reply" in out and "Traceback" not in out


def test_placeholder_message_says_update_folder(monkeypatch, capsys):
    monkeypatch.setenv("CTF_PLATFORM_URL", PLACEHOLDER_URL)
    check_setup.main(["R", "C"], model_call=ok_model, post=recorder())
    assert "update this folder (git pull, or download the ZIP again)" in capsys.readouterr().out


def test_readme_runs_everything_through_venv_python():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "`adk run" not in readme and "`python step1" not in readme
    assert r".venv\Scripts\python -m google.adk.cli web" in readme
    assert "powershell -ExecutionPolicy Bypass -File .\check.ps1" in readme
    assert "3.10" not in readme


# ---- W11: live platform URL ---------------------------------------------------
def test_default_platform_url_is_the_live_platform():
    assert check_setup.PLATFORM_URL == LIVE_URL


def test_default_url_reports_to_the_live_platform(monkeypatch, capsys):
    # Regression: the old guard `base == PLATFORM_URL` skipped the report whenever
    # CTF_PLATFORM_URL was unset, so a participant on the live default never got verified.
    monkeypatch.delenv("CTF_PLATFORM_URL")
    post = recorder()
    assert check_setup.main(["24B81A05MA", "K7Q2XM"], model_call=ok_model, post=post) == 0
    assert [url for url, _ in post.sent] == [f"{LIVE_URL}/api/setup-check"]
    out = capsys.readouterr().out
    assert "Platform: Setup verified" in out and "Platform not live yet" not in out


def test_live_url_override_with_trailing_slash_reports(monkeypatch):
    monkeypatch.setenv("CTF_PLATFORM_URL", LIVE_URL + "/")
    post = recorder()
    check_setup.main(["R", "C"], model_call=ok_model, post=post)
    assert [url for url, _ in post.sent] == [f"{LIVE_URL}/api/setup-check"]


def test_placeholder_default_in_an_old_copy_skips_the_report(monkeypatch, capsys):
    monkeypatch.delenv("CTF_PLATFORM_URL")
    monkeypatch.setattr(check_setup, "PLATFORM_URL", PLACEHOLDER_URL)
    post = recorder()
    assert check_setup.main(["R", "C"], model_call=ok_model, post=post) == 0
    assert post.sent == []
    assert "Platform not live yet" in capsys.readouterr().out


def test_placeholder_with_a_failing_local_check_exits_1(monkeypatch, capsys):
    monkeypatch.setenv("CTF_PLATFORM_URL", PLACEHOLDER_URL)
    post = recorder()
    assert check_setup.main(["R", "C"], model_call=lambda p: "nope", post=post) == 1
    assert post.sent == []
    assert "not ready yet" in capsys.readouterr().out
