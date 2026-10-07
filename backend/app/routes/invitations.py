import hashlib
import hmac
import logging
import os
import secrets
import smtplib
import ssl
from datetime import datetime, timedelta
from email.message import EmailMessage

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.auth.auth_bearer import get_current_user
from app.auth.auth_handler import SECRET_KEY
from app.auth.roles import OWNER
from app.database.deps import get_db
from app.models.expense import Expense
from app.models.invitation import Invitation
from app.models.membership import ProjectMember
from app.models.payment import Payment
from app.models.project import Project
from app.models.supplier_review import SupplierReview
from app.models.user import User
from app.schemas.invitations import (
    InvitationAccept,
    InvitationCreate,
    InvitationDecline,
    SupplierReviewCreate,
)

router = APIRouter()
logger = logging.getLogger(__name__)
INVITATION_TTL = timedelta(days=7)


def _owner_membership(db: Session, user_id: int, project_id: int):
    membership = db.query(ProjectMember).filter(
        ProjectMember.user_id == user_id,
        ProjectMember.project_id == project_id,
        ProjectMember.role == OWNER,
    ).first()
    if not membership:
        raise HTTPException(status_code=403, detail="Only project owners can manage access")


def _code_hash(code: str) -> str:
    return hmac.new(SECRET_KEY.encode("utf-8"), code.encode("utf-8"), hashlib.sha256).hexdigest()


def _send_invitation_email(email: str, project_name: str, role: str, item_name: str | None, code: str):
    host = os.getenv("SMTP_HOST")
    sender = os.getenv("SMTP_FROM")
    username = os.getenv("SMTP_USERNAME")
    password = os.getenv("SMTP_PASSWORD")
    use_ssl = os.getenv("SMTP_USE_SSL", "false").lower() == "true"
    frontend_url = os.getenv("FRONTEND_URL", "").rstrip("/")

    if not host or not sender or not frontend_url or bool(username) != bool(password):
        raise HTTPException(status_code=503, detail="Invitation email is not configured")
    try:
        port = int(os.getenv("SMTP_PORT", "465" if use_ssl else "587"))
    except ValueError as error:
        raise HTTPException(status_code=503, detail="Invitation email is not configured") from error

    message = EmailMessage()
    message["Subject"] = f"Baitraze project invitation: {project_name}"
    message["From"] = sender
    message["To"] = email
    access = f" for item: {item_name}" if role == "supplier" else ""
    message.set_content(
        f"You have been invited to join {project_name} on Baitraze as a {role}{access}.\n\n"
        f"Your one-time acceptance code is: {code}\n\n"
        f"Sign in or create an account at {frontend_url}/index.html, then enter this code in your Invitations panel. "
        "The code expires in 7 days. If you were not expecting this invitation, you can ignore this email."
    )

    context = ssl.create_default_context()
    smtp = smtplib.SMTP_SSL(host, port, context=context, timeout=10) if use_ssl else smtplib.SMTP(host, port, timeout=10)
    with smtp:
        smtp.ehlo()
        if not use_ssl and os.getenv("SMTP_STARTTLS", "true").lower() == "true":
            smtp.starttls(context=context)
            smtp.ehlo()
        if username:
            smtp.login(username, password)
        smtp.send_message(message)


@router.post("/invite")
def send_invite(
    data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    inviter_id = current_user["user_id"]
    _owner_membership(db, inviter_id, data.project_id)
    project = db.query(Project).filter(Project.id == data.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    item_name = data.item_name.strip() if data.item_name else None
    if data.role == "supplier":
        if not item_name:
            raise HTTPException(status_code=422, detail="Choose the item this supplier will provide")
        item_exists = db.query(Expense.id).filter(
            Expense.project_id == data.project_id,
            func.lower(Expense.item_name) == item_name.lower(),
        ).first()
        if not item_exists:
            raise HTTPException(status_code=400, detail="Add this item to the project before inviting its supplier")
    elif item_name:
        raise HTTPException(status_code=422, detail="Viewer invitations are project-wide and do not take an item")

    email = str(data.email).strip().lower()
    code = f"{secrets.randbelow(100_000_000):08d}"
    invitation = Invitation(
        email=email,
        role=data.role,
        project_id=data.project_id,
        inviter_id=inviter_id,
        item_name=item_name,
        access_code_hash=_code_hash(code),
        expires_at=datetime.utcnow() + INVITATION_TTL,
        status="pending",
    )
    db.add(invitation)
    db.commit()
    db.refresh(invitation)

    try:
        _send_invitation_email(email, project.name, data.role, item_name, code)
    except (OSError, smtplib.SMTPException, ValueError, HTTPException) as error:
        logger.exception("Could not deliver a Baitraze project invitation")
        db.delete(invitation)
        db.commit()
        if isinstance(error, HTTPException):
            raise error
        raise HTTPException(status_code=502, detail="Could not deliver the invitation email") from error

    return {"message": "Invitation emailed", "invitation_id": invitation.id}


@router.get("/invites")
def get_my_invites(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    invites = db.query(Invitation, Project.name).join(
        Project, Invitation.project_id == Project.id
    ).filter(
        func.lower(Invitation.email) == user.email.lower(),
        Invitation.status == "pending",
    ).all()
    return [
        {
            "invitation_id": invitation.id,
            "project_id": invitation.project_id,
            "project_name": project_name,
            "role": invitation.role,
            "item_name": invitation.item_name,
            "expires_at": invitation.expires_at,
            "expired": invitation.expires_at is not None and invitation.expires_at <= datetime.utcnow(),
        }
        for invitation, project_name in invites
    ]


@router.post("/invite/accept")
def accept_invite(
    data: InvitationAccept,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    invite = db.query(Invitation).filter(Invitation.id == data.invitation_id).first()
    if not invite or invite.status != "pending":
        raise HTTPException(status_code=404, detail="Invitation not found or already used")
    if not user or user.email.lower() != invite.email.lower():
        raise HTTPException(status_code=403, detail="This invitation was sent to a different email address")
    if not invite.expires_at or invite.expires_at <= datetime.utcnow():
        invite.status = "expired"
        db.commit()
        raise HTTPException(status_code=400, detail="This invitation has expired")
    if invite.code_attempts >= 5:
        invite.status = "expired"
        invite.access_code_hash = None
        db.commit()
        raise HTTPException(status_code=400, detail="Too many incorrect codes. Ask the project owner to send a new invitation.")
    if not invite.access_code_hash or not hmac.compare_digest(invite.access_code_hash, _code_hash(data.code)):
        invite.code_attempts += 1
        if invite.code_attempts >= 5:
            invite.status = "expired"
            invite.access_code_hash = None
        db.commit()
        raise HTTPException(status_code=400, detail="Invalid invitation code")

    existing = db.query(ProjectMember).filter(
        ProjectMember.user_id == user.id,
        ProjectMember.project_id == invite.project_id,
        ProjectMember.role == invite.role,
        ProjectMember.scope_item == invite.item_name,
    ).first()
    if not existing:
        db.add(ProjectMember(
            user_id=user.id,
            project_id=invite.project_id,
            role=invite.role,
            scope_item=invite.item_name,
        ))
    invite.status = "accepted"
    invite.access_code_hash = None
    db.commit()
    return {"message": "Invitation accepted", "project_id": invite.project_id}


@router.post("/invite/decline")
def decline_invite(
    data: InvitationDecline,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user = db.query(User).filter(User.id == current_user["user_id"]).first()
    invite = db.query(Invitation).filter(Invitation.id == data.invitation_id).first()
    if not invite or not user or user.email.lower() != invite.email.lower():
        raise HTTPException(status_code=404, detail="Invitation not found")
    if invite.status != "pending":
        raise HTTPException(status_code=400, detail="Invitation is no longer pending")
    invite.status = "declined"
    invite.access_code_hash = None
    db.commit()
    return {"message": "Invitation declined"}


@router.get("/projects/{project_id}/members")
def get_project_members(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    _owner_membership(db, current_user["user_id"], project_id)
    members = db.query(ProjectMember, User.email, User.name).join(
        User, ProjectMember.user_id == User.id
    ).filter(ProjectMember.project_id == project_id).all()
    return [
        {"id": member.id, "email": email, "name": name, "role": member.role, "item_name": member.scope_item}
        for member, email, name in members
    ]


@router.get("/projects/{project_id}/invites")
def get_project_invites(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    _owner_membership(db, current_user["user_id"], project_id)
    invites = db.query(Invitation).filter(
        Invitation.project_id == project_id,
        Invitation.status == "pending",
    ).order_by(Invitation.id.desc()).all()
    return [
        {
            "id": invitation.id,
            "email": invitation.email,
            "role": invitation.role,
            "item_name": invitation.item_name,
            "status": invitation.status,
            "expires_at": invitation.expires_at,
        }
        for invitation in invites
    ]


@router.get("/projects/{project_id}/supplier-reviews")
def get_project_supplier_reviews(
    project_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    _owner_membership(db, current_user["user_id"], project_id)
    reviews = db.query(SupplierReview, User.email).join(
        User, SupplierReview.user_id == User.id
    ).filter(
        SupplierReview.project_id == project_id
    ).order_by(SupplierReview.created_at.desc()).all()
    return [
        {
            "email": email,
            "item_name": review.item_name,
            "status": review.status,
            "note": review.note,
            "created_at": review.created_at,
        }
        for review, email in reviews
    ]


@router.get("/supplier/items")
def get_supplier_items_view(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_id = current_user["user_id"]
    assignments = db.query(ProjectMember, Project).join(
        Project, ProjectMember.project_id == Project.id
    ).filter(
        ProjectMember.user_id == user_id,
        ProjectMember.role == "supplier",
    ).all()
    results = []
    for membership, project in assignments:
        if not membership.scope_item:
            continue
        item_filter = func.lower(Expense.item_name) == membership.scope_item.lower()
        expenses = db.query(Expense).filter(
            Expense.project_id == project.id,
            item_filter,
        ).order_by(Expense.created_at.desc()).all()
        payments = db.query(Payment).filter(
            Payment.project_id == project.id,
            func.lower(Payment.item_name) == membership.scope_item.lower(),
        ).order_by(Payment.created_at.desc()).all()
        reviews = db.query(SupplierReview).filter(
            SupplierReview.user_id == user_id,
            SupplierReview.project_id == project.id,
            func.lower(SupplierReview.item_name) == membership.scope_item.lower(),
        ).order_by(SupplierReview.created_at.desc()).all()
        total_quantity = sum(expense.quantity for expense in expenses)
        total_cost = sum(expense.quantity * expense.unit_price for expense in expenses)
        total_paid = sum(payment.amount for payment in payments)
        results.append({
            "project_id": project.id,
            "project_name": project.name,
            "currency": project.currency,
            "item_name": membership.scope_item,
            "quantity": total_quantity,
            "total_cost": round(total_cost, 2),
            "total_paid": round(total_paid, 2),
            "remaining": round(total_cost - total_paid, 2),
            "expenses": expenses,
            "payments": payments,
            "latest_review": {
                "status": reviews[0].status,
                "note": reviews[0].note,
                "created_at": reviews[0].created_at,
            } if reviews else None,
        })
    return results


@router.post("/supplier-reviews")
def submit_supplier_review(
    data: SupplierReviewCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_id = current_user["user_id"]
    assignment = db.query(ProjectMember).filter(
        ProjectMember.user_id == user_id,
        ProjectMember.project_id == data.project_id,
        ProjectMember.role == "supplier",
        func.lower(ProjectMember.scope_item) == data.item_name.strip().lower(),
    ).first()
    if not assignment:
        raise HTTPException(status_code=403, detail="You are not assigned to this item")
    review = SupplierReview(
        user_id=user_id,
        project_id=data.project_id,
        item_name=assignment.scope_item,
        status=data.status,
        note=data.note.strip() if data.note else None,
    )
    db.add(review)
    db.commit()
    return {"message": "Response recorded", "status": review.status}