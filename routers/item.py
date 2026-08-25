from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from dependencies.db import get_db
from dependencies.auth import get_current_user, require_role
from schemas.item import ItemCreate, ItemOut, ItemUpdate, ItemDropdown
from models.user import User
from crud.item import (
    create_item,
    get_items,
    get_item_by_id,
    update_item,
    delete_item,
    get_item_by_code,
    get_item_dropdown
)

router = APIRouter(prefix="/items", tags=["Items"])


@router.post("", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
def add_new_item(
    item_data: ItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Creates a new Item.
    Validates item_code uniqueness. Saves current_user.id in created_by and updated_by.
    """
    if get_item_by_code(db, item_code=item_data.item_code):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Item code '{item_data.item_code}' is already registered. Please use a unique item code."
        )

    new_item = create_item(
        db,
        item_in=item_data,
        created_by=current_user.id,
        updated_by=current_user.id
    )
    return new_item


@router.get(
    "",
    response_model=list[ItemOut],
    dependencies=[Depends(require_role(["ADMIN", "USER"]))]
)
def list_items(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    return get_items(db, skip=skip, limit=limit)

# Items Dropdown Route
@router.get("/dropdown", response_model=list[ItemDropdown])
def get_items_for_dropdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

   # Lightweight endpoint returing active vendors (id & vendor_name) for UI dropdowns.get_current_user
   return get_item_dropdown(db)

@router.get("/{item_id}", response_model=ItemOut)
def get_item_by_item_id(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    item = get_item_by_id(db, item_id=item_id)

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found."
        )

    if current_user.role != "ADMIN" and item.created_by != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Cannot view another user's item."
        )

    return item


@router.put("/{item_id}", response_model=ItemOut)
def update_existing_item(
    item_id: int,
    item_data: ItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_item = get_item_by_id(db, item_id=item_id)
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found."
        )

    if item_data.item_code:
        existing = get_item_by_code(db, item_code=item_data.item_code)
        if existing and existing.id != item_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Item code '{item_data.item_code}' is already taken by another item."
            )

    updated_item = update_item(
        db=db,
        db_item=db_item,
        item_in=item_data,
        updated_id=current_user.id
    )

    return updated_item


@router.delete("/{item_id}", response_model=ItemOut)
def delete_existing_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_item = get_item_by_id(db, item_id=item_id)
    if not db_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found."
        )

    deleted_item = delete_item(db=db, db_item=db_item, deleted_id=current_user.id)
    return deleted_item

