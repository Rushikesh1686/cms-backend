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


