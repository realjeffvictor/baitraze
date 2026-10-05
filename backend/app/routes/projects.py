from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.deps import get_db
from app.models.project import Project
from app.models.membership import ProjectMember
from app.schemas.project import ProjectCreate

from app.auth.auth_bearer import get_current_user
from app.auth.roles import require_role, OWNER, VIEWER, SUPPLIER

router = APIRouter()


# ---------------- CREATE PROJECT (OWNER ONLY) ----------------
@router.post("/projects")
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    require_role(current_user, [OWNER])

    owner_id = current_user["user_id"]

    project = Project(
        name=data.name,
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
        "project_id": project.id
    }


# ---------------- GET PROJECTS (ALL ROLES) ----------------
@router.get("/projects")
def get_projects(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    require_role(current_user, [OWNER, VIEWER, SUPPLIER])

    user_id = current_user["user_id"]

    projects = (
        db.query(Project)
        .join(ProjectMember)
        .filter(ProjectMember.user_id == user_id)
        .all()
    )

    return projects