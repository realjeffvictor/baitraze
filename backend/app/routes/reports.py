from datetime import datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from collections import defaultdict

from app.database.database import SessionLocal
from app.models.expense import Expense
from app.models.payment import Payment
from app.models.membership import ProjectMember
from app.auth.dependencies import get_current_user
from app.auth.permissions import get_supplier_items, get_user_role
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


# ============================================================
# ✅ REAL ANALYTICS DASHBOARD SUMMARY
# ============================================================
@router.get("/summary")
def dashboard_summary(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    memberships = db.query(ProjectMember).filter(ProjectMember.user_id == user.id).all()
    project_ids = {membership.project_id for membership in memberships}
    supplier_scopes = defaultdict(set)
    unrestricted_projects = set()
    for membership in memberships:
        if membership.role == "supplier" and membership.scope_item:
            supplier_scopes[membership.project_id].add(membership.scope_item)
        elif membership.role in {"owner", "viewer"}:
            unrestricted_projects.add(membership.project_id)

    expenses = db.query(Expense).filter(Expense.project_id.in_(project_ids)).all() if project_ids else []
    payments = db.query(Payment).filter(Payment.project_id.in_(project_ids)).all() if project_ids else []
    expenses = [
        expense for expense in expenses
        if expense.project_id in unrestricted_projects
        or expense.item_name in supplier_scopes.get(expense.project_id, set())
    ]
    payments = [
        payment for payment in payments
        if payment.project_id in unrestricted_projects
        or payment.item_name in supplier_scopes.get(payment.project_id, set())
    ]

    # ----------------------------
    # TOTALS
    # ----------------------------
    total_expense = sum(e.quantity * e.unit_price for e in expenses)
    total_payment = sum(p.amount for p in payments)

    # ----------------------------
    # REAL MONTHLY ANALYTICS
    # ----------------------------
    monthly_data = defaultdict(float)

    for e in expenses:

        # protect against missing date
        if not e.created_at:
            continue

        month_key = e.created_at.strftime("%b %Y")  
        monthly_data[month_key] += e.quantity * e.unit_price

    # convert dict → sorted list
    monthly_expenses = [
        {"month": k, "total": round(v, 2)}
        for k, v in sorted(monthly_data.items(), key=lambda x: x[0])
    ]

    return {
        "total_expenses": round(total_expense, 2),
        "total_payments": round(total_payment, 2),
        "monthly_expenses": monthly_expenses
    }


# ============================================================
# PROJECT REPORT (UNCHANGED - YOUR EXISTING LOGIC)
# ============================================================
@router.get("/project/{project_id}")
def project_report(
    project_id: int,
    period: Literal["all", "daily", "weekly", "monthly", "yearly"] = "all",
    category: str | None = None,
    item: str | None = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    role = get_user_role(user.id, project_id)

    if role is None:
        raise HTTPException(status_code=403, detail="No access to this project")

    require_role(role, ["owner", "viewer", "supplier"])

    # ----------------------------
    # TIME FILTER
    # ----------------------------
    now = datetime.utcnow()

    if period == "daily":
        start_date = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "weekly":
        start_date = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "monthly":
        start_date = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    elif period == "yearly":
        start_date = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        start_date = None

    # ----------------------------
    # FILTER QUERIES
    # ----------------------------
    expenses_query = db.query(Expense).filter(Expense.project_id == project_id)
    payments_query = db.query(Payment).filter(Payment.project_id == project_id)
    payment_item_query = db.query(Expense.item_name).filter(Expense.project_id == project_id)

    if start_date:
        expenses_query = expenses_query.filter(Expense.created_at >= start_date)
        payments_query = payments_query.filter(Payment.created_at >= start_date)

    categories_query = db.query(Expense.category).filter(Expense.project_id == project_id)
    if start_date:
        categories_query = categories_query.filter(Expense.created_at >= start_date)
    available_categories = sorted({value for (value,) in categories_query.all() if value})

    supplier_items = None
    if role == "supplier":
        supplier_items = get_supplier_items(user.id, project_id)
        if not supplier_items:
            raise HTTPException(status_code=403, detail="No items have been assigned to this supplier")
        expenses_query = expenses_query.filter(Expense.item_name.in_(supplier_items))
        payments_query = payments_query.filter(Payment.item_name.in_(supplier_items))
        categories_query = categories_query.filter(Expense.item_name.in_(supplier_items))
        payment_item_query = payment_item_query.filter(Expense.item_name.in_(supplier_items))

    if category:
        expenses_query = expenses_query.filter(Expense.category == category)
        payment_item_query = payment_item_query.filter(Expense.category == category)

    if item:
        expenses_query = expenses_query.filter(Expense.item_name.ilike(f"%{item}%"))
        payment_item_query = payment_item_query.filter(Expense.item_name.ilike(f"%{item}%"))

    if category or item:
        payments_query = payments_query.filter(Payment.item_name.in_(payment_item_query))

    expenses = expenses_query.all()
    payments = payments_query.all()

    # ----------------------------
    # TOTALS
    # ----------------------------
    total_expense = sum(e.quantity * e.unit_price for e in expenses)
    total_payment = sum(p.amount for p in payments)

    balance = total_payment - total_expense

    # ----------------------------
    # BREAKDOWN
    # ----------------------------
    item_breakdown = {}
    category_breakdown = {}

    for e in expenses:
        category_name = e.category or "Uncategorised"
        item_name = e.item_name
        amount = e.quantity * e.unit_price

        if category_name not in category_breakdown:
            category_breakdown[category_name] = {
                "quantity": 0,
                "total_cost": 0,
                "items": {},
            }

        if item_name not in category_breakdown[category_name]["items"]:
            category_breakdown[category_name]["items"][item_name] = {
                "quantity": 0,
                "total_cost": 0,
            }

        if item_name not in item_breakdown:
            item_breakdown[item_name] = {"quantity": 0, "total_cost": 0}

        category_breakdown[category_name]["quantity"] += e.quantity
        category_breakdown[category_name]["total_cost"] += amount
        category_breakdown[category_name]["items"][item_name]["quantity"] += e.quantity
        category_breakdown[category_name]["items"][item_name]["total_cost"] += amount
        item_breakdown[item_name]["quantity"] += e.quantity
        item_breakdown[item_name]["total_cost"] += amount

    for values in category_breakdown.values():
        values["total_cost"] = round(values["total_cost"], 2)
        for item_values in values["items"].values():
            item_values["total_cost"] = round(item_values["total_cost"], 2)
    for values in item_breakdown.values():
        values["total_cost"] = round(values["total_cost"], 2)

    return {
        "project_id": project_id,
        "period": period,
        "filter_category": category,
        "filter_item": item,
        "available_categories": available_categories,

        "summary": {
            "total_expense": total_expense,
            "total_payment": total_payment,
            "balance": balance
        },

        "category_breakdown": category_breakdown,
        "item_breakdown": item_breakdown,
        "expenses": expenses,
        "payments": payments
    }