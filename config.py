import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "chronocarbon-dev-secret")
    DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").lower()
    SQLITE_PATH = os.getenv("SQLITE_PATH", "instance/chronocarbon.sqlite3")
    MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
    MYSQL_USER = os.getenv("MYSQL_USER", "root")
    MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
    MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "chronocarbon_db")
    UPLOAD_FOLDER = os.path.join("uploads", "perfiles")
    DOCS_UPLOAD_FOLDER = os.path.join("static", "docs")
    MAX_CONTENT_LENGTH = 80 * 1024 * 1024
