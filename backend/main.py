import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.database import engine, Base

# routes
from app.routes.auth import router as auth_router
from app.routes.projects import router as projects_router
from app.routes.expenses import router as expenses_router
from app.routes.payments import router as payments_router
from app.routes.reports import router as reports_router
from app.routes.pdf_reports import router as pdf_router
from app.routes.invitations import router as invite_router

from app.models.user import User
from app.models.project import Project
from app.models.membership import ProjectMember
from app.schemas.user import UserCreate, UserLogin


# ---------------- APP INIT ----------------
app = FastAPI(title="Baitraze API")


# ---------------- DATABASE INIT ----------------
# Creates tables automatically on deploy (FIXES "no such table")
Base.metadata.create_all(bind=engine)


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