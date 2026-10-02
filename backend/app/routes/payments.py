from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import SessionLocal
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
    amount: float,
    method: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    role = get_user_role(user.id, project_id)

    if role is None:
        raise HTTPException(status_code=403, detail="No access")

    require_role(role, ["owner"])

    payment = Payment(
        project_id=project_id,
        amount=amount,
        method=method
    )

    db.add(payment)
    db.commit()

    return {"message": "Payment recorded"}