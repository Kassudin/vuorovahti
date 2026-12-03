from flask import Flask, jsonify

from .api import api
from .errors import ApiError
from .services import ShiftService
from .store import DemoStore


def create_app(testing=False):
    app = Flask(__name__)
    app.config.update(TESTING=testing, JSON_SORT_KEYS=False, MAX_CONTENT_LENGTH=16 * 1024)

    store = DemoStore()
    app.extensions["demo_store"] = store
    app.extensions["shift_service"] = ShiftService(store)
    app.register_blueprint(api)

    @app.errorhandler(ApiError)
    def handle_api_error(error):
        return (
            jsonify(
                {
                    "error": {
                        "code": error.code,
                        "message": error.message,
                        "details": error.details,
                    }
                }
            ),
            error.status_code,
        )

    @app.errorhandler(413)
    def too_large(_error):
        return jsonify({"error": {"code": "BODY_TOO_LARGE", "message": "Pyyntö on liian suuri."}}), 413

    @app.errorhandler(404)
    def handle_not_found(_error):
        return jsonify({"error": {"code": "NOT_FOUND", "message": "Reittiä ei löytynyt."}}), 404

    return app

