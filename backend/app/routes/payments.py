from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.deps import get_db
from app.models.payment import Payment

router = APIRouter()


@router.post("/payments")
def add_payment(
    project_id: int,
    amount: float,
    method: str,
    note: str = None,
    db: Session = Depends(get_db)
):

    payment = Payment(
        project_id=project_id,
        amount=amount,
        method=method,
        note=note
    )

    db.add(payment)
    db.commit()
    db.refresh(payment)

    return {
        "message": "Payment recorded",
        "payment": payment
    }


@router.get("/payments")
def get_payments(db: Session = Depends(get_db)):
    return db.query(Payment).all()