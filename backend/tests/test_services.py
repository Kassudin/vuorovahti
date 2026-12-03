import pytest

from app.errors import ApiError


def test_dashboard_contains_fictional_seed_data(service):
    dashboard = service.dashboard()

    assert dashboard["demo"]["date"] == "2026-11-30"
    assert dashboard["summary"] == {
        "total": 3,
        "scheduled": 3,
        "covered": 0,
        "attention": 0,
    }
    assert [shift["site_name"] for shift in dashboard["shifts"]] == [
        "Aallon koti",
        "Koivun koti",
        "Niemen koti",
    ]


def test_absence_returns_available_replacements(service):
    result = service.report_absence("shift-aurora", "sick")

    assert result["shift"]["status"] == "open"
    assert result["shift"]["assigned_worker"] is None
    assert result["shift"]["original_worker"]["name"] == "Aino Laine"
    assert [item["name"] for item in result["candidates"]] == [
        "Sara Koivu",
        "Veera Salmi",
    ]
    assert result["exception"] is None
    sara = result["candidates"][0]
    assert sara["worked_minutes"] == 32 * 60
    assert sara["projected_minutes"] == 38 * 60 + 30
    assert sara["has_overlap"] is False
    veera = result["candidates"][1]
    assert veera["has_overlap"] is False
    assert veera["projected_minutes"] == 41 * 60
    assert veera["overtime_minutes"] == 60


@pytest.mark.parametrize(("worked_minutes", "overtime"), [(2010, 0), (2011, 1)])
def test_weekly_warning_counts_planned_shifts(service, store, worked_minutes, overtime):
    with store.locked_state() as state:
        sara = next(worker for worker in state["workers"] if worker["id"] == "worker-sara")
        sara["worked_minutes"] = worked_minutes

    result = service.report_absence("shift-aurora", "sick")
    sara = next(item for item in result["candidates"] if item["id"] == "worker-sara")
    assert sara["overtime_minutes"] == overtime
    assert service.assign_replacement("shift-aurora", "worker-sara")["shift"]["status"] == "covered"


def test_available_worker_who_did_not_apply_cannot_be_assigned(service, store):
    with store.locked_state() as state:
        state["shifts"][0]["applicant_ids"].remove("worker-sara")

    result = service.report_absence("shift-aurora", "unavailable")

    assert [person["id"] for person in result["candidates"]] == ["worker-veera"]
    assert all(person["id"] != "worker-sara" for person in result["exclusions"])
    with pytest.raises(ApiError) as error:
        service.assign_replacement("shift-aurora", "worker-sara")
    assert error.value.code == "WORKER_NOT_ELIGIBLE"


def test_absent_worker_is_excluded_from_later_candidates(service, store):
    with store.locked_state() as state:
        state["shifts"][2]["applicant_ids"] = ["worker-aino"]
    service.report_absence("shift-aurora", "sick")
    result = service.report_absence("shift-satama", "unavailable")

    aino = next(item for item in result["exclusions"] if item["name"] == "Aino Laine")
    assert "Poissa tänään" in aino["reasons"]


def test_no_applications_can_be_distinguished_from_unavailable_applicants(service):
    result = service.report_absence("shift-satama", "unavailable")

    assert result["shift"]["applicant_count"] == 0
    assert {worker["name"]: worker["has_overlap"] for worker in result["shift"]["contact_workers"]} == {
        "Aino Laine": False,
        "Veera Salmi": True,
    }
    assert result["shift"]["status"] == "uncovered"
    assert result["exclusions"] == []


def test_no_replacement_becomes_explicit_exception(service):
    result = service.report_absence("shift-kide", "family_emergency")

    assert result["shift"]["status"] == "uncovered"
    assert result["candidates"] == []
    assert result["exception"]["code"] == "NO_ELIGIBLE_REPLACEMENT"
    sara = next(item for item in result["exclusions"] if item["name"] == "Sara Koivu")
    assert any("Päällekkäinen vuoro" in reason for reason in sara["reasons"])


def test_valid_replacement_covers_shift_and_adds_event(service):
    service.report_absence("shift-aurora", "sick")
    result = service.assign_replacement("shift-aurora", "worker-sara")
    dashboard = service.dashboard()

    assert result["shift"]["status"] == "covered"
    assert result["shift"]["assigned_worker"]["name"] == "Sara Koivu"
    assert dashboard["summary"]["covered"] == 1
    assert dashboard["summary"]["attention"] == 0
    assert dashboard["events"][0]["kind"] == "success"


def test_ineligible_worker_cannot_be_assigned(service):
    service.report_absence("shift-kide", "sick")

    with pytest.raises(ApiError) as error:
        service.assign_replacement("shift-kide", "worker-sara")

    assert error.value.status_code == 409
    assert error.value.code == "WORKER_NOT_ELIGIBLE"
    assert service.dashboard()["shifts"][1]["status"] == "uncovered"


def test_uncovered_shift_can_be_escalated(service):
    service.report_absence("shift-kide", "family_emergency")
    result = service.escalate("shift-kide", "Sovi asiakkaan kanssa uusi aika.")

    assert result["shift"]["status"] == "escalated"
    assert result["shift"]["escalation_note"] == "Sovi asiakkaan kanssa uusi aika."
    assert service.dashboard()["summary"]["attention"] == 1


def test_cannot_report_absence_twice(service):
    service.report_absence("shift-aurora", "sick")

    with pytest.raises(ApiError) as error:
        service.report_absence("shift-aurora", "sick")

    assert error.value.code == "SHIFT_NOT_SCHEDULED"


def test_invalid_absence_reason_does_not_mutate_state(service):
    with pytest.raises(ApiError) as error:
        service.report_absence("shift-aurora", "holiday")

    assert error.value.status_code == 400
    assert service.dashboard()["summary"]["scheduled"] == 3


def test_reset_restores_original_state(service):
    service.report_absence("shift-aurora", "sick")
    service.assign_replacement("shift-aurora", "worker-sara")

    dashboard = service.reset()

    assert dashboard["summary"]["scheduled"] == 3
    assert dashboard["summary"]["covered"] == 0
    assert len(dashboard["events"]) == 1

