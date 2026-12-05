from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth.auth_bearer import get_current_user
from app.database.deps import get_db
from app.models.personal_expense import PersonalExpense
from app.schemas.personal_expense import PersonalExpenseCreate, PersonalExpenseOut

router = APIRouter(tags=["Personal spending"])


def _expense_data(expense: PersonalExpense) -> dict:
    return {
        "id": expense.id,
        "amount": expense.amount,
        "currency": expense.currency,
        "category": expense.category,
        "description": expense.description,
        "spent_at": expense.spent_at,
    }


@router.get("/personal-expenses", response_model=list[PersonalExpenseOut])
def list_personal_expenses(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    expenses = db.query(PersonalExpense).filter(
        PersonalExpense.user_id == user["user_id"]
    ).order_by(PersonalExpense.spent_at.desc(), PersonalExpense.id.desc()).limit(limit).all()
    return [_expense_data(expense) for expense in expenses]


@router.post("/personal-expenses", response_model=PersonalExpenseOut, status_code=status.HTTP_201_CREATED)
def create_personal_expense(
    data: PersonalExpenseCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    category = data.category.strip()
    if not category:
        raise HTTPException(status_code=422, detail="Category is required")
    expense = PersonalExpense(
        user_id=user["user_id"],
        amount=data.amount,
        currency=data.currency,
        category=category,
        description=data.description.strip() if data.description else None,
        spent_at=data.spent_at or datetime.utcnow(),
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return _expense_data(expense)


@router.put("/personal-expenses/{expense_id}", response_model=PersonalExpenseOut)
def update_personal_expense(
    expense_id: int,
    data: PersonalExpenseCreate,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    expense = db.query(PersonalExpense).filter(
        PersonalExpense.id == expense_id,
        PersonalExpense.user_id == user["user_id"],
    ).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Personal expense not found")
    category = data.category.strip()
    if not category:
        raise HTTPException(status_code=422, detail="Category is required")
    expense.amount = data.amount
    expense.currency = data.currency
    expense.category = category
    expense.description = data.description.strip() if data.description else None
    expense.spent_at = data.spent_at or datetime.utcnow()
    db.commit()
    db.refresh(expense)
    return _expense_data(expense)


@router.delete("/personal-expenses/{expense_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_personal_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    expense = db.query(PersonalExpense).filter(
        PersonalExpense.id == expense_id,
        PersonalExpense.user_id == user["user_id"],
    ).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Personal expense not found")
    db.delete(expense)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/personal-expenses/summary")
def summarize_personal_expenses(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    now = datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    base_query = db.query(PersonalExpense).filter(PersonalExpense.user_id == user["user_id"])
    count = base_query.count()
    currencies = db.query(PersonalExpense.currency).filter(
        PersonalExpense.user_id == user["user_id"]
    ).distinct().all()
    by_currency = []
    for (currency,) in currencies:
        currency_query = base_query.filter(PersonalExpense.currency == currency)
        total = currency_query.with_entities(func.coalesce(func.sum(PersonalExpense.amount), 0)).scalar()
        month_total = currency_query.filter(PersonalExpense.spent_at >= month_start).with_entities(
            func.coalesce(func.sum(PersonalExpense.amount), 0)
        ).scalar()
        categories = db.query(
            PersonalExpense.category,
            func.sum(PersonalExpense.amount),
        ).filter(
            PersonalExpense.user_id == user["user_id"],
            PersonalExpense.currency == currency,
        ).group_by(PersonalExpense.category).order_by(func.sum(PersonalExpense.amount).desc()).all()
        by_currency.append({
            "currency": currency,
            "total": float(Decimal(total)),
            "this_month": float(Decimal(month_total)),
            "by_category": [
                {"category": category, "amount": float(Decimal(amount))}
                for category, amount in categories
            ],
        })
    return {
        "count": count,
        "by_currency": by_currency,
    }
