from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas import InventoryCreate, InventoryUpdate, InventoryResponse
from app.crud import get_inventories, get_inventory, create_inventory, update_inventory, delete_inventory
from app.auth import get_current_user, get_current_archivist_or_admin
from app.models import User

router = APIRouter(prefix="/inventories", tags=["Описи"])


@router.get("", response_model=List[InventoryResponse])
async def list_inventories(
    fund_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список описей (можно фильтровать по фонду)"""
    inventories = await get_inventories(db, fund_id=fund_id, skip=skip, limit=limit)
    return [
        InventoryResponse(
            id=inv.id,
            number=inv.number,
            name=inv.name,
            description=inv.description,
            fund_id=inv.fund_id,
            created_at=inv.created_at,
            cases_count=len(inv.cases) if inv.cases else 0
        )
        for inv in inventories
    ]


@router.get("/{inventory_id}", response_model=InventoryResponse)
async def get_inventory_by_id(inventory_id: int, db: AsyncSession = Depends(get_db)):
    """Получить опись по ID"""
    inventory = await get_inventory(db, inventory_id)
    if not inventory:
        raise HTTPException(status_code=404, detail="Опись не найдена")
    return InventoryResponse(
        id=inventory.id,
        number=inventory.number,
        name=inventory.name,
        description=inventory.description,
        fund_id=inventory.fund_id,
        created_at=inventory.created_at,
        cases_count=len(inventory.cases) if inventory.cases else 0
    )


@router.post("", response_model=InventoryResponse, status_code=status.HTTP_201_CREATED)
async def create_new_inventory(
    inventory: InventoryCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Создать новую опись"""
    return await create_inventory(db, inventory)


@router.put("/{inventory_id}", response_model=InventoryResponse)
async def update_inventory_by_id(
    inventory_id: int,
    inventory: InventoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Обновить опись"""
    updated = await update_inventory(db, inventory_id, inventory)
    if not updated:
        raise HTTPException(status_code=404, detail="Опись не найдена")
    return updated


@router.delete("/{inventory_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_inventory_by_id(
    inventory_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Удалить опись"""
    deleted = await delete_inventory(db, inventory_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Опись не найдена")
