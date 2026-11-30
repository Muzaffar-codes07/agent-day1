import urllib.error

import pytest

import check_setup

KEY = "fake-test-key-not-a-real-credential-0001"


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
    monkeypatch.delenv("CTF_PLATFORM_URL")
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
