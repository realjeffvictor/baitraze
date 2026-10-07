from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from app.database.database import Base


class Invitation(Base):
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(String)
    role = Column(String)  # owner/viewer/supplier

    project_id = Column(Integer, ForeignKey("projects.id"))
    inviter_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    item_name = Column(String, nullable=True)
    access_code_hash = Column(String(64), nullable=True)
    code_attempts = Column(Integer, nullable=False, default=0)
    expires_at = Column(DateTime, nullable=True)

    status = Column(String, default="pending")  # pending/accepted/declined