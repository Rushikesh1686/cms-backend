from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class InwardItemOut(BaseModel):
    ici_id: int
    inward_id: int
    item_id: int
    quantity: int
    item_unit: Optional[str] = None
    remark: Optional[str] = None

    created_by: Optional[int] = None
    created_on: Optional[datetime] = None
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)

class InwardOut(BaseModel):
    ic_id: int
    inward_no: str
    outward_challan_id: int
    vendor_id: int
    inward_date: Optional[datetime] = None
    status: str
    created_by: Optional[int] = None
    created_on: Optional[datetime] = None
    updated_by: Optional[int] = None
    updated_on: Optional[datetime] = None
    items: list[InwardItemOut] = []  # 👈 Serializes child line items!

    # Pydantic v2 ORM compatibility configuration
    model_config = ConfigDict(from_attributes=True)

class InwardItemCreate(BaseModel):
    inward_id: Optional[int] = None
    item_id: int
    quantity: int
    item_unit: Optional[str] = None
    remark: Optional[str] = None


class InwardCreate(BaseModel):
    inward_no: str
    outward_challan_id: int
    vendor_id: int
    inward_date: Optional[datetime] = None
    items: list[InwardItemCreate] = []


class InwardUpdate(BaseModel):
    inward_no: Optional[str] = None
    outward_challan_id: Optional[int] = None
    vendor_id: Optional[int] = None
    inward_date: Optional[datetime] = None
    items: Optional[list[InwardItemCreate]] = None


class InwardItemUpdate(BaseModel):
    inward_id: Optional[int] = None
    item_id: Optional[int] = None
    quantity: Optional[int] = None
    item_unit: Optional[str] = None
    remark: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class InwardDropdown(BaseModel):
    ic_id: int
    inward_no: str

    model_config = ConfigDict(from_attributes=True)


class InwardPendingItem(BaseModel):
    item_id: int
    expected_qty: int
    already_received: int
    pending_qty: int
    item_unit: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)