from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from models.item import Item
from schemas.item import ItemCreate, ItemUpdate

def create_item(db: Session, item_in: ItemCreate, created_by: int, updated_by:int) -> Item:

    db_item = Item(
        item_code = item_in.item_code,
        item_name = item_in.item_name,
        item_desc = item_in.item_desc,
        item_unit = item_in.item_unit,
        created_by=created_by,
        updated_by=updated_by,
        created_on=func.now(),
        updated_on=func.now()
    )

    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item


def get_items(db: Session, skip: int = 0, limit: int = 50) -> List[Item]:

    return db.query(Item).filter(Item.status == "Active").offset(skip).limit(limit).all()

def get_item_by_id(db: Session, item_id: int) -> Optional[Item]:

    return db.query(Item).filter(Item.id == item_id).first()

def update_item(db: Session, db_item: Item, item_in: ItemUpdate, updated_id: int) -> Item:

    if item_in.item_code is not None:
        db_item.item_code = item_in.item_code

    if item_in.item_name is not None:
        db_item.item_name = item_in.item_name

    if item_in.item_desc is not None:
        db_item.item_desc = item_in.item_desc

    if item_in.item_unit is not None:
        db_item.item_unit = item_in.item_unit


    db_item.updated_by = updated_id

    db.commit()
    db.refresh(db_item)
    return db_item

def delete_item(db: Session, db_item: Item, deleted_id: int ) -> Item:

    db_item.status = "InActive"

    db_item.updated_by = deleted_id

    db.commit()
    db.refresh(db_item)
    return db_item

def get_item_by_code(db: Session, item_code: str) -> Optional[Item]:
    """
    Fetches a single Item record by unique item_code.
    """
    return db.query(Item).filter(Item.item_code == item_code).first()

def get_item_dropdown(db: Session) -> List[Item]:
    """
    Fetches active items for UI dropdowns.
    """
    return db.query(Item).filter(Item.status == "Active").all()

    



