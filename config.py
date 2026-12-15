"""Configuration de l'application (lue depuis le fichier .env)."""
import os
from urllib.parse import quote_plus
from dotenv import load_dotenv

load_dotenv()
BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-a-changer")

    # URL de connexion MySQL (via le driver PyMySQL)
    _user = os.getenv("DB_USER", "root")
    _password = quote_plus(os.getenv("DB_PASSWORD", ""))
    _host = os.getenv("DB_HOST", "localhost")
    _port = os.getenv("DB_PORT", "3306")
    _name = os.getenv("DB_NAME", "stagelink")
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{_user}:{_password}@{_host}:{_port}/{_name}?charset=utf8mb4"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Téléversement des CV (PDF, 2 Mo maximum)
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads", "cvs")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    OFFRES_PAR_PAGE = 9
