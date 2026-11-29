import pytest
from fastapi.testclient import TestClient
import app


@pytest.mark.parametrize("origin,site,allowed", [
    ("http://testserver", None, True),
    ("https://my-space-8000.app.github.dev", None, True),
    ("https://preview.example", "same-origin", True),
    ("https://elsewhere.example", "cross-site", False),
    ("https://other-8000.app.github.dev", None, False),
    ("null", "same-origin", False),
])
def test_start_conversation_behind_proxy(tmp_path, monkeypatch, origin, site, allowed):
    monkeypatch.setattr(app, "DB", str(tmp_path / "sessions.sqlite3"))
    monkeypatch.setenv("CODESPACE_NAME", "my-space")
    monkeypatch.setenv("GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN", "app.github.dev")
    monkeypatch.delenv("SAMJ_PUBLIC_ORIGIN", raising=False)
    headers = {"Origin": origin}
    if site:
        headers["Sec-Fetch-Site"] = site
    response = TestClient(app.app).post("/api/sessions", headers=headers,
                                        json={"objective": "U", "language": "hi"})
    if allowed:
        assert response.is_success and response.json()["token"]
    else:
        assert response.status_code == 403
