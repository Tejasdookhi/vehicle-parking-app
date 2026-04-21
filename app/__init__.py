import os

from flask import Flask

from config import Config
from .extensions import db, login_manager
from .models import User
from sqlalchemy import text


def create_app():
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(Config)

    os.makedirs(app.config["INSTANCE_DIR"], exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    from .routes.auth import auth_bp
    from .routes.admin import admin_bp
    from .routes.user import user_bp
    from .routes.main import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(user_bp)

    from .routes.errors import register_error_handlers

    register_error_handlers(app)

    with app.app_context():
        db.create_all()
        _ensure_schema_updates()
        _ensure_admin(app)

    return app


def _ensure_admin(app: Flask) -> None:
    username = app.config["ADMIN_USERNAME"]
    password = app.config["ADMIN_PASSWORD"]

    existing = User.query.filter_by(username=username).first()
    if existing:
        if existing.role != "admin":
            existing.role = "admin"
            db.session.commit()
        return

    admin = User(username=username, role="admin")
    admin.set_password(password)
    db.session.add(admin)
    db.session.commit()


def _ensure_schema_updates() -> None:
    columns = db.session.execute(text("PRAGMA table_info(reservations)")).fetchall()
    column_names = {column[1] for column in columns}
    if "vehicle_number" not in column_names:
        db.session.execute(text("ALTER TABLE reservations ADD COLUMN vehicle_number VARCHAR(30)"))
        db.session.commit()
