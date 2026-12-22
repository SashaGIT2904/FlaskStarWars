"""Application factory: configuration, extensions and error handling."""
import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from werkzeug.exceptions import HTTPException

from admin import setup_admin
from api import api
from models import db
from seed import seed_command
from utils import APIException


def database_url():
    url = os.getenv("DATABASE_URL")
    if not url:
        # Relative SQLite paths live in Flask's instance folder.
        return "sqlite:///starwars.db"
    # Some hosts still provide the scheme SQLAlchemy no longer accepts.
    return url.replace("postgres://", "postgresql://", 1)


def create_app(config=None):
    app = Flask(__name__)
    app.url_map.strict_slashes = False
    app.config.update(
        SQLALCHEMY_DATABASE_URI=database_url(),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JWT_SECRET_KEY=os.getenv("JWT_SECRET_KEY"),
    )
    app.config.update(config or {})

    if not app.config["JWT_SECRET_KEY"]:
        raise RuntimeError("JWT_SECRET_KEY is not set. See .env.example.")

    db.init_app(app)
    Migrate(app, db)
    JWTManager(app)
    CORS(app, origins=os.getenv("CORS_ORIGINS", "*").split(","))

    # Flask-Admin has no login of its own, so it stays off unless requested.
    if os.getenv("ENABLE_ADMIN") == "1":
        setup_admin(app)

    app.register_blueprint(api)
    app.cli.add_command(seed_command)

    @app.errorhandler(APIException)
    def handle_api_error(error):
        return jsonify(error.to_dict()), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        return jsonify({"message": error.description}), error.code

    return app
