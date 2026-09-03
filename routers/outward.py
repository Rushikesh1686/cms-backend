from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from dependencies.db import get_db
from dependencies.auth import get_current_user, require_role
from schemas.outward import OutwardCreate, OutwardOut, OutwardUpdate, OutwardItemCreate, OutwardItemOut, OutwardItemUpdate, OutwardDropdown
from models.user import User
from crud.outward import (
   create_outward, delete_outward, get_outward_by_challan_no, get_outward_by_id, get_outward_dropdown, get_outwards, update_outward
)

router = APIRouter(prefix="/outwards", tags=["Outwards"])

@router.post("", response_model=OutwardOut, status_code=status.HTTP_201_CREATED)
def add_new_outward(
        outward_data: OutwardCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user)
):

    # 1. uniqueness check for challan no
    if get_outward_by_challan_no(db, challan_no=outward_data.challan_no):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Challan number '{outward_data.challan_no}' already exists."
        )

    # 2. Save Outward Header and Line Items
    new_outward = create_outward(db, outward_in=outward_data, created_by=current_user.id, updated_by=current_user.id)
    return new_outward

@router.get(
    "",
    response_model=list[OutwardOut],
    dependencies=[Depends(require_role(["ADMIN","USER"]))]
)
def list_outwards(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    return get_outwards(db, skip=skip, limit=limit)


# Outward Dropdown Route
@router.get("/dropdown", response_model=list[OutwardDropdown])
def get_outwards_for_dropdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

   # Lightweight endpoint returing active vendors (id & vendor_name) for UI dropdowns.get_current_user
   return get_outward_dropdown(db)


@router.get("/{oc_id}", response_model=OutwardOut)
def get_outward_by_oc_id(
    oc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    outward = get_outward_by_id(db, oc_id=oc_id)

    if not outward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Outward Challan not found."
        )

    if current_user.role != "ADMIN" and outward.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Cannot view another user's outward challan."
        )

    return outward

@router.put("/{oc_id}", response_model=OutwardOut)
def update_existing_outward(
    oc_id: int,
    outward_data: OutwardUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
    ):

    # Updates existing outward challan Headers and Line Items.

    db_outward = get_outward_by_id(db, oc_id=oc_id)
    if not db_outward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Outward Challan not found."
        )

    if outward_data.challan_no:
        existing = get_outward_by_challan_no(db, challan_no=outward_data.challan_no)
        if existing and existing.oc_id != oc_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Challan Number '{outward_data.challan_no}' already Present."
            )

    updated_challan = update_outward(
        db=db,
        db_outward = db_outward,
        outward_in = outward_data,
        updated_id = current_user.id
    )

    return updated_challan


@router.delete("/{oc_id}", response_model=OutwardOut)
def delete_existing_outward(
    oc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_outward = get_outward_by_id(db, oc_id=oc_id)
    if not db_outward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Vendor not found."
        )

    deleted_outward = delete_outward(db=db, db_outward=db_outward, deleted_id=current_user.id)
    return deleted_outward

