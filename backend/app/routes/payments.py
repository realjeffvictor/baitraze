from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database.database import SessionLocal
from app.models.expense import Expense
from app.models.payment import Payment
from app.auth.dependencies import get_current_user
from app.auth.permissions import get_user_role
from app.auth.rbac import require_role

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/payments")
def add_payment(
    project_id: int,
    amount: float = Query(gt=0),
    method: str = Query(min_length=1, max_length=80),
    item_name: str = Query(min_length=1, max_length=120),
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    role = get_user_role(user.id, project_id)

    if role is None:
        raise HTTPException(status_code=403, detail="No access")

    require_role(role, ["owner"])

    item = item_name.strip()
    existing_item = db.query(Expense.id).filter(
        Expense.project_id == project_id,
        func.lower(Expense.item_name) == item.lower(),
    ).first()
    if not existing_item:
        raise HTTPException(status_code=400, detail="Choose an item already recorded for this project")

    payment = Payment(
        project_id=project_id,
        amount=amount,
        method=method.strip(),
        item_name=item,
    )

    db.add(payment)
    db.commit()

    return {"message": "Payment recorded", "item_name": item}