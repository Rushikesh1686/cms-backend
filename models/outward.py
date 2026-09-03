from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Outward(Base):
    __tablename__ = "outward_challan"

    oc_id = Column(Integer, primary_key=True, index=True)
    challan_no = Column(String(50), unique=True, nullable=False)
    challan_type = Column(String(50), nullable=True)
    firm_id = Column(Integer, nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    po_no = Column(String(50), nullable=True)
    po_date = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(20), default="Draft", nullable=False)

    created_by = Column(Integer, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_by = Column(Integer, nullable=True)
    updated_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)

    # Relationship to child line items so we added particular line SQLAlchemy automatically links header to line items
    items = relationship("OutwardItems", cascade="all, delete-orphan")

class OutwardItems(Base):

    __tablename__ = "outward_challan_items"

    oci_id = Column(Integer, primary_key=True, index=True, nullable=False)
    oc_id = Column(Integer, ForeignKey("outward_challan.oc_id"), nullable=False)
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    description = Column(String, nullable=True)
    quantity = Column(Integer, nullable=False)
    item_unit = Column(String(20), nullable=True)
    remark = Column(String, nullable=True)

    created_by = Column(Integer, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    updated_by = Column(Integer, nullable=True)
    updated_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=True)
    
