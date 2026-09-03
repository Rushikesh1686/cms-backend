from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class OutwardItemOut(BaseModel):
    oci_id: int
    oc_id: int
    item_id: int
    description: Optional[str] = None
    quantity: int
    item_unit: Optional[str] = None
    remark: Optional[str] = None
    created_by: Optional[int] = None
    created_on: Optional[datetime] = None
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class OutwardOut(BaseModel):
    oc_id: int
    challan_no: str
    challan_type: Optional[str] = None
    firm_id: int
    vendor_id: int
    po_no: Optional[str] = None
    po_date: Optional[datetime] = None
    status: str
    created_by: Optional[int] = None
    created_on: Optional[datetime] = None
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None
    items: list[OutwardItemOut] = []  # 👈 Serializes child line items!

    # Pydantic v2 ORM compatibility configuration
    model_config = ConfigDict(from_attributes=True)


class OutwardItemCreate(BaseModel):
    item_id: int
    description: Optional[str] = None
    quantity: int
    item_unit: Optional[str] = None
    remark: Optional[str] = None

class OutwardUpdate(BaseModel):
    challan_no: Optional[str] = None
    challan_type: Optional[str] = None
    firm_id: Optional[int] = None
    vendor_id: Optional[int] = None
    po_no: Optional[str] = None
    po_date: Optional[datetime] = None
    items: Optional[list[OutwardItemCreate]] = None  # Allows updating line items!


class OutwardCreate(BaseModel):
    challan_no: str
    challan_type: Optional[str] = None
    firm_id: int
    vendor_id: int
    po_no: Optional[str] = None
    po_date: Optional[datetime] = None
    items: list[OutwardItemCreate] = []


class OutwardItemUpdate(BaseModel):
    oc_id: Optional[int] = None
    item_id: Optional[int] = None
    description: Optional[str] = None
    quantity: Optional[int] = None
    item_unit: Optional[str] = None
    remark: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class OutwardDropdown(BaseModel):
    oc_id: int
    challan_no: str

    model_config = ConfigDict(from_attributes=True)

