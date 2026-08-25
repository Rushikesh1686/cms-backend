from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class OutwardOut(BaseModel):
    oc_id: int
    challan_no: str
    firm_id: int
    vendor_id: int
    po_no: Optional[str] = None
    po_date: Optional[datetime] = None
    status: str
    created_by: Optional[int] = None
    created_on: Optional[datetime] = None
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None

    # Pydantic v2 ORM compatibility configuration
    model_config = ConfigDict(from_attributes=True)

class OutwardUpdate(BaseModel):
    challan_no: Optional[str] = None
    firm_id: Optional[int] = None
    vendor_id: Optional[int] = None
    po_no: Optional[str] = None
    po_date: Optional[datetime] = None

# Outward Challan Items
class OutwardItemCreate(BaseModel):
    item_id: int
    description: Optional[str] = None
    quantity: int
    remark: Optional[str] = None

# Outward Create
class OutwardCreate(BaseModel):
    challan_no: str
    firm_id: int
    vendor_id: int
    po_no: Optional[str] = None
    po_date: Optional[datetime] = None
    items: list[OutwardItemCreate] = []  # 👈 List of items to insert!

class OutwardItemOut(BaseModel):
    oci_id: int
    oc_id: int
    item_id: int
    description: Optional[str] = None
    quantity: int
    remark: Optional[str] = None
    created_by: Optional[int] = None
    created_on: Optional[datetime] = None
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None

class OutwardItemUpdate(BaseModel):
    oc_id: Optional[int] = None
    item_id: Optional[int] = None
    description: Optional[str] = None
    quantity: Optional[int] = None
    remark: Optional[str] = None

    # Pydantic v2 ORM compatibility configuration
    model_config = ConfigDict(from_attributes=True)

