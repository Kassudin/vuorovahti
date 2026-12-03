from flask import Blueprint, current_app, jsonify, request

from .errors import ApiError


api = Blueprint("api", __name__, url_prefix="/api")


def _service():
    return current_app.extensions["shift_service"]


def _json_body():
    if not request.is_json:
        raise ApiError(400, "JSON_REQUIRED", "Lähetä pyyntö JSON-muodossa.")
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise ApiError(400, "INVALID_JSON", "Pyynnön JSON-sisältö ei ole kelvollinen.")
    return body


@api.get("/health")
def health():
    return jsonify({"status": "ok", "service": "siivousvuoro-api"})


@api.get("/dashboard")
def dashboard():
    return jsonify(_service().dashboard())


@api.post("/shifts/<shift_id>/absence")
def report_absence(shift_id):
    body = _json_body()
    result = _service().report_absence(shift_id, body.get("reason"))
    return jsonify(result)


@api.post("/shifts/<shift_id>/assign")
def assign_replacement(shift_id):
    body = _json_body()
    result = _service().assign_replacement(shift_id, body.get("worker_id"))
    return jsonify(result)


@api.post("/shifts/<shift_id>/escalate")
def escalate(shift_id):
    body = _json_body()
    result = _service().escalate(shift_id, body.get("note"))
    return jsonify(result)


@api.post("/shifts/<shift_id>/resolve")
def resolve(shift_id):
    body = _json_body()
    return jsonify(_service().resolve(shift_id, body.get("outcome"), body.get("worker_id")))


@api.post("/demo/reset")
def reset_demo():
    return jsonify(_service().reset())



@api.post("/demo/scenarios/<absent>")
def start_scenario(absent):
    return jsonify(_service().start_scenario(absent))
