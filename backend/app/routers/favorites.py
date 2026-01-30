from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.schemas import FavoriteCreate, FavoriteResponse, DocumentResponse
from app.crud import get_favorites, add_favorite, remove_favorite
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/favorites", tags=["Избранное"])


@router.get("", response_model=List[FavoriteResponse])
async def list_favorites(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить список избранных документов текущего пользователя"""
    favorites = await get_favorites(db, current_user.id)
    return [
        FavoriteResponse(
            id=f.id,
            document_id=f.document_id,
            created_at=f.created_at,
            document=DocumentResponse(
                id=f.document.id,
                title=f.document.title,
                description=f.document.description,
                document_type=f.document.document_type,
                document_date=f.document.document_date,
                page_numbers=f.document.page_numbers,
                location=f.document.location,
                is_digitized=f.document.is_digitized,
                case_id=f.document.case_id,
                created_at=f.document.created_at,
                updated_at=f.document.updated_at
            ) if f.document else None
        )
        for f in favorites
    ]


@router.post("", response_model=FavoriteResponse, status_code=status.HTTP_201_CREATED)
async def add_to_favorites(
    favorite: FavoriteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Добавить документ в избранное"""
    created = await add_favorite(db, current_user.id, favorite.document_id)
    return FavoriteResponse(
        id=created.id,
        document_id=created.document_id,
        created_at=created.created_at
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_from_favorites(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Удалить документ из избранного"""
    removed = await remove_favorite(db, current_user.id, document_id)
    if not removed:
        raise HTTPException(status_code=404, detail="Документ не найден в избранном")
