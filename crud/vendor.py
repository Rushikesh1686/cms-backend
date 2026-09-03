from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from models.vendor import Vendor
from schemas.vendor import VendorCreate, VendorUpdate

def create_vendor(db: Session, vendor_in: VendorCreate, created_by: int, updated_by: int) -> Vendor:
    db_vendor = Vendor(
        vendor_code=vendor_in.vendor_code,
        vendor_name=vendor_in.vendor_name,
        contact_person=vendor_in.contact_person,
        phone_no=vendor_in.phone_no,
        email=vendor_in.email,
        gst_number=vendor_in.gst_number,
        address=vendor_in.address,
        notes=vendor_in.notes,
        status="Active",
        created_by=created_by,
        updated_by=updated_by,
        created_on=func.now(),
        updated_on=func.now()
    )

    db.add(db_vendor)
    db.commit()
    db.refresh(db_vendor)
    return db_vendor

def get_vendors(db: Session, skip: int = 0, limit: int = 50) -> List[Vendor]:
    return db.query(Vendor).filter(Vendor.status == "Active").offset(skip).limit(limit).all()

def get_vendor_by_id(db: Session, vendor_id: int) -> Optional[Vendor]:
    return db.query(Vendor).filter(Vendor.id == vendor_id).first()

def get_vendor_by_code(db: Session, vendor_code: str) -> Optional[Vendor]:
    return db.query(Vendor).filter(Vendor.vendor_code == vendor_code).first()

def get_vendor_by_name(db: Session, vendor_name: str) -> Optional[Vendor]:
    return db.query(Vendor).filter(Vendor.vendor_name == vendor_name).first()

def get_vendor_by_email(db: Session, email: str) -> Optional[Vendor]:
    return db.query(Vendor).filter(Vendor.email == email).first()

def update_vendor(db: Session, db_vendor: Vendor, vendor_in: VendorUpdate, updated_id: int) -> Vendor:
    if vendor_in.vendor_code is not None:
        db_vendor.vendor_code = vendor_in.vendor_code
    if vendor_in.vendor_name is not None:
        db_vendor.vendor_name = vendor_in.vendor_name
    if vendor_in.contact_person is not None:
        db_vendor.contact_person = vendor_in.contact_person
    if vendor_in.phone_no is not None:
        db_vendor.phone_no = vendor_in.phone_no
    if vendor_in.email is not None:
        db_vendor.email = vendor_in.email
    if vendor_in.gst_number is not None:
        db_vendor.gst_number = vendor_in.gst_number
    if vendor_in.address is not None:
        db_vendor.address = vendor_in.address
    if vendor_in.notes is not None:
        db_vendor.notes = vendor_in.notes
    if vendor_in.status is not None:
        db_vendor.status = vendor_in.status

    db_vendor.updated_by = updated_id

    db.commit()
    db.refresh(db_vendor)
    return db_vendor

def delete_vendor(db: Session, db_vendor: Vendor, deleted_id: int) -> Vendor:
    db_vendor.status = "InActive"
    db_vendor.updated_by = deleted_id

    db.commit()
    db.refresh(db_vendor)
    return db_vendor

def get_vendor_dropdown(db: Session) -> List[Vendor]:
    """
    Fetches active vendors for UI dropdowns.
    """
    return db.query(Vendor).filter(Vendor.status == "Active").all()




