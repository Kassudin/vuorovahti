import os
from hmac import compare_digest
from pathlib import Path

from flask import Response, abort, request, send_from_directory

from app import create_app


def create_hosted_app():
    username = os.environ.get("DEMO_USER", "").encode()
    password = os.environ.get("DEMO_PASSWORD", "").encode()
    if not username or len(password) < 16:
        raise RuntimeError("Set DEMO_USER and a DEMO_PASSWORD of at least 16 bytes.")

    app = create_app()
    dist = Path(__file__).parent / "dist"

    @app.before_request
    def require_demo_access():
        if request.path == "/api/health" and request.method in {"GET", "HEAD"}:
            return None
        auth = request.authorization
        if not (auth and auth.type == "basic"
                and compare_digest((auth.username or "").encode(), username)
                and compare_digest((auth.password or "").encode(), password)):
            return Response(status=401, headers={"WWW-Authenticate": 'Basic realm="Vuorovahti"'})
        if request.method == "POST" and request.headers.get("X-Demo-Request") != "1":
            abort(403)

    @app.after_request
    def protect_response(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"
        )
        return response

    @app.get("/")
    def index():
        return send_from_directory(dist, "index.html")

    @app.get("/assets/<path:name>")
    def asset(name):
        return send_from_directory(dist / "assets", name)

    return app
