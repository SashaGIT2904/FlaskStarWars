import os

from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView

from models import Characters, Planets, Starships, db


def setup_admin(app):
    """Local tool to browse the catalogue. It has no login: see ENABLE_ADMIN."""
    app.secret_key = os.environ["FLASK_APP_KEY"]
    app.config["FLASK_ADMIN_SWATCH"] = "cerulean"
    admin = Admin(app, name="Star Wars API", template_mode="bootstrap3")
    # Users are left out on purpose, so password hashes are never displayed.
    for model in (Characters, Planets, Starships):
        admin.add_view(ModelView(model, db.session))
