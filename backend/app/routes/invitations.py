from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.deps import get_db
from app.auth.auth_bearer import get_current_user
from app.auth.roles import require_role, OWNER, VIEWER, SUPPLIER

from app.models.invitation import Invitation
from app.models.membership import ProjectMember

from app.schemas.invitations import InvitationCreate

router = APIRouter()


# ---------------- SEND INVITE ----------------
@router.post("/invite")
def send_invite(
    data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    require_role(current_user, [OWNER])

    invite = Invitation(
        email=data.email,
        role=data.role,
        project_id=data.project_id,
        inviter_id=current_user["user_id"],
        status="pending"
    )

    db.add(invite)
    db.commit()

    return {"message": "Invite sent", "invite_id": invite.id}


# ---------------- ACCEPT INVITE ----------------
@router.post("/invite/accept")
def accept_invite(
    data: dict,
    db: Session = Depends(get_db)
):

    invite = db.query(Invitation).filter(
        Invitation.id == data["invitation_id"]
    ).first()

    if not invite:
        raise HTTPException(status_code=404, detail="Invite not found")

    invite.status = "accepted"

    # create membership automatically
    membership = ProjectMember(
        user_id=data["user_id"],
        project_id=invite.project_id,
        role=invite.role
    )

    db.add(membership)
    db.commit()

    return {"message": "Invite accepted"}


# ---------------- DECLINE INVITE ----------------
@router.post("/invite/decline")
def decline_invite(
    data: dict,
    db: Session = Depends(get_db)
):

    invite = db.query(Invitation).filter(
        Invitation.id == data["invitation_id"]
    ).first()

    if not invite:
        raise HTTPException(status_code=404, detail="Invite not found")

    invite.status = "declined"
    db.commit()

    return {"message": "Invite declined"}


# ---------------- GET MY INVITES ----------------
@router.get("/invites")
def get_invites(
    email: str,
    db: Session = Depends(get_db)
):

    invites = db.query(Invitation).filter(
        Invitation.email == email
    ).all()

    return invites