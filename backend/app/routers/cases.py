from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas import CaseCreate, CaseUpdate, CaseResponse
from app.crud import get_cases, get_case, create_case, update_case, delete_case
from app.auth import get_current_user, get_current_archivist_or_admin
from app.models import User

router = APIRouter(prefix="/cases", tags=["Дела"])


@router.get("", response_model=List[CaseResponse])
async def list_cases(
    inventory_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список дел (можно фильтровать по описи)"""
    cases = await get_cases(db, inventory_id=inventory_id, skip=skip, limit=limit)
    return [
        CaseResponse(
            id=c.id,
            number=c.number,
            title=c.title,
            description=c.description,
            start_date=c.start_date,
            end_date=c.end_date,
            pages_count=c.pages_count,
            inventory_id=c.inventory_id,
            created_at=c.created_at,
            documents_count=len(c.documents) if c.documents else 0
        )
        for c in cases
    ]


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case_by_id(case_id: int, db: AsyncSession = Depends(get_db)):
    """Получить дело по ID"""
    case = await get_case(db, case_id)
    if not case:
        raise HTTPException(status_code=404, detail="Дело не найдено")
    return CaseResponse(
        id=case.id,
        number=case.number,
        title=case.title,
        description=case.description,
        start_date=case.start_date,
        end_date=case.end_date,
        pages_count=case.pages_count,
        inventory_id=case.inventory_id,
        created_at=case.created_at,
        documents_count=len(case.documents) if case.documents else 0
    )


@router.post("", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_new_case(
    case: CaseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Создать новое дело"""
    return await create_case(db, case)


@router.put("/{case_id}", response_model=CaseResponse)
async def update_case_by_id(
    case_id: int,
    case: CaseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Обновить дело"""
    updated = await update_case(db, case_id, case)
    if not updated:
        raise HTTPException(status_code=404, detail="Дело не найдено")
    return updated


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_case_by_id(
    case_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Удалить дело"""
    deleted = await delete_case(db, case_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Дело не найдено")
