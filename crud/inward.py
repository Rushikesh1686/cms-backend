from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from models.inward import Inward, InwardItems
from schemas.inward import InwardCreate, InwardOut, InwardUpdate, InwardItemCreate, InwardItemOut, InwardItemUpdate


def get_inward_by_inward_no(db: Session, inward_no: str) -> Optional[Inward]:

    # Checking if inward challan is already present or not

    return db.query(Inward).filter(Inward.inward_no == inward_no).first()

def create_inward(db: Session, inward_in: InwardCreate, created_by: int, updated_by: int) -> Inward:
    db_inward = Inward(
        inward_no=inward_in.inward_no,
        outward_challan_id=inward_in.outward_challan_id,
        vendor_id=inward_in.vendor_id,
        inward_date=inward_in.inward_date,
        status="Draft",
        created_by=created_by,
        created_on=func.now(),
        updated_by=updated_by,
        updated_on=func.now()
    )
    db.add(db_inward)
    db.flush()  # Generates db_inward.ic_id

    for item in inward_in.items:
        db_item = InwardItems(
            inward_id=db_inward.ic_id,
            item_id=item.item_id,
            quantity=item.quantity,
            item_unit=item.item_unit,
            remark=item.remark,
            created_by=created_by,
            created_on=func.now(),
            updated_by=updated_by,
            updated_on=func.now()
        )
        db.add(db_item)

    db.commit()
    db.refresh(db_inward)
    return db_inward

def get_inwards(db: Session, skip: int = 0, limit: int = 50) -> List[Inward]:
    return db.query(Inward).filter(Inward.status != "InActive").offset(skip).limit(limit).all()

def get_inward_by_id(db: Session, ic_id: int) -> Optional[Inward]:
    return db.query(Inward).filter(Inward.ic_id == ic_id, Inward.status != "InActive").first()

def update_inward(db: Session, db_inward: Inward, inward_in: InwardUpdate, updated_id: int) -> Inward:
    if inward_in.inward_no is not None:
        db_inward.inward_no = inward_in.inward_no
    if inward_in.outward_challan_id is not None:
        db_inward.outward_challan_id = inward_in.outward_challan_id
    if inward_in.vendor_id is not None:
        db_inward.vendor_id = inward_in.vendor_id
    if inward_in.inward_date is not None:
        db_inward.inward_date = inward_in.inward_date

    db_inward.updated_by = updated_id
    db_inward.updated_on = func.now()

    if inward_in.items is not None:
        db.query(InwardItems).filter(InwardItems.inward_id == db_inward.ic_id).delete()

        for item in inward_in.items:
            db_item = InwardItems(
                inward_id=db_inward.ic_id,
                item_id=item.item_id,
                quantity=item.quantity,
                item_unit=item.item_unit,
                remark=item.remark,
                created_by=updated_id,
                created_on=func.now(),
                updated_by=updated_id,
                updated_on=func.now()
            )
            db.add(db_item)

    db.commit()
    db.refresh(db_inward)
    return db_inward

def delete_inward(db: Session, db_inward: Inward, deleted_id: int) -> Inward:
    db_inward.status = "InActive"
    db_inward.updated_by = deleted_id

    db.commit()
    db.refresh(db_inward)
    return db_inward

def get_inward_dropdown(db: Session) -> List[Inward]:
    return db.query(Inward).filter(Inward.status != "InActive").all()

def get_pending_items_for_outward(db: Session, outward_challan_id: int) -> list:
    """
    Calculates expected, cumulative confirmed received, and pending quantities
    for all line items of an Outward Challan (matching PHP getChallanItemsWithReceived logic).
    """
    from models.outward import OutwardItems as OutwardLineItems

    outward_items = db.query(OutwardLineItems).filter(OutwardLineItems.oc_id == outward_challan_id).all()
    results = []

    for o_item in outward_items:
        # Sum already confirmed received quantities for this item
        already_received = (
            db.query(func.coalesce(func.sum(InwardItems.quantity), 0))
            .join(Inward, Inward.ic_id == InwardItems.inward_id)
            .filter(
                Inward.outward_challan_id == outward_challan_id,
                InwardItems.item_id == o_item.item_id,
                Inward.status == "Confirmed"
            )
            .scalar()
        )

        pending = o_item.quantity - already_received
        results.append({
            "item_id": o_item.item_id,
            "expected_qty": o_item.quantity,
            "already_received": already_received,
            "pending_qty": max(0, pending),
            "item_unit": o_item.item_unit
        })

    return results

def confirm_inward(db: Session, db_inward: Inward, user_id: int) -> Inward:
    """
    Confirms an Inward Challan and automatically closes the parent Outward Challan
    if all expected quantities are fully received (matching PHP confirmInward logic).
    """
    from models.outward import Outward

    db_inward.status = "Confirmed"
    db_inward.updated_by = user_id
    db_inward.updated_on = func.now()
    db.flush()  # 👈 Flushes status="Confirmed" so SQL query sees it!

    # Re-calculate pending for parent Outward Challan
    pending_list = get_pending_items_for_outward(db, db_inward.outward_challan_id)
    all_received = all(item["pending_qty"] <= 0 for item in pending_list)

    if all_received and pending_list:
        outward = db.query(Outward).filter(Outward.oc_id == db_inward.outward_challan_id).first()
        if outward:
            outward.status = "Closed"
            outward.updated_by = user_id
            outward.updated_on = func.now()

    db.commit()
    db.refresh(db_inward)
    return db_inward
