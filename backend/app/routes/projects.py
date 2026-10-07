from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.deps import get_db
from app.models.project import Project
from app.models.membership import ProjectMember
from app.schemas.project import ProjectCreate

from app.auth.auth_bearer import get_current_user
from app.auth.roles import OWNER

router = APIRouter()


# ---------------- CREATE PROJECT ----------------
@router.post("/projects")
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    owner_id = current_user["user_id"]

    project = Project(
        name=data.name,
        currency=data.currency,
        owner_id=owner_id
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    # auto assign owner
    member = ProjectMember(
        user_id=owner_id,
        project_id=project.id,
        role=OWNER
    )

    db.add(member)
    db.commit()

    return {
        "message": "Project created",
        "project_id": project.id,
        "currency": project.currency,
    }


# ---------------- GET PROJECTS (ALL ROLES) ----------------
@router.get("/projects")
def get_projects(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    user_id = current_user["user_id"]

    projects = (
        db.query(Project)
        .join(ProjectMember)
        .filter(ProjectMember.user_id == user_id)
        .distinct()
        .all()
    )

    project_rows = []
    for project in projects:
        memberships = db.query(ProjectMember).filter(
            ProjectMember.user_id == user_id,
            ProjectMember.project_id == project.id,
        ).all()
        role = next((name for name in (OWNER, "viewer", "supplier") if any(member.role == name for member in memberships)), None)
        project_rows.append({
            "id": project.id,
            "name": project.name,
            "currency": project.currency,
            "owner_id": project.owner_id,
            "role": role,
            "supplier_items": [member.scope_item for member in memberships if member.role == "supplier" and member.scope_item],
        })

    return project_rows