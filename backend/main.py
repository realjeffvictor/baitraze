from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import projects, expenses, payments, memberships, reports
from app.database.database import Base, engine

from app.models.project import Project
from app.models.expense import Expense
from app.models.payment import Payment
from app.models.membership import Membership

app = FastAPI(title="Baitraze API")

# 🔐 SECURITY LAYER (CORS)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # later we restrict this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(projects.router)
app.include_router(expenses.router)
app.include_router(payments.router)
app.include_router(memberships.router)
app.include_router(reports.router)


@app.get("/")
def home():
    return {"message": "Baitraze API running"}