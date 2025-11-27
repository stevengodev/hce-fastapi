# app/config.py

import os

class Settings:
    DB_URL: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres:postgres@localhost:5432/hce_db")
    FHIR_URL: str = os.getenv("FHIR_URL", "http://hapi:8080/fhir")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkey")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="app/templates")

settings = Settings()