from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime
from datetime import datetime

from app.database.database import Base


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)

    project_id = Column(Integer, ForeignKey("projects.id"))

    amount = Column(Float, nullable=False)
    method = Column(String)
    item_name = Column(String, nullable=True)

    # ✅ IMPORTANT: enables report filtering
    created_at = Column(DateTime, default=datetime.utcnow)