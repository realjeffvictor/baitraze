from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

from app.database.database import Base


class ProjectMember(Base):
    __tablename__ = "project_members"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"))
    project_id = Column(Integer, ForeignKey("projects.id"))

    role = Column(String, nullable=False)  
    # roles: owner | viewer | supplier
    scope_item = Column(String, nullable=True)

    user = relationship("User", backref="memberships")
    project = relationship("Project", backref="members")


Membership = ProjectMember