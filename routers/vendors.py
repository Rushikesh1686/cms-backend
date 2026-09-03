from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from dependencies.db import get_db
from dependencies.auth import get_current_user, require_role
from schemas.vendor import VendorCreate, VendorOut, VendorUpdate, VendorDropdown
from models.user import User
from crud.vendor import (
    create_vendor,
    get_vendors,
    get_vendor_by_id,
    get_vendor_by_code,
    get_vendor_by_name,
    get_vendor_by_email,
    update_vendor,
    delete_vendor,
    get_vendor_dropdown
)

router = APIRouter(prefix="/vendors", tags=["Vendors"])


@router.post("", response_model=VendorOut, status_code=status.HTTP_201_CREATED)
def add_new_vendor(
    vendor_data: VendorCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Creates a new Vendor.
    Validates vendor_code, vendor_name and email uniqueness.
    """
    if vendor_data.vendor_code and get_vendor_by_code(db, vendor_code=vendor_data.vendor_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Vendor code '{vendor_data.vendor_code}' is already registered."
        )

    if get_vendor_by_name(db, vendor_name=vendor_data.vendor_name):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Vendor name '{vendor_data.vendor_name}' is already registered."
        )

    if get_vendor_by_email(db, email=vendor_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Vendor email '{vendor_data.email}' is already registered."
        )

    new_vendor = create_vendor(
        db,
        vendor_in=vendor_data,
        created_by=current_user.id,
        updated_by=current_user.id
    )
    return new_vendor

# Vendor Dropdown Route
@router.get("/dropdown", response_model=list[VendorDropdown])
def get_vendors_for_dropdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

   # Lightweight endpoint returing active vendors (id & vendor_name) for UI dropdowns.get_current_user
   return get_vendor_dropdown(db)

    
@router.get(
    "",
    response_model=list[VendorOut],
    dependencies=[Depends(require_role(["ADMIN", "USER"]))]
)
def list_vendors(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    return get_vendors(db, skip=skip, limit=limit)


@router.get("/{vendor_id}", response_model=VendorOut)
def get_vendor_by_vendor_id(
    vendor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    vendor = get_vendor_by_id(db, vendor_id=vendor_id)

    if not vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found."
        )

    if current_user.role != "ADMIN" and vendor.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Cannot view another user's vendor."
        )

    return vendor


@router.put("/{vendor_id}", response_model=VendorOut)
def update_existing_vendor(
    vendor_id: int,
    vendor_data: VendorUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Updates an existing Vendor.
    """
    db_vendor = get_vendor_by_id(db, vendor_id=vendor_id)
    if not db_vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found."
        )

    if vendor_data.vendor_name:
        existing = get_vendor_by_name(db, vendor_name=vendor_data.vendor_name)
        if existing and existing.id != vendor_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vendor name '{vendor_data.vendor_name}' is already taken by another vendor."
            )

    if vendor_data.email:
        existing_email = get_vendor_by_email(db, email=vendor_data.email)
        if existing_email and existing_email.id != vendor_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Vendor email '{vendor_data.email}' is already taken by another vendor."
            )

    updated_vendor = update_vendor(
        db=db,
        db_vendor=db_vendor,
        vendor_in=vendor_data,
        updated_id=current_user.id
    )

    return updated_vendor


@router.delete("/{vendor_id}", response_model=VendorOut)
def delete_existing_vendor(
    vendor_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_vendor = get_vendor_by_id(db, vendor_id=vendor_id)
    if not db_vendor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found."
        )

    deleted_vendor = delete_vendor(db=db, db_vendor=db_vendor, deleted_id=current_user.id)
    return deleted_vendor

 
