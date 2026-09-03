from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, ConfigDict

class VendorCreate(BaseModel):
    vendor_code: Optional[str] = None
    vendor_name: str
    contact_person: str
    email: EmailStr
    phone_no: Optional[str] = None
    gst_number: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None


class VendorOut(BaseModel):
    id: int
    vendor_code: Optional[str] = None
    vendor_name: str
    contact_person: str
    email: EmailStr
    phone_no: Optional[str] = None
    gst_number: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None
    status: str
    created_by: Optional[int] = None
    created_on: datetime
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None

    # Pydantic v2 ORM compatibility configuration
    model_config = ConfigDict(from_attributes=True)


class VendorUpdate(BaseModel):
    vendor_code: Optional[str] = None
    vendor_name: Optional[str] = None
    contact_person: Optional[str] = None
    email: Optional[EmailStr] = None
    phone_no: Optional[str] = None
    gst_number: Optional[str] = None
    address: Optional[str] = None
    notes: Optional[str] = None


class VendorDropdown(BaseModel):
    id: int
    vendor_code: Optional[str] = None
    vendor_name: str

    model_config = ConfigDict(from_attributes=True)