import json
import logging
import os
from collections import defaultdict
from datetime import datetime, timedelta
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from app.auth.auth_bearer import get_current_user
from app.auth.roles import OWNER
from app.database.deps import get_db
from app.models.expense import Expense
from app.models.membership import ProjectMember
from app.models.payment import Payment
from app.models.personal_expense import PersonalExpense
from app.models.project import Project

router = APIRouter(prefix="/ai", tags=["AI insights"])
logger = logging.getLogger(__name__)


class SpendingInsight(BaseModel):
    title: str = Field(max_length=100)
    detail: str = Field(max_length=500)
    action: str = Field(max_length=300)


class SpendingRecommendation(BaseModel):
    title: str = Field(max_length=120)
    kind: Literal["reading", "material"]
    rationale: str = Field(max_length=400)
    related_category: str | None = Field(default=None, max_length=80)


class InsightsResponse(BaseModel):
    insights: list[SpendingInsight]
    recommendations: list[SpendingRecommendation]
    project_summary: str = Field(max_length=1200)


def _user_financial_data(db: Session, user_id: int) -> dict:
    now = datetime.utcnow()
    start = now - timedelta(days=90)
    personal_rows = db.query(PersonalExpense).filter(
        PersonalExpense.user_id == user_id,
        PersonalExpense.spent_at >= start,
    ).all()
    personal_currencies = defaultdict(lambda: {"by_category": defaultdict(float), "by_month": defaultdict(float)})
    for expense in personal_rows:
        amount = float(expense.amount)
        currency_data = personal_currencies[expense.currency]
        currency_data["by_category"][expense.category] += amount
        currency_data["by_month"][expense.spent_at.strftime("%Y-%m")] += amount

    memberships = db.query(ProjectMember).filter(ProjectMember.user_id == user_id).all()
    project_access = defaultdict(lambda: {"all": False, "items": set()})
    for membership in memberships:
        if membership.role in {OWNER, "viewer"}:
            project_access[membership.project_id]["all"] = True
        elif membership.role == "supplier" and membership.scope_item:
            project_access[membership.project_id]["items"].add(membership.scope_item.lower())

    projects = []
    for project_id, access in project_access.items():
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            continue
        expense_rows = db.query(Expense).filter(Expense.project_id == project_id).all()
        payment_rows = db.query(Payment).filter(Payment.project_id == project_id).all()
        if not access["all"]:
            expense_rows = [row for row in expense_rows if row.item_name.lower() in access["items"]]
            payment_rows = [row for row in payment_rows if row.item_name and row.item_name.lower() in access["items"]]
        total_expenses = sum(row.quantity * row.unit_price for row in expense_rows)
        total_payments = sum(row.amount for row in payment_rows)
        categories = defaultdict(float)
        for row in expense_rows:
            categories[row.category or "Uncategorised"] += row.quantity * row.unit_price
        projects.append({
            "name": project.name,
            "currency": project.currency,
            "total_expenses": round(total_expenses, 2),
            "total_payments": round(total_payments, 2),
            "balance": round(total_payments - total_expenses, 2),
            "spending_by_category": {
                category: round(amount, 2) for category, amount in categories.items()
            },
        })

    return {
        "period_days": 90,
        "personal_spending": {
            "record_count": len(personal_rows),
            "by_currency": {
                currency: {
                    "by_category": {
                        category: round(amount, 2)
                        for category, amount in values["by_category"].items()
                    },
                    "by_month": {
                        month: round(amount, 2)
                        for month, amount in sorted(values["by_month"].items())
                    },
                }
                for currency, values in personal_currencies.items()
            },
        },
        "projects": projects,
    }


@router.get("/insights", response_model=InsightsResponse)
def spending_insights(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="AI insights are unavailable until GEMINI_API_KEY is configured")

    financial_data = _user_financial_data(db, user["user_id"])
    prompt = (
        "Analyze this user's last 90 days of personal spending and accessible project summaries. "
        "Return concise, evidence-based insights and practical habit suggestions. Include a reading "
        "recommendation (a general book/article topic, not a fabricated specific title) and a material "
        "recommendation only when project spending supports it. Do not invent amounts or assume a "
        "currency across different projects or personal currencies. Mention limited data when appropriate. Keep the project "
        "summary factual. Financial data follows as JSON:\n"
        + json.dumps(financial_data, separators=(",", ":"))
    )
    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=os.getenv("GEMINI_MODEL", "gemini-3.8-flash"),
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=InsightsResponse,
            ),
        )
        parsed = response.parsed
        if isinstance(parsed, InsightsResponse):
            return parsed
        if parsed is not None and hasattr(parsed, "model_dump"):
            return InsightsResponse.model_validate(parsed.model_dump())
        if not response.text:
            raise ValueError("Gemini returned an empty response")
        return InsightsResponse.model_validate_json(response.text)
    except (ValidationError, ValueError, json.JSONDecodeError) as error:
        logger.exception("Gemini returned an invalid spending insight response")
        raise HTTPException(status_code=502, detail="AI insights returned an invalid response") from error
    except Exception as error:
        logger.exception("Gemini spending insights request failed")
        raise HTTPException(status_code=502, detail="AI insights could not be generated right now") from error
