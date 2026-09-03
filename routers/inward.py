from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from dependencies.db import get_db
from dependencies.auth import get_current_user, require_role
from schemas.inward import (
    InwardCreate,
    InwardOut,
    InwardUpdate,
    InwardDropdown,
    InwardPendingItem
)
from models.user import User
from crud.inward import (
    create_inward,
    delete_inward,
    get_inward_by_inward_no,
    get_inward_by_id,
    get_inwards,
    get_inward_dropdown,
    update_inward,
    get_pending_items_for_outward,
    confirm_inward
)

router = APIRouter(prefix="/inwards", tags=["Inward Challans"])


@router.post("", response_model=InwardOut, status_code=status.HTTP_201_CREATED)
def add_new_inward(
    inward_data: InwardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Creates a new Inward Challan as Draft (Header + Line Items).
    """
    if get_inward_by_inward_no(db, inward_no=inward_data.inward_no):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Inward number '{inward_data.inward_no}' already exists."
        )

    new_inward = create_inward(
        db,
        inward_in=inward_data,
        created_by=current_user.id,
        updated_by=current_user.id
    )
    return new_inward


@router.get(
    "",
    response_model=list[InwardOut],
    dependencies=[Depends(require_role(["ADMIN", "USER"]))]
)
def list_inwards(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Lists all Inward Challans.
    """
    return get_inwards(db, skip=skip, limit=limit)


@router.get("/dropdown", response_model=list[InwardDropdown])
def get_inwards_for_dropdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Lightweight endpoint returning active Inward Challans for UI dropdowns.
    """
    return get_inward_dropdown(db)


@router.get("/pending-items/{outward_challan_id}", response_model=list[InwardPendingItem])
def get_outward_pending_items(
    outward_challan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Calculates expected, cumulative confirmed received, and pending quantities
    for all line items of an Outward Challan (matches PHP getChallanItemsWithReceived).
    """
    return get_pending_items_for_outward(db, outward_challan_id=outward_challan_id)


@router.get("/{ic_id}", response_model=InwardOut)
def get_inward_by_ic_id(
    ic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Gets single Inward Challan by ID.
    """
    inward = get_inward_by_id(db, ic_id=ic_id)

    if not inward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inward Challan not found."
        )

    if current_user.role != "ADMIN" and inward.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Cannot view another user's inward challan."
        )

    return inward


@router.put("/{ic_id}", response_model=InwardOut)
def update_existing_inward(
    ic_id: int,
    inward_data: InwardUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Updates an existing Inward Challan Header and Line Items.
    """
    db_inward = get_inward_by_id(db, ic_id=ic_id)
    if not db_inward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inward Challan not found."
        )

    if inward_data.inward_no:
        existing = get_inward_by_inward_no(db, inward_no=inward_data.inward_no)
        if existing and existing.ic_id != ic_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Inward number '{inward_data.inward_no}' is already taken by another challan."
            )

    updated_inward = update_inward(
        db=db,
        db_inward=db_inward,
        inward_in=inward_data,
        updated_id=current_user.id
    )

    return updated_inward


@router.post("/{ic_id}/confirm", response_model=InwardOut)
def confirm_inward_delivery(
    ic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Confirms Inward Challan delivery and automatically closes parent Outward Challan
    if all quantities are fully received (matches PHP confirmInward logic).
    """
    db_inward = get_inward_by_id(db, ic_id=ic_id)
    if not db_inward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inward Challan not found."
        )

    confirmed_inward = confirm_inward(db=db, db_inward=db_inward, user_id=current_user.id)
    return confirmed_inward


@router.delete("/{ic_id}", response_model=InwardOut)
def delete_existing_inward(
    ic_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Soft-deletes an Inward Challan.
    """
    db_inward = get_inward_by_id(db, ic_id=ic_id)
    if not db_inward:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inward Challan not found."
        )

    deleted_inward = delete_inward(db=db, db_inward=db_inward, deleted_id=current_user.id)
    return deleted_inward
