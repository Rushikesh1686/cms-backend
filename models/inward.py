from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Inward(Base):
    __tablename__ = "inward_challan"

    ic_id = Column(Integer, primary_key=True, index=True)
    inward_no = Column(String(50), unique=True, nullable=False)
    outward_challan_id = Column(Integer, ForeignKey("outward_challan.oc_id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    inward_date = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(20), default="Draft", nullable=False)

    created_by = Column(Integer, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_by = Column(Integer, nullable=True)
    updated_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    # Relationship to child line items
    items = relationship("InwardItems", cascade="all, delete-orphan")


class InwardItems(Base):

    __tablename__ = "inward_challan_items"

    ici_id = Column(Integer, primary_key=True, index=True)
    inward_id = Column(Integer, ForeignKey("inward_challan.ic_id"), nullable=False)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    item_unit = Column(String(20), nullable=True)
    remark = Column(String, nullable=True)

    created_by = Column(Integer, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_by = Column(Integer, nullable=True)
    updated_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

