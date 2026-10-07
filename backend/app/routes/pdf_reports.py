from datetime import datetime, timedelta
from html import escape
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO

from app.database.database import SessionLocal
from app.models.expense import Expense
from app.models.payment import Payment
from app.models.project import Project
from app.auth.dependencies import get_current_user
from app.auth.permissions import get_supplier_items, get_user_role

router = APIRouter(prefix="/pdf", tags=["PDF Reports"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/project/{project_id}")
def generate_pdf(
    project_id: int,
    period: Literal["all", "daily", "weekly", "monthly", "yearly"] = "all",
    category: str | None = None,
    item: str | None = None,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):

    if get_user_role(user.id, project_id) is None:
        raise HTTPException(status_code=403, detail="No access to this project")

    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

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

    expenses_query = db.query(Expense).filter(Expense.project_id == project_id)
    payments_query = db.query(Payment).filter(Payment.project_id == project_id)
    payment_item_query = db.query(Expense.item_name).filter(Expense.project_id == project_id)
    if start_date:
        expenses_query = expenses_query.filter(Expense.created_at >= start_date)
        payments_query = payments_query.filter(Payment.created_at >= start_date)
    if get_user_role(user.id, project_id) == "supplier":
        supplier_items = get_supplier_items(user.id, project_id)
        if not supplier_items:
            raise HTTPException(status_code=403, detail="No items have been assigned to this supplier")
        expenses_query = expenses_query.filter(Expense.item_name.in_(supplier_items))
        payments_query = payments_query.filter(Payment.item_name.in_(supplier_items))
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

    total_expense = sum(e.quantity * e.unit_price for e in expenses)
    total_payment = sum(p.amount for p in payments)
    balance = total_payment - total_expense

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()
    content = []
    currency_code = project.currency or "USD"

    def format_amount(amount):
        return f"{currency_code} {amount:,.2f}"

    content.append(Paragraph("BAITRAZE PROJECT REPORT", styles["Title"]))
    content.append(Paragraph(f"{escape(project.name)} · {escape(currency_code)} · {escape(period.title())}", styles["Normal"]))
    content.append(Spacer(1, 12))

    content.append(Paragraph(f"Total Expense: {format_amount(total_expense)}", styles["Normal"]))
    content.append(Paragraph(f"Total Payment: {format_amount(total_payment)}", styles["Normal"]))
    content.append(Paragraph(f"Balance: {format_amount(balance)}", styles["Normal"]))

    content.append(Spacer(1, 12))
    content.append(Paragraph("EXPENSES BY CATEGORY", styles["Heading2"]))
    grouped = {}
    for expense in expenses:
        category_name = expense.category or "Uncategorised"
        grouped.setdefault(category_name, []).append(expense)

    for category_name, category_expenses in sorted(grouped.items()):
        category_total = sum(expense.quantity * expense.unit_price for expense in category_expenses)
        content.append(Paragraph(f"{escape(category_name)}: {format_amount(category_total)}", styles["Heading3"]))
        for expense in category_expenses:
            text = f"{escape(expense.item_name)} | Qty: {expense.quantity:g} | Total: {format_amount(expense.quantity * expense.unit_price)}"
            content.append(Paragraph(text, styles["Normal"]))

    content.append(Spacer(1, 12))
    content.append(Paragraph("PAYMENTS", styles["Heading2"]))
    for payment in payments:
        content.append(Paragraph(f"{escape(payment.method or 'Payment')}: {format_amount(payment.amount)}", styles["Normal"]))

    doc.build(content)
    buffer.seek(0)

    return StreamingResponse(buffer, media_type="application/pdf")