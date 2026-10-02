from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid

from app.database.database import SessionLocal
from app.models.invitation import Invitation
from app.models.project import Project
from app.models.membership import Membership
from app.models.user import User
from app.auth.dependencies import get_current_user

router = APIRouter(prefix="/invitations", tags=["Invitations"])


# ----------------------------
# DB SESSION
# ----------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ----------------------------
# SEND INVITATION (OWNER ONLY)
# ----------------------------
@router.post("/invite")
def invite_user(
    project_id: int,
    email: str,
    role: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    project = db.query(Project).filter(
        Project.id == project_id,
        Project.owner_id == user.id
    ).first()

    if not project:
        raise HTTPException(status_code=403, detail="Not allowed")

    token = str(uuid.uuid4())

    invite = Invitation(
        email=email,
        role=role,
        project_id=project_id,
        token=token,
        status="pending"
    )

    db.add(invite)
    db.commit()
    db.refresh(invite)

    print("===================================")
    print("INVITATION SENT")
    print(f"Email: {email}")
    print(f"Role: {role}")
    print(f"Accept: http://127.0.0.1:8000/invitations/accept/{token}")
    print(f"Decline: http://127.0.0.1:8000/invitations/decline/{token}")
    print("===================================")

    return {"message": "Invitation sent", "token": token}


# ----------------------------
# ACCEPT INVITATION → CREATE MEMBERSHIP
# ----------------------------
@router.get("/accept/{token}")
def accept_invite(
    token: str,
    db: Session = Depends(get_db)
):

    invite = db.query(Invitation).filter(
        Invitation.token == token
    ).first()

    if not invite:
        raise HTTPException(status_code=404, detail="Invalid invitation")

    if invite.status != "pending":
        return {"message": "Already processed"}

    # find user by email
    user = db.query(User).filter(User.email == invite.email).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not registered yet")

    # mark invite accepted
    invite.status = "accepted"

    # CHECK IF MEMBERSHIP EXISTS
    existing = db.query(Membership).filter(
        Membership.user_id == user.id,
        Membership.project_id == invite.project_id
    ).first()

    if not existing:
        membership = Membership(
            user_id=user.id,
            project_id=invite.project_id,
            role=invite.role
        )
        db.add(membership)

    db.commit()

    return {
        "message": "Invitation accepted",
        "project_id": invite.project_id,
        "role": invite.role
    }


# ----------------------------
# DECLINE INVITATION
# ----------------------------
@router.get("/decline/{token}")
def decline_invite(
    token: str,
    db: Session = Depends(get_db)
):

    invite = db.query(Invitation).filter(
        Invitation.token == token
    ).first()

    if not invite:
        raise HTTPException(status_code=404, detail="Invalid invitation")

    if invite.status != "pending":
        return {"message": "Already processed"}

    invite.status = "declined"
    db.commit()

    return {"message": "Invitation declined"}