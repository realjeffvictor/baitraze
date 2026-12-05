import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import inspect, text

from app.database.database import engine, Base

# routes
from app.routes.auth import router as auth_router
from app.routes.projects import router as projects_router
from app.routes.expenses import router as expenses_router
from app.routes.payments import router as payments_router
from app.routes.reports import router as reports_router
from app.routes.pdf_reports import router as pdf_router
from app.routes.invitations import router as invite_router
from app.routes.personal_expenses import router as personal_expenses_router
from app.routes.ai import router as ai_router

from app.models.user import User
from app.models.project import Project
from app.models.membership import ProjectMember
from app.models.personal_expense import PersonalExpense
from app.schemas.user import UserCreate, UserLogin


# ---------------- APP INIT ----------------
app = FastAPI(title="Baitraze API")


# ---------------- DATABASE INIT ----------------
if os.getenv("RENDER", "").lower() == "true" or os.getenv("ENVIRONMENT", "").lower() == "production":
    if engine.dialect.name == "sqlite":
        raise RuntimeError("Production requires DATABASE_URL to point to a persistent PostgreSQL database.")
    if not os.getenv("JWT_SECRET_KEY"):
        raise RuntimeError("Production requires a stable JWT_SECRET_KEY environment variable.")

# Creates tables automatically on deploy (FIXES "no such table")
Base.metadata.create_all(bind=engine)
column_migrations = {
    "projects": {"currency": "VARCHAR(3) NOT NULL DEFAULT 'USD'"},
    "project_members": {"scope_item": "VARCHAR"},
    "payments": {"item_name": "VARCHAR"},
    "invitations": {
        "inviter_id": "INTEGER REFERENCES users(id)",
        "item_name": "VARCHAR",
        "access_code_hash": "VARCHAR(64)",
        "code_attempts": "INTEGER NOT NULL DEFAULT 0",
        "expires_at": "TIMESTAMP",
    },
}
for table_name, columns in column_migrations.items():
    existing_columns = {column["name"] for column in inspect(engine).get_columns(table_name)}
    for column_name, column_type in columns.items():
        if column_name not in existing_columns:
            with engine.begin() as connection:
                connection.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"))


# ---------------- CORS ----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten later in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------- ROUTES ----------------
app.include_router(auth_router)
app.include_router(projects_router)
app.include_router(expenses_router)
app.include_router(payments_router)
app.include_router(reports_router)
app.include_router(pdf_router)
app.include_router(invite_router)
app.include_router(personal_expenses_router)
app.include_router(ai_router)


# ---------------- HEALTH CHECK ----------------
@app.get("/")
def home():
    return {"message": "Baitraze API is running"}


# ---------------- RENDER SAFE PORT ----------------
PORT = int(os.environ.get("PORT", 8000))


# ---------------- LOCAL RUN ONLY ----------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=PORT, reload=True)