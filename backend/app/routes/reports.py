from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from app.database.database import SessionLocal
from app.models.expense import Expense
from app.models.payment import Payment
from app.auth.dependencies import get_current_user
from app.auth.permissions import get_user_role
from app.auth.rbac import require_role

router = APIRouter(prefix="/reports", tags=["Reports"])


# ----------------------------
# DB SESSION
# ----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ----------------------------
# PROJECT REPORT
# ----------------------------
@router.get("/project/{project_id}")
def project_report(
    project_id: int,
    period: str = "all",   # all | daily | weekly | monthly
    item: str = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    # ----------------------------
    # ROLE CHECK
    # ----------------------------
    role = get_user_role(user.id, project_id)

    if role is None:
        return {"error": "No access to this project"}

    require_role(role, ["owner", "viewer", "supplier"])

    # ----------------------------
    # TIME FILTER SETUP
    # ----------------------------
    now = datetime.utcnow()

    if period == "daily":
        start_date = now - timedelta(days=1)

    elif period == "weekly":
        start_date = now - timedelta(days=7)

    elif period == "monthly":
        start_date = now - timedelta(days=30)

    else:
        start_date = None

    # ----------------------------
    # BASE QUERIES
    # ----------------------------
    expenses_query = db.query(Expense).filter(
        Expense.project_id == project_id
    )

    payments_query = db.query(Payment).filter(
        Payment.project_id == project_id
    )

    # ----------------------------
    # APPLY DATE FILTER (REAL FIX)
    # ----------------------------
    if start_date:
        expenses_query = expenses_query.filter(
            Expense.created_at >= start_date
        )

        payments_query = payments_query.filter(
            Payment.created_at >= start_date
        )

    # ----------------------------
    # ITEM FILTER
    # ----------------------------
    if item:
        expenses_query = expenses_query.filter(
            Expense.item_name.ilike(f"%{item}%")
        )

    expenses = expenses_query.all()
    payments = payments_query.all()

    # ----------------------------
    # TOTAL CALCULATIONS
    # ----------------------------
    total_expense = sum(e.quantity * e.unit_price for e in expenses)
    total_payment = sum(p.amount for p in payments)
    balance = total_payment - total_expense

    # ----------------------------
    # ITEM BREAKDOWN
    # ----------------------------
    breakdown = {}

    for e in expenses:
        name = e.item_name

        if name not in breakdown:
            breakdown[name] = {
                "quantity": 0,
                "total_cost": 0
            }

        breakdown[name]["quantity"] += e.quantity
        breakdown[name]["total_cost"] += e.quantity * e.unit_price

    # ----------------------------
    # RESPONSE
    # ----------------------------
    return {
        "project_id": project_id,
        "period": period,
        "filter_item": item,

        "summary": {
            "total_expense": total_expense,
            "total_payment": total_payment,
            "balance": balance
        },

        "item_breakdown": breakdown,

        "expenses": expenses,
        "payments": payments
    }