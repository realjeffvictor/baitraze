from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import projects, expenses, payments, memberships, reports, auth
from app.database.database import Base, engine

from app.models.user import User
from app.models.project import Project
from app.models.expense import Expense
from app.models.payment import Payment
from app.models.membership import Membership
from app.routes import invitations
from app.routes.pdf_reports import router as pdf_router

app = FastAPI(title="Baitraze API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(expenses.router)
app.include_router(payments.router)
app.include_router(memberships.router)
app.include_router(reports.router)
app.include_router(invitations.router)
app.include_router(pdf_router)


@app.get("/")
def home():
    return {"message": "Baitraze API running"}