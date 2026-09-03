from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from models.outward import Outward, OutwardItems
from schemas.outward import OutwardCreate, OutwardOut, OutwardUpdate, OutwardItemCreate, OutwardItemOut, OutwardItemUpdate


def get_outward_by_challan_no(db: Session, challan_no: str) -> Optional[Outward]:

    # Checking if challan is already present or not

    return db.query(Outward).filter(Outward.challan_no == challan_no).first()


def create_outward(db: Session, outward_in: OutwardCreate, created_by:int, updated_by:int) -> Outward:

    # Creating Outward challan Header and Inserting multiple line items against same outward challan.
    db_outward = Outward(
        challan_no = outward_in.challan_no,
        challan_type = outward_in.challan_type,
        firm_id = outward_in.firm_id,
        vendor_id = outward_in.vendor_id,
        po_no = outward_in.po_no,
        po_date = outward_in.po_date,
        status = "Draft",
        created_by = created_by,
        created_on = func.now(),
        updated_by = updated_by,
        updated_on = func.now(),

    )
    db.add(db_outward)
    db.flush()  #Generates db_outward.oc_id immediately!

    # Looping for inserting multiple items.

    for item in outward_in.items:

        db_item = OutwardItems(
            oc_id = db_outward.oc_id,
            item_id = item.item_id,
            description = item.description,
            quantity = item.quantity,
            item_unit = item.item_unit,
            remark = item.remark,
            created_by = created_by,
            created_on = func.now(),
            updated_by = updated_by,
            updated_on = func.now()
        )
        db.add(db_item)

    # Commiting both Header and Line Items together

    db.commit()
    db.refresh(db_outward)
    return db_outward

def get_outwards(db: Session, skip: int = 0, limit: int = 50) -> List[Outward]:
    return db.query(Outward).filter(Outward.status != "InActive").offset(skip).limit(limit).all()

def get_outward_by_id(db: Session, oc_id: int) -> Optional[Outward]:
    return db.query(Outward).filter(Outward.oc_id == oc_id, Outward.status != "InActive").first()

def update_outward(db: Session, db_outward: Outward, outward_in: OutwardUpdate, updated_id: int) -> Outward:
    # 1. Header Fields

    if outward_in.challan_no is not None:
        db_outward.challan_no = outward_in.challan_no
    if outward_in.challan_type is not None:
        db_outward.challan_type = outward_in.challan_type
    if outward_in.firm_id is not None:
        db_outward.firm_id = outward_in.firm_id
    if outward_in.vendor_id is not None:
        db_outward.vendor_id = outward_in.vendor_id
    if outward_in.po_no is not None:
        db_outward.po_no = outward_in.po_no
    if outward_in.po_date is not None:
        db_outward.po_date = outward_in.po_date

    db_outward.updated_by = updated_id
    db_outward.updated_on = func.now()

    # 2. Update child Items (If Items are avilable)
    if outward_in.items is not None:
        # Delete old items
        db.query(OutwardItems).filter(OutwardItems.oc_id == db_outward.oc_id).delete()

        # Insert updated Line Items
        for item in outward_in.items:
            db_item = OutwardItems(
            oc_id = db_outward.oc_id,
            item_id = item.item_id,
            description = item.description,
            quantity = item.quantity,
            item_unit = item.item_unit,
            remark = item.remark,
            created_by = updated_id,
            created_on = func.now(),
            updated_by = updated_id,
            updated_on = func.now()
            )
            db.add(db_item)
    

    db.commit()
    db.refresh(db_outward)
    return db_outward

def delete_outward(db: Session, db_outward: Outward, deleted_id: int) -> Outward:
    db_outward.status = "InActive"
    db_outward.updated_by = deleted_id

    db.commit()
    db.refresh(db_outward)
    return db_outward

def get_outward_dropdown(db: Session) -> List[Outward]:
    """
    Fetches active outward for UI dropdowns.
    """
    return db.query(Outward).filter(Outward.status != "InActive").all()