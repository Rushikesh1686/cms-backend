from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from database import Base

class Item(Base):
    # Item Table
    __tablename__ = "items"

    # primary id
    id = Column(Integer, primary_key=True, index=True)
    item_code = Column(String(50), unique=True, index=True, nullable=False)
    item_name = Column(String(50), nullable=False)
    item_desc = Column(String, nullable=False)
    item_unit = Column(String(10), nullable=False)
    status = Column(String(10), default="Active", nullable=False)
    created_by = Column(Integer, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_by = Column(Integer, nullable=True)
    updated_on = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)