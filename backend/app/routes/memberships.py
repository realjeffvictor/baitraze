from fastapi import APIRouter
from sqlalchemy.orm import Session

from app.database.database import SessionLocal
from app.models.membership import Membership
from app.models.project import Project

router = APIRouter()


# ADD USER TO PROJECT (ASSIGN ROLE)
@router.post("/memberships")
def add_member(project_id: int, email: str, role: str, access_code: str):
    db: Session = SessionLocal()

    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        return {"error": "Project not found"}

    member = Membership(
        project_id=project_id,
        email=email,
        role=role,
        access_code=access_code
    )

    db.add(member)
    db.commit()
    db.refresh(member)

    return {
        "message": "Member added",
        "member": member
    }


# GET PROJECT MEMBERS
@router.get("/memberships/{project_id}")
def get_members(project_id: int):
    db: Session = SessionLocal()

    members = db.query(Membership).filter(Membership.project_id == project_id).all()

    return members