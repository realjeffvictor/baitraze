from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO

from app.database.database import SessionLocal
from app.models.expense import Expense
from app.models.payment import Payment
from app.auth.dependencies import get_current_user
from app.auth.permissions import get_user_role

router = APIRouter(prefix="/pdf", tags=["PDF Reports"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/project/{project_id}")
def generate_pdf(project_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):

    if get_user_role(user.id, project_id) is None:
        raise HTTPException(status_code=403, detail="No access to this project")

    expenses = db.query(Expense).filter(Expense.project_id == project_id).all()
    payments = db.query(Payment).filter(Payment.project_id == project_id).all()

    total_expense = sum(e.quantity * e.unit_price for e in expenses)
    total_payment = sum(p.amount for p in payments)
    balance = total_payment - total_expense

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()
    content = []

    content.append(Paragraph("BAITRAZE PROJECT REPORT", styles["Title"]))
    content.append(Spacer(1, 12))

    content.append(Paragraph(f"Total Expense: {total_expense}", styles["Normal"]))
    content.append(Paragraph(f"Total Payment: {total_payment}", styles["Normal"]))
    content.append(Paragraph(f"Balance: {balance}", styles["Normal"]))

    content.append(Spacer(1, 12))
    content.append(Paragraph("EXPENSE LIST:", styles["Heading2"]))

    for e in expenses:
        text = f"{e.item_name} | Qty: {e.quantity} | Price: {e.unit_price}"
        content.append(Paragraph(text, styles["Normal"]))

    doc.build(content)
    buffer.seek(0)

    return StreamingResponse(buffer, media_type="application/pdf")