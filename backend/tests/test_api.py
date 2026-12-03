def test_health_endpoint(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "service": "siivousvuoro-api"}


def test_dashboard_endpoint(client):
    response = client.get("/api/dashboard")

    assert response.status_code == 200
    assert response.get_json()["summary"]["total"] == 3


def test_absence_requires_json(client):
    response = client.post("/api/shifts/shift-aurora/absence", data="reason=sick")

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "JSON_REQUIRED"


def test_absence_rejects_invalid_json_shape(client):
    response = client.post("/api/shifts/shift-aurora/absence", json=["sick"])

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "INVALID_JSON"


def test_missing_shift_returns_structured_404(client):
    response = client.post("/api/shifts/missing/absence", json={"reason": "sick"})

    assert response.status_code == 404
    assert response.get_json()["error"] == {
        "code": "SHIFT_NOT_FOUND",
        "message": "Työvuoroa ei löytynyt.",
        "details": {},
    }


def test_complete_replacement_workflow_through_api(client):
    absence = client.post(
        "/api/shifts/shift-aurora/absence", json={"reason": "sick"}
    )
    candidate_id = absence.get_json()["candidates"][0]["id"]
    assignment = client.post(
        "/api/shifts/shift-aurora/assign", json={"worker_id": candidate_id}
    )

    assert absence.status_code == 200
    assert assignment.status_code == 200
    assert assignment.get_json()["shift"]["status"] == "covered"


def test_exception_workflow_through_api(client):
    absence = client.post(
        "/api/shifts/shift-kide/absence", json={"reason": "sick"}
    )
    escalation = client.post(
        "/api/shifts/shift-kide/escalate",
        json={"note": "Sovi asiakkaan kanssa uusi aika."},
    )

    assert absence.status_code == 200
    assert absence.get_json()["exception"]["code"] == "NO_ELIGIBLE_REPLACEMENT"
    assert escalation.status_code == 200
    assert escalation.get_json()["shift"]["status"] == "escalated"


def test_assignment_requires_worker(client):
    client.post("/api/shifts/shift-aurora/absence", json={"reason": "sick"})
    response = client.post("/api/shifts/shift-aurora/assign", json={})

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "WORKER_REQUIRED"


def test_long_escalation_note_is_rejected(client):
    client.post("/api/shifts/shift-kide/absence", json={"reason": "sick"})
    response = client.post(
        "/api/shifts/shift-kide/escalate", json={"note": "x" * 241}
    )

    assert response.status_code == 400
    assert response.get_json()["error"]["code"] == "NOTE_TOO_LONG"


def test_reset_endpoint_restores_demo(client):
    client.post("/api/shifts/shift-aurora/absence", json={"reason": "sick"})
    response = client.post("/api/demo/reset")

    assert response.status_code == 200
    assert response.get_json()["summary"]["scheduled"] == 3


def test_uncovered_shift_can_be_marked_resolved(client):
    resolve_url = "/api/shifts/shift-aurora/resolve"
    assert client.post(resolve_url, json={"outcome": "rescheduled"}).status_code == 409
    client.post("/api/demo/scenarios/tomi")

    assert client.post(resolve_url, json={"outcome": "unknown"}).status_code == 400
    assert client.post(resolve_url, json={"outcome": "replacement_found"}).status_code == 400
    assert client.post(resolve_url, json={"outcome": "replacement_found", "worker_id": "worker-aino"}).status_code == 409
    shift = client.post(resolve_url, json={"outcome": "replacement_found", "worker_id": "worker-leena"}).get_json()["shift"]
    assert shift["status"] == "covered"
    assert shift["assigned_worker"]["name"] == "Leena Salo"
    dashboard = client.get("/api/dashboard").get_json()
    assert dashboard["summary"]["attention"] == 0
    assert "selvitetty" in dashboard["events"][0]["title"]


    assert dashboard["summary"]["covered"] == 1
    assert "Leena Salo" in dashboard["events"][0]["description"]


def test_rescheduled_shift_leaves_tomorrows_schedule(client):
    client.post("/api/shifts/shift-satama/absence", json={"reason": "sick"})
    url = "/api/shifts/shift-satama/resolve"
    assert client.post(url, json={"outcome": "rescheduled"}).status_code == 200
    assert client.post(url, json={"outcome": "replacement_found"}).status_code == 409
    dashboard = client.get("/api/dashboard").get_json()
    assert dashboard["summary"]["total"] == 2
    assert "shift-satama" not in [shift["id"] for shift in dashboard["shifts"]]
    assert "siirrettiin toiselle päivälle" in dashboard["events"][0]["description"]


def test_scenario_selection_starts_fresh(client):
    def start(name):
        return client.post(f"/api/demo/scenarios/{name}").get_json()["shifts"][0]

    sara = start("sara")
    assert sara["original_worker"]["name"] == "Sara Koivu"
    assert {p["name"]: p["overtime_minutes"] for p in sara["candidates"]} == {
        "Aino Laine": 0, "Tomi Salmi": 60,
    }
    tomi = start("tomi")
    assert tomi["original_worker"]["name"] == "Tomi Salmi"
    assert tomi["status"] == "uncovered"
    assert len(tomi["exclusions"]) == 2
    assert all(p["has_overlap"] for p in tomi["exclusions"])
    assert len(tomi["contact_workers"]) == 2
    assert all(p["phone"] and not p["has_overlap"] for p in tomi["contact_workers"])
    assert start("sara") == sara
