from app.database.database import SessionLocal
from app.models.membership import Membership


def get_user_role(user_id: int, project_id: int):
    db = SessionLocal()
    try:
        memberships = db.query(Membership).filter(
            Membership.user_id == user_id,
            Membership.project_id == project_id
        ).all()
        for role in ("owner", "viewer", "supplier"):
            if any(membership.role == role for membership in memberships):
                return role
        return None
    finally:
        db.close()


def get_supplier_items(user_id: int, project_id: int):
    db = SessionLocal()
    try:
        return {
            membership.scope_item
            for membership in db.query(Membership).filter(
                Membership.user_id == user_id,
                Membership.project_id == project_id,
                Membership.role == "supplier",
            ).all()
            if membership.scope_item
        }
    finally:
        db.close()