from copy import deepcopy
from datetime import datetime

from .errors import ApiError
from .seed import ABSENCE_REASONS, scenario_seed


WEEKLY_LIMIT_MINUTES = 40 * 60
PENDING_STATUSES = {"open", "uncovered"}

STATUS_LABELS = {
    "scheduled": "Suunniteltu",
    "open": "Sijainen valittavana",
    "uncovered": "Ei sijaista",
    "covered": "Sijainen vahvistettu",
    "escalated": "Viety esihenkilölle",
    "resolved": "Selvitetty",
    "replacement_found": "Sijainen löydetty",
    "rescheduled": "Vuoro siirretty",
}


def _minutes(value):
    parsed = datetime.strptime(value, "%H:%M")
    return parsed.hour * 60 + parsed.minute


def _overlaps(first_start, first_end, second_start, second_end):
    return max(_minutes(first_start), _minutes(second_start)) < min(
        _minutes(first_end), _minutes(second_end)
    )


class ShiftService:
    def __init__(self, store):
        self.store = store

    def start_scenario(self, absent):
        if absent not in ("sara", "tomi"):
            raise ApiError(400, "INVALID_SCENARIO", "Valitse tilanne etusivulta.")
        with self.store.locked_state() as state:
            state.update(scenario_seed(absent))
            self.report_absence("shift-aurora", "unavailable")
            return self._serialize_dashboard(state)

    def dashboard(self):
        return self._serialize_dashboard(self.store.snapshot())

    def report_absence(self, shift_id, reason):
        if not isinstance(reason, str) or reason not in ABSENCE_REASONS:
            raise ApiError(
                400,
                "INVALID_ABSENCE_REASON",
                "Valitse poissaololle annettu syy.",
                {"allowed": list(ABSENCE_REASONS)},
            )

        with self.store.locked_state() as state:
            shift = self._find_shift(state, shift_id)
            if shift["status"] != "scheduled":
                raise ApiError(
                    409,
                    "SHIFT_NOT_SCHEDULED",
                    "Poissaolo voidaan ilmoittaa vain suunnitellulle vuorolle.",
                )

            worker_id = shift["assigned_worker_id"]
            if not worker_id:
                raise ApiError(409, "SHIFT_HAS_NO_WORKER", "Vuorolla ei ole työntekijää.")

            worker = self._find_worker(state, worker_id)
            if worker_id not in state["absent_worker_ids"]:
                state["absent_worker_ids"].append(worker_id)

            shift["original_worker_id"] = worker_id
            shift["assigned_worker_id"] = None
            shift["absence_reason"] = reason
            shift["status"] = "open"

            candidates, exclusions = self._candidate_analysis(state, shift)
            if candidates:
                self._add_event(
                    state,
                    "warning",
                    f"{worker['name']} ilmoitettu poissaolevaksi",
                    f"{shift['site_name']}: {len(shift['applicant_ids'])} "
                    f"{'sijainen' if len(shift['applicant_ids']) == 1 else 'sijaista'} ilmoittautunut.",
                )
                exception = None
            else:
                shift["status"] = "uncovered"
                self._add_event(
                    state,
                    "danger",
                    f"{shift['site_name']} jäi ilman tekijää",
                    "Tarkista päällekkäiset vuorot, poissaolot ja viikkotunnit.",
                )
                exception = {
                    "code": "NO_ELIGIBLE_REPLACEMENT",
                    "message": "Vapaata sijaista ei löytynyt.",
                }

            return {
                "shift": self._serialize_shift(state, shift),
                "candidates": candidates,
                "exclusions": exclusions,
                "exception": exception,
            }

    def assign_replacement(self, shift_id, worker_id):
        if not worker_id or not isinstance(worker_id, str):
            raise ApiError(400, "WORKER_REQUIRED", "Valitse sijainen.")

        with self.store.locked_state() as state:
            shift = self._find_shift(state, shift_id)
            if shift["status"] not in PENDING_STATUSES:
                raise ApiError(
                    409,
                    "SHIFT_NOT_OPEN",
                    "Vuoro ei odota sijaisen valintaa.",
                )

            candidates, exclusions = self._candidate_analysis(state, shift)
            candidate_ids = {candidate["id"] for candidate in candidates}
            if worker_id not in candidate_ids:
                raise ApiError(
                    409,
                    "WORKER_NOT_ELIGIBLE",
                    "Valittu työntekijä ei ole käytettävissä.",
                    {"candidates": candidates, "exclusions": exclusions},
                )

            worker = self._find_worker(state, worker_id)
            shift["assigned_worker_id"] = worker_id
            shift["status"] = "covered"
            self._add_event(
                state,
                "success",
                f"{worker['name']} vahvistettu sijaiseksi",
                f"{shift['site_name']} klo {shift['start']}–{shift['end']} on taas katettu.",
            )
            return {
                "shift": self._serialize_shift(state, shift),
                "message": f"{worker['name']} vahvistettiin sijaiseksi.",
            }

    def resolve(self, shift_id, outcome, worker_id=None):
        with self.store.locked_state() as state:
            shift = self._find_shift(state, shift_id)
            current = self._serialize_shift(state, shift)
            if current["status"] != "uncovered":
                raise ApiError(409, "SHIFT_NOT_UNCOVERED", "Vuoroa ei voi merkitä selvitetyksi.")
            if outcome not in ("rescheduled", "replacement_found"):
                raise ApiError(400, "INVALID_OUTCOME", "Valitse, miten tilanne ratkesi.")
            if outcome == "replacement_found":
                if not worker_id:
                    raise ApiError(400, "WORKER_REQUIRED", "Valitse sijainen.")
                contacts = current["contact_workers"]
                worker = next((w for w in contacts if w["id"] == worker_id and not w["reasons"]), None)
                if worker is None:
                    raise ApiError(409, "WORKER_NOT_ELIGIBLE", "Valittu sijainen ei ole vapaa.")
                shift["assigned_worker_id"] = worker_id
                shift["status"] = "covered"
                message = f"{worker['name']} vahvistettiin sijaiseksi."
            else:
                shift["status"] = "rescheduled"
                message = "Vuoro siirrettiin toiselle päivälle."
            self._add_event(state, "success", f'{shift["site_name"]}: selvitetty', message)
            return {"shift": self._serialize_shift(state, shift), "message": message}

    def escalate(self, shift_id, note):
        if note is not None and not isinstance(note, str):
            raise ApiError(400, "INVALID_NOTE", "Kirjoita huomio tekstinä.")
        note = (note or "").strip()
        if len(note) > 240:
            raise ApiError(400, "NOTE_TOO_LONG", "Huomio saa olla enintään 240 merkkiä.")

        with self.store.locked_state() as state:
            shift = self._find_shift(state, shift_id)
            if shift["status"] not in PENDING_STATUSES:
                raise ApiError(
                    409,
                    "SHIFT_NOT_ESCALATABLE",
                    "Tätä vuoroa ei voi siirtää esihenkilölle.",
                )

            shift["status"] = "escalated"
            shift["escalation_note"] = note or "Soita asiakkaalle ja selvittäkää uusi aika."
            self._add_event(
                state,
                "danger",
                f"{shift['site_name']} siirrettiin esihenkilölle",
                shift["escalation_note"],
            )
            return {
                "shift": self._serialize_shift(state, shift),
                "message": "Poikkeus on merkitty esihenkilön ratkaistavaksi.",
            }

    def reset(self):
        return self._serialize_dashboard(self.store.reset())

    def _candidate_analysis(self, state, target_shift, *, applicants_only=True):
        candidates = []
        exclusions = []

        for worker in state["workers"]:
            if applicants_only and worker["id"] not in target_shift["applicant_ids"]:
                continue
            person = self._assess_worker(state, target_shift, worker)
            if person["reasons"]:
                exclusions.append(person)
            else:
                candidates.append(person)

        candidates.sort(key=lambda item: item["name"])
        exclusions.sort(key=lambda item: item["name"])
        return candidates, exclusions

    def _assess_worker(self, state, target_shift, worker):
        reasons = []
        if worker["id"] in state["absent_worker_ids"]:
            reasons.append("Poissa tänään")

        conflicts = []
        planned_minutes = 0
        for shift in state["shifts"]:
            if shift["id"] == target_shift["id"]:
                continue
            if shift["assigned_worker_id"] != worker["id"]:
                continue
            if shift["status"] not in {"scheduled", "covered"}:
                continue
            planned_minutes += _minutes(shift["end"]) - _minutes(shift["start"])
            if _overlaps(
                target_shift["start"],
                target_shift["end"],
                shift["start"],
                shift["end"],
            ):
                conflicts.append(
                    f"Päällekkäinen vuoro: {shift['site_name']} "
                    f"{shift['start']}–{shift['end']}"
                )
        reasons.extend(conflicts)
        target_minutes = _minutes(target_shift["end"]) - _minutes(target_shift["start"])
        projected_minutes = worker["worked_minutes"] + planned_minutes + target_minutes

        return {
            **self._public_worker(worker),
            "worked_minutes": worker["worked_minutes"],
            "projected_minutes": projected_minutes,
            "overtime_minutes": max(0, projected_minutes - WEEKLY_LIMIT_MINUTES),
            "has_overlap": bool(conflicts),
            "reasons": reasons,
        }

    def _serialize_dashboard(self, state):
        shifts = [self._serialize_shift(state, shift) for shift in state["shifts"]
                  if shift["status"] != "rescheduled"]
        return {
            "demo": {
                "date": state["demo_date"],
                "label": "Kuvitteellinen demoympäristö",
            },
            "summary": {
                "total": len(shifts),
                "scheduled": sum(item["status"] == "scheduled" for item in shifts),
                "covered": sum(item["status"] in {"covered", "replacement_found"} for item in shifts),
                "attention": sum(
                    item["status"] in {"open", "uncovered", "escalated"} for item in shifts
                ),
            },
            "shifts": shifts,
            "events": deepcopy(state["events"][:8]),
        }

    def _serialize_shift(self, state, shift):
        assigned = (
            self._find_worker(state, shift["assigned_worker_id"])
            if shift["assigned_worker_id"]
            else None
        )
        original = (
            self._find_worker(state, shift["original_worker_id"])
            if shift["original_worker_id"]
            else None
        )
        candidates = []
        exclusions = []
        contact_workers = []
        status = shift["status"]
        if status in PENDING_STATUSES:
            candidates, exclusions = self._candidate_analysis(state, shift)
            status = "open" if candidates else "uncovered"
            if not shift["applicant_ids"]:
                available, unavailable = self._candidate_analysis(state, shift, applicants_only=False)
                contact_workers = [
                    worker for worker in available + unavailable
                    if worker["id"] != shift["original_worker_id"]
                ]

            elif not candidates:
                available, _ = self._candidate_analysis(state, shift, applicants_only=False)
                contact_workers = [
                    {**person, "phone": worker["phone"]}
                    for person in available
                    for worker in state["workers"]
                    if worker["id"] == person["id"] and worker.get("phone")
                ]

        return {
            "id": shift["id"],
            "site_name": shift["site_name"],
            "site_phone": shift["site_phone"],
            "site_email": shift["site_email"],
            "address": shift["address"],
            "start": shift["start"],
            "end": shift["end"],
            "status": status,
            "status_label": STATUS_LABELS[status],
            "applicant_count": len(shift["applicant_ids"]),
            "contact_workers": contact_workers,
            "assigned_worker": self._public_worker(assigned),
            "original_worker": self._public_worker(original),
            "absence_reason": ABSENCE_REASONS.get(shift["absence_reason"]),
            "escalation_note": shift["escalation_note"],
            "candidates": candidates,
            "exclusions": exclusions,
        }

    @staticmethod
    def _public_worker(worker):
        if not worker:
            return None
        return {
            "id": worker["id"],
            "name": worker["name"],
            "initials": worker["initials"],
        }

    @staticmethod
    def _find_shift(state, shift_id):
        shift = next((item for item in state["shifts"] if item["id"] == shift_id), None)
        if not shift:
            raise ApiError(404, "SHIFT_NOT_FOUND", "Työvuoroa ei löytynyt.")
        return shift

    @staticmethod
    def _find_worker(state, worker_id):
        worker = next((item for item in state["workers"] if item["id"] == worker_id), None)
        if not worker:
            raise ApiError(404, "WORKER_NOT_FOUND", "Työntekijää ei löytynyt.")
        return worker

    @staticmethod
    def _add_event(state, kind, title, description):
        event = {
            "id": state["next_event_id"],
            "time": datetime.now().strftime("%H:%M"),
            "kind": kind,
            "title": title,
            "description": description,
        }
        state["next_event_id"] += 1
        state["events"].insert(0, event)
