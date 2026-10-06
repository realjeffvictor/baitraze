from app.database.database import SessionLocal
from app.models.membership import Membership


def get_user_role(user_id: int, project_id: int):
    db = SessionLocal()
    try:
        membership = db.query(Membership).filter(
            Membership.user_id == user_id,
            Membership.project_id == project_id
        ).first()
        return membership.role if membership else None
    finally:
        db.close()