from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base


class Membership(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"))
    project_id = Column(Integer, ForeignKey("projects.id"))

    role = Column(String)  # owner / viewer / supplier