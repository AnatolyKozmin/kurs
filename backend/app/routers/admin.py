from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas import UserResponse, UserUpdate, ArchiveStats
from app.crud import get_users, get_user_by_id, get_statistics
from app.auth import get_current_admin
from app.models import User

router = APIRouter(prefix="/admin", tags=["Администрирование"])


@router.get("/users", response_model=List[UserResponse])
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Получить список всех пользователей (только для администраторов)"""
    users = await get_users(db, skip=skip, limit=limit)
    return users


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Обновить данные пользователя (только для администраторов)"""
    user = await get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    update_data = user_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)
    
    await db.flush()
    await db.refresh(user)
    return user


@router.get("/statistics", response_model=ArchiveStats)
async def get_archive_statistics(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """Получить статистику архива (только для администраторов)"""
    stats = await get_statistics(db)
    return ArchiveStats(**stats)
