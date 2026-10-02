from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.deps import get_db
from app.models.expense import Expense
from app.models.project import Project

router = APIRouter()


@router.post("/expenses")
def create_expense(
    project_id: int,
    item_name: str,
    quantity: float,
    unit_price: float,
    category: str,
    db: Session = Depends(get_db)
):

    total_cost = quantity * unit_price

    expense = Expense(
        project_id=project_id,
        item_name=item_name,
        quantity=quantity,
        unit_price=unit_price,
        total_cost=total_cost,
        category=category
    )

    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        return {"error": "Project not found"}

    project.total_spent += total_cost

    db.add(expense)
    db.commit()
    db.refresh(expense)

    return {
        "message": "Expense added successfully",
        "expense": expense
    }


@router.get("/expenses")
def get_expenses(db: Session = Depends(get_db)):
    return db.query(Expense).all()