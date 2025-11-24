import os, secrets

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", secrets.token_hex(32))
    DB_HOST = os.environ.get("DATABASE_HOST", "db")
    DB_PORT = os.environ.get("DATABASE_PORT", "5432")
    DB_NAME = os.environ.get("DATABASE_NAME", "flask_database")
    DB_USER = os.environ.get("DATABASE_USERNAME", "flask_user")
    DB_PASS = os.environ.get("DATABASE_PASSWORD", "flask_password")
    SQLALCHEMY_DATABASE_URI = f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_TIME_LIMIT = None
