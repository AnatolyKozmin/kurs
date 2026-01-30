from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas import FundCreate, FundUpdate, FundResponse
from app.crud import get_funds, get_fund, create_fund, update_fund, delete_fund
from app.auth import get_current_user, get_current_archivist_or_admin
from app.models import User

router = APIRouter(prefix="/funds", tags=["Фонды"])


@router.get("", response_model=List[FundResponse])
async def list_funds(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список всех фондов"""
    funds = await get_funds(db, skip=skip, limit=limit)
    return [
        FundResponse(
            id=f.id,
            number=f.number,
            name=f.name,
            description=f.description,
            start_year=f.start_year,
            end_year=f.end_year,
            created_at=f.created_at,
            inventories_count=len(f.inventories) if f.inventories else 0
        )
        for f in funds
    ]


@router.get("/{fund_id}", response_model=FundResponse)
async def get_fund_by_id(fund_id: int, db: AsyncSession = Depends(get_db)):
    """Получить фонд по ID"""
    fund = await get_fund(db, fund_id)
    if not fund:
        raise HTTPException(status_code=404, detail="Фонд не найден")
    return FundResponse(
        id=fund.id,
        number=fund.number,
        name=fund.name,
        description=fund.description,
        start_year=fund.start_year,
        end_year=fund.end_year,
        created_at=fund.created_at,
        inventories_count=len(fund.inventories) if fund.inventories else 0
    )


@router.post("", response_model=FundResponse, status_code=status.HTTP_201_CREATED)
async def create_new_fund(
    fund: FundCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Создать новый фонд (только для архивистов и администраторов)"""
    return await create_fund(db, fund)


@router.put("/{fund_id}", response_model=FundResponse)
async def update_fund_by_id(
    fund_id: int,
    fund: FundUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Обновить фонд (только для архивистов и администраторов)"""
    updated = await update_fund(db, fund_id, fund)
    if not updated:
        raise HTTPException(status_code=404, detail="Фонд не найден")
    return updated


@router.delete("/{fund_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_fund_by_id(
    fund_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Удалить фонд (только для архивистов и администраторов)"""
    deleted = await delete_fund(db, fund_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Фонд не найден")
