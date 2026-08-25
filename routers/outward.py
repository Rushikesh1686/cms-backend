from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from dependencies.db import get_db
from dependencies.auth import get_current_user, require_role
from schemas.outward import OutwardCreate, OutwardOut, OutwardUpdate, OutwardItemCreate, OutwardItemOut, OutwardItemUpdate
from models.user import User
from crud.outward import (
   create_outward, get_outward_by_challan_no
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

