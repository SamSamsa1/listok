import os
import re
from hashlib import sha256

from flask import Flask, g, request
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session
from werkzeug.exceptions import HTTPException, Unauthorized

from .models import Base, make_engine
from .routes import api


def create_app(config=None):
    app = Flask(__name__, static_folder="static", static_url_path="/static")
    app.config.from_mapping(
        DATABASE_URL=os.getenv("DATABASE_URL") or "sqlite:///notes.db",
        CORS_ORIGIN=os.getenv("CORS_ORIGIN", ""),
        MAX_CONTENT_LENGTH=64 * 1024,
    )
    app.config.update(config or {})
    app.json.ensure_ascii = False
    engine = make_engine(app.config["DATABASE_URL"])
    Base.metadata.create_all(engine)
    app.extensions["engine"] = engine
    app.register_blueprint(api, url_prefix="/api")

    @app.get("/")
    def index():
        return app.send_static_file("index.html")

    @app.get("/health")
    def health():
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return {"status": "ok"}

    @app.before_request
    def open_session():
        if request.blueprint != "api" or request.method == "OPTIONS":
            return
        header = request.headers.get("Authorization", "")
        if not re.fullmatch(r"Bearer [0-9a-f]{32}", header):
            raise Unauthorized("Нужен ключ блокнота из 32 шестнадцатеричных символов.")
        g.owner = sha256(header[7:].encode()).hexdigest()
        g.db = Session(engine, expire_on_commit=False)

    @app.teardown_request
    def close_session(error):
        if "db" in g:
            g.db.close()

    @app.after_request
    def response_headers(response):
        if request.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
            response.vary.add("Origin")
            origin = request.headers.get("Origin")
            if origin and origin == app.config["CORS_ORIGIN"]:
                response.headers["Access-Control-Allow-Origin"] = origin
                response.headers["Access-Control-Allow-Methods"] = "GET, POST, PATCH, DELETE, OPTIONS"
                response.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
        return response

    @app.errorhandler(HTTPException)
    def http_error(error):
        response = error.get_response()
        response.data = app.json.dumps({"error": error.description, "status": error.code})
        response.content_type = "application/json"
        if error.code == 401:
            response.headers["WWW-Authenticate"] = "Bearer"
        return response

    @app.errorhandler(IntegrityError)
    def conflict(error):
        g.db.rollback()
        return {"error": "Такая категория уже есть или в ней остались заметки.", "status": 409}, 409

    @app.errorhandler(OperationalError)
    def unavailable(error):
        return {"error": "База данных недоступна.", "status": 503}, 503

    return app
