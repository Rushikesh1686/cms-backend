from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict

class ItemCreate(BaseModel):

    item_code:str
    item_name: str
    item_desc: str
    item_unit: str
    # created_by: Optional[int] = None
    # updated_by: Optional[int] = None


class ItemOut(BaseModel):

    id: int
    item_code: str
    item_name: str
    item_desc: str
    item_unit: str
    status: str
    created_by: Optional[int] = None
    created_on: datetime
    updated_by: Optional[int] = None
    updated_on: datetime

    # Pydantic v2 ORM compatibility configuration
    model_config = ConfigDict(from_attributes=True)

class ItemUpdate(BaseModel):
    item_code: Optional[str]
    item_name: Optional[str]
    item_desc: Optional[str]
    item_unit: Optional[str]

class ItemDropdown(BaseModel):
    id : int
    item_code : str
    item_name : str

    model_config = ConfigDict(from_attributes=True)
    
