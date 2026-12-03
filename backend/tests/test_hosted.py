import pytest

from hosted import create_hosted_app


def test_hosted_app_requires_credentials(monkeypatch):
    monkeypatch.delenv("DEMO_PASSWORD", raising=False)
    with pytest.raises(RuntimeError):
        create_hosted_app()


def test_hosted_access(monkeypatch):
    monkeypatch.setenv("DEMO_USER", "tester")
    monkeypatch.setenv("DEMO_PASSWORD", "test-only-password")
    client = create_hosted_app().test_client()
    for path in ["/", "/assets/example.js", "/api/dashboard"]:
        assert client.get(path).status_code == 401
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/dashboard", auth=("tester", "incorrect")).status_code == 401
    auth = ("tester", "test-only-password")
    assert client.get("/api/dashboard", auth=auth).status_code == 200
    assert client.post("/api/demo/reset", auth=auth).status_code == 403
    assert client.post("/api/demo/reset", auth=auth, headers={"X-Demo-Request": "1"}).status_code == 200
    for rule in client.application.url_map.iter_rules():
        if "POST" in rule.methods:
            path = rule.rule.replace("<shift_id>", "shift-aurora").replace("<absent>", "sara")
            assert client.post(path, headers={"X-Demo-Request": "1"}).status_code == 401
            assert client.post(path, auth=auth).status_code == 403
    preflight = client.options("/api/demo/reset", headers={"Origin": "https://example.invalid",
                               "Access-Control-Request-Headers": "X-Demo-Request"})
    assert "Access-Control-Allow-Origin" not in preflight.headers


def test_invalid_input_is_a_client_error(client):
    base = "/api/shifts/shift-aurora"
    assert client.post(base + "/absence", json={"reason": []}).status_code == 400
    assert client.post(base + "/escalate", json={"note": 1}).status_code == 400
    assert client.post(base + "/absence", json={"reason": "a" * 17000}).status_code == 413
