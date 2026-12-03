from copy import deepcopy


DEMO_DATE = "2026-11-30"

ABSENCE_REASONS = {
    "sick": "Sairastuminen",
    "family_emergency": "Perhetilanne",
    "unavailable": "Muu äkillinen este",
}


_SEED = {
    "demo_date": DEMO_DATE,
    "workers": [
        {
            "id": "worker-aino",
            "name": "Aino Laine",
            "initials": "AL",
            "worked_minutes": 2280,
        },
        {
            "id": "worker-sara",
            "name": "Sara Koivu",
            "initials": "SK",
            "worked_minutes": 1920,
        },
        {
            "id": "worker-veera",
            "name": "Veera Salmi",
            "initials": "VS",
            "worked_minutes": 2100,
        },
    ],
    "shifts": [
        {
            "id": "shift-aurora",
            "applicant_ids": ["worker-sara", "worker-veera"],
            "site_name": "Aallon koti",
            "site_phone": "+358 00 000 0010",
            "site_email": "aallon.koti@example.invalid",
            "address": "Mallikatu 12, Helsinki",
            "start": "08:00",
            "end": "11:00",
            "assigned_worker_id": "worker-aino",
            "original_worker_id": None,
            "status": "scheduled",
            "absence_reason": None,
            "escalation_note": None,
        },
        {
            "id": "shift-kide",
            "applicant_ids": ["worker-sara"],
            "site_name": "Koivun koti",
            "site_phone": "+358 00 000 0011",
            "site_email": "koivun.koti@example.invalid",
            "address": "Esimerkkitie 8, Espoo",
            "start": "11:00",
            "end": "14:00",
            "assigned_worker_id": "worker-veera",
            "original_worker_id": None,
            "status": "scheduled",
            "absence_reason": None,
            "escalation_note": None,
        },
        {
            "id": "shift-satama",
            "applicant_ids": [],
            "site_name": "Niemen koti",
            "site_phone": "+358 00 000 0012",
            "site_email": "niemen.koti@example.invalid",
            "address": "Testikuja 4, Helsinki",
            "start": "12:30",
            "end": "16:00",
            "assigned_worker_id": "worker-sara",
            "original_worker_id": None,
            "status": "scheduled",
            "absence_reason": None,
            "escalation_note": None,
        },
    ],
    "absent_worker_ids": [],
    "events": [
        {
            "id": 1,
            "time": "07:15",
            "kind": "info",
            "title": "Demopäivä valmis",
            "description": "Kolme huomisen työvuoroa on suunniteltu.",
        }
    ],
    "next_event_id": 2,
}


def build_seed():
    """Return a fresh, isolated copy of the fictional demo data."""
    return deepcopy(_SEED)


def scenario_seed(absent):
    state = build_seed()
    state["workers"] = [
        {"id": "worker-sara", "name": "Sara Koivu", "initials": "SK", "worked_minutes": 1920},
        {"id": "worker-tomi", "name": "Tomi Salmi", "initials": "TS", "worked_minutes": 2100},
        {"id": "worker-aino", "name": "Aino Laine", "initials": "AL", "worked_minutes": 1920},
        {"id": "worker-leena", "name": "Leena Salo", "initials": "LS", "worked_minutes": 1440,
         "phone": "+358 00 000 0021"},
        {"id": "worker-eetu", "name": "Eetu Laakso", "initials": "EL", "worked_minutes": 1500,
         "phone": "+358 00 000 0022"},
    ]
    target, second, third = state["shifts"]
    other = "worker-tomi" if absent == "sara" else "worker-sara"
    target.update(assigned_worker_id=f"worker-{absent}", applicant_ids=[other, "worker-aino"])
    second.update(assigned_worker_id=other, applicant_ids=[])
    third.update(assigned_worker_id="worker-aino", applicant_ids=[])
    if absent == "tomi":
        target.update(start="12:00", end="15:00")
    return state
