import os


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
    DB_PATH = os.path.join(INSTANCE_DIR, "vehicle_parking.db")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", f"sqlite:///{DB_PATH}")

    ADMIN_USERNAME = os.environ.get("VEHICLE_PARKING_ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD = os.environ.get("VEHICLE_PARKING_ADMIN_PASSWORD", "admin123")

