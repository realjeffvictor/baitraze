from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base


class Invitation(Base):
    __tablename__ = "invitations"

    id = Column(Integer, primary_key=True, index=True)

    email = Column(String)
    role = Column(String)  # owner/viewer/supplier

    project_id = Column(Integer, ForeignKey("projects.id"))
    token = Column(String)

    status = Column(String, default="pending")  # pending/accepted/declined