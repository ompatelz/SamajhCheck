"""Failure-path tests use mocked providers; no credential or network call is used."""
import json

import httpx
import pytest
from fastapi.testclient import TestClient

import app as application


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(application, "DB", str(tmp_path / "provider-boundaries.sqlite3"))
    monkeypatch.setenv("SARVAM_API_KEY", "test-key-not-real")
    monkeypatch.delenv("INTERPRETER_API_URL", raising=False)
    application.LIMITS.clear()
    with TestClient(application.app, raise_server_exceptions=False) as client:
        yield client


def fake_provider(monkeypatch, response):
    class Provider:
        def __init__(self, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            pass

        async def post(self, *args, **kwargs):
            return response

    monkeypatch.setattr(application.httpx, "AsyncClient", Provider)


@pytest.mark.parametrize("payload", [None, 23, {"text": "not a transcript"}, ["not", "a", "string"]])
def test_malformed_speech_transcript_is_a_recoverable_error(client, monkeypatch, payload):
    fake_provider(monkeypatch, httpx.Response(200, json={"transcript": payload},
                                            request=httpx.Request("POST", "https://provider.example")))
    response = client.post("/api/transcriptions", files={"audio": ("answer.webm", b"sample", "audio/webm")})
    assert response.status_code == 503, response.text
    assert "detail" in response.json()


def test_non_json_speech_success_is_a_recoverable_error(client, monkeypatch):
    fake_provider(monkeypatch, httpx.Response(200, text="not JSON",
                                            request=httpx.Request("POST", "https://provider.example")))
    response = client.post("/api/transcriptions", files={"audio": ("answer.webm", b"sample", "audio/webm")})
    assert response.status_code == 503, response.text


def test_ai_extraction_and_tapped_answer_conflict_cannot_silently_pass(client, monkeypatch):
    monkeypatch.setenv("INTERPRETER_API_URL", "https://provider.example/chat/completions")
    monkeypatch.setenv("INTERPRETER_API_KEY", "test-key-not-real")
    monkeypatch.setenv("INTERPRETER_MODEL", "test-model")
    text = "One eighth is bigger because fewer equal pieces make a bigger piece."
    output = {"item_id": "U01", "answer": "lt", "reason_tag": "valid",
              "evidence_quote": "fewer equal pieces make a bigger piece",
              "ambiguous": False, "request_help": False, "out_of_scope": False}
    fake_provider(monkeypatch, httpx.Response(200, json={"choices": [{"message": {"content": json.dumps(output)}}]},
                                            request=httpx.Request("POST", "https://provider.example")))
    created = client.post("/api/sessions", json={"objective": "U", "language": "en"}).json()
    headers = {"Authorization": "Bearer " + created["token"]}
    result = client.post(f"/api/sessions/{created['id']}/interpretations", headers=headers,
                         json={"revision": 0, "text": text, "selected_answer": "gt"})
    assert result.status_code == 200, result.text
    assert result.json()["interpretation"]["ambiguous"] is True


@pytest.mark.parametrize("transcript,status", [("[background noise] ...", 422), ("1/8", 200)])
def test_speech_noise_markers_and_short_fractions(client, monkeypatch, transcript, status):
    response = httpx.Response(200, json={"transcript": transcript},
                              request=httpx.Request("POST", "https://provider.example"))
    fake_provider(monkeypatch, response)
    result = client.post("/api/transcriptions", files={"audio": ("clip.webm", b"sample", "audio/webm")})
    assert result.status_code == status
