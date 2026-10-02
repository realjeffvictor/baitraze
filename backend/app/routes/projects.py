from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.database import SessionLocal
from app.models.project import Project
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


# CREATE PROJECT (ANY LOGGED IN USER)
@router.post("/projects")
def create_project(
    name: str,
    description: str,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    project = Project(
        name=name,
        description=description,
        owner_id=user.id
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return project


# GET PROJECTS (ONLY MEMBERS CAN SEE)
@router.get("/projects")
def get_projects(
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):
    return db.query(Project).filter(Project.owner_id == user.id).all()


# GET SINGLE PROJECT (OWNER OR VIEWER)
@router.get("/projects/{project_id}")
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    user=Depends(get_current_user)
):

    role = get_user_role(user.id, project_id)

    if role is None:
        raise HTTPException(status_code=403, detail="No access to project")

    require_role(role, ["owner", "viewer", "supplier"])

    project = db.query(Project).filter(Project.id == project_id).first()

    return project