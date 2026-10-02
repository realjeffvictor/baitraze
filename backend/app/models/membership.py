from sqlalchemy import Column, Integer, String, ForeignKey
from app.database.database import Base


class Membership(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, index=True)

    project_id = Column(Integer, ForeignKey("projects.id"))

    email = Column(String, index=True)

    role = Column(String)  
    # owner | supplier | viewer

    access_code = Column(String, index=True)