from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.database import SessionLocal
from app.models.expense import Expense
from app.auth.permissions import get_user_role
from app.auth.rbac import require_role as require_project_role
from app.auth.roles import OWNER
from app.auth.auth_bearer import get_current_user

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/expenses")
def add_expense(
    project_id: int,
    item_name: str,
    quantity: float,
    unit_price: float,
    category: str = Query(min_length=1, max_length=80),
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    role = get_user_role(user["user_id"], project_id)

    if role is None:
        raise HTTPException(status_code=403, detail="No access")

    require_project_role(role, [OWNER])

    category = category.strip()
    if not category:
        raise HTTPException(status_code=422, detail="Category is required")

    expense = Expense(
        project_id=project_id,
        item_name=item_name,
        quantity=quantity,
        unit_price=unit_price,
        category=category
    )

    db.add(expense)
    db.commit()

    return {"message": "Expense added"}