from sqlalchemy import Column, Integer, String, Float, ForeignKey
from app.database.database import Base

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))

    item_name = Column(String)
    quantity = Column(Float)
    unit_price = Column(Float)
    total_cost = Column(Float)
    category = Column(String)