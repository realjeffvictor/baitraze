from sqlalchemy import Column, Integer, String, Float
from app.database.database import Base
import uuid


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String)
    description = Column(String)

    total_spent = Column(Float, default=0.0)

    # 🔐 unique access code for sharing/joining project
    access_code = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))