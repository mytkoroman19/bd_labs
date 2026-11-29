import os
import yaml
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.exc import IntegrityError, DataError, OperationalError, InternalError

db = SQLAlchemy()

CHECK_VIOLATION = 3819
TRIGGER_SIGNAL = 1644  # SIGNAL SQLSTATE '45000' з тригера або процедури


def _errno(e):
    orig = getattr(e, "orig", None)
    return orig.args[0] if orig is not None and orig.args and isinstance(orig.args[0], int) else None


def create_app(config_override=None):
    app = Flask(__name__)
    path = os.path.join(os.path.dirname(__file__), "..", "config", "app.yml")
    with open(path, encoding="utf-8") as f:
        app.config.update(yaml.safe_load(f)["development"])
    if os.environ.get("DATABASE_URL"):
        app.config["SQLALCHEMY_DATABASE_URI"] = os.environ["DATABASE_URL"]
    if config_override:
        app.config.update(config_override)
    app.json.sort_keys = False

    db.init_app(app)

    from .auth.route import register_routes
    register_routes(app)

    @app.errorhandler(ValueError)
    def bad_request(e):
        return jsonify({"error": str(e)}), 400

    @app.errorhandler(IntegrityError)
    def conflict(e):
        db.session.rollback()
        if _errno(e) == CHECK_VIOLATION:
            return jsonify({"error": "Check constraint violated", "detail": str(e.orig)}), 400
        return jsonify({"error": "Integrity constraint violated", "detail": str(e.orig)}), 409

    @app.errorhandler(DataError)
    def bad_data(e):
        db.session.rollback()
        return jsonify({"error": "Invalid data", "detail": str(e.orig)}), 400

    @app.errorhandler(OperationalError)
    @app.errorhandler(InternalError)
    def db_error(e):
        db.session.rollback()
        errno = _errno(e)
        if errno == TRIGGER_SIGNAL:
            return jsonify({"error": "Rejected by database trigger", "detail": str(e.orig.args[1])}), 409
        if errno == CHECK_VIOLATION:
            return jsonify({"error": "Check constraint violated", "detail": str(e.orig)}), 400
        return jsonify({"error": "Database error", "detail": str(e.orig)}), 500

    from .auth.dao import ProcedureError

    @app.errorhandler(ProcedureError)
    def procedure_error(e):
        status = 400 if e.errno in (TRIGGER_SIGNAL, CHECK_VIOLATION) else 409 if e.errno in (1062, 1451, 1452) else 500
        return jsonify({"error": "Stored procedure failed", "detail": str(e)}), status

    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"error": "Endpoint not found"}), 404

    return app
