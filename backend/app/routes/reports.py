from fastapi import APIRouter
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.database.database import SessionLocal
from app.models.project import Project
from app.models.expense import Expense
from app.models.payment import Payment

router = APIRouter()


# 📊 PROJECT SUMMARY REPORT
@router.get("/reports/project/{project_id}")
def project_report(project_id: int):
    db: Session = SessionLocal()

    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        return {"error": "Project not found"}

    expenses = db.query(Expense).filter(Expense.project_id == project_id).all()
    payments = db.query(Payment).filter(Payment.project_id == project_id).all()

    total_expenses = sum(e.total_cost for e in expenses)
    total_payments = sum(p.amount for p in payments)

    balance = total_payments - total_expenses

    return {
        "project": {
            "id": project.id,
            "name": project.name,
            "description": project.description
        },
        "summary": {
            "total_expenses": total_expenses,
            "total_payments": total_payments,
            "balance": balance
        },
        "expenses": expenses,
        "payments": payments
    }


# 📅 DAILY REPORT
@router.get("/reports/daily/{project_id}")
def daily_report(project_id: int):
    db: Session = SessionLocal()

    today = datetime.utcnow().date()
    tomorrow = today + timedelta(days=1)

    expenses = db.query(Expense).filter(
        Expense.project_id == project_id,
        Expense.id != None
    ).all()

    payments = db.query(Payment).filter(
        Payment.project_id == project_id,
        Payment.id != None
    ).all()

    return {
        "date": str(today),
        "expenses": expenses,
        "payments": payments
    }