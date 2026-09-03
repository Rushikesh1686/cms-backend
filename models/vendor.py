from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from database import Base

class Vendor(Base):

    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    vendor_code = Column(String(50), unique=True, index=True, nullable=True)
    vendor_name = Column(String(50), unique=True, index=True, nullable=False)
    contact_person = Column(String(50), index=True, nullable=False)
    phone_no = Column(String(20), nullable=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    gst_number = Column(String(20), nullable=True)
    address = Column(String(500), nullable=True)
    notes = Column(String(500), nullable=True)
    status = Column(String(10), default="Active", nullable=False)

    created_by = Column(Integer, nullable=True)
    created_on = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_by = Column(Integer, nullable=True)
    updated_on = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)