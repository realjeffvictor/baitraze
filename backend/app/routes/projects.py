from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.deps import get_db
from app.models.project import Project
from app.models.expense import Expense

router = APIRouter()


# CREATE PROJECT
@router.post("/projects")
def create_project(name: str, description: str, db: Session = Depends(get_db)):

    project = Project(name=name, description=description)

    db.add(project)
    db.commit()
    db.refresh(project)

    return {
        "id": project.id,
        "name": project.name,
        "description": project.description,
        "access_code": project.access_code
    }


# GET ALL PROJECTS
@router.get("/projects")
def get_projects(db: Session = Depends(get_db)):
    return db.query(Project).all()


# GET SINGLE PROJECT
@router.get("/projects/{project_id}")
def get_project(project_id: int, db: Session = Depends(get_db)):

    project = db.query(Project).filter(Project.id == project_id).first()

    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    expenses = db.query(Expense).filter(Expense.project_id == project_id).all()

    return {
        "project": {
            "id": project.id,
            "name": project.name,
            "description": project.description,
            "total_spent": project.total_spent,
            "access_code": project.access_code
        },
        "expenses": expenses
    }


# JOIN PROJECT
@router.get("/projects/join/{code}")
def join_project(code: str, db: Session = Depends(get_db)):

    project = db.query(Project).filter(Project.access_code == code).first()

    if not project:
        raise HTTPException(status_code=404, detail="Invalid access code")

    return {
        "message": "Access granted",
        "project": project
    }