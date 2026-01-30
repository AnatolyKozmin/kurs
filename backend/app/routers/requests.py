from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas import DocumentRequestCreate, DocumentRequestUpdate, DocumentRequestResponse
from app.crud import get_requests, get_request, create_request, update_request
from app.auth import get_current_user, get_current_archivist_or_admin
from app.models import User, RequestStatus

router = APIRouter(prefix="/requests", tags=["Заявки"])


@router.get("", response_model=List[DocumentRequestResponse])
async def list_requests(
    status: Optional[RequestStatus] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить список заявок (пользователь видит только свои, архивист/админ - все)"""
    if current_user.role == "researcher":
        requests = await get_requests(db, user_id=current_user.id, status=status, skip=skip, limit=limit)
    else:
        requests = await get_requests(db, status=status, skip=skip, limit=limit)
    
    return [
        DocumentRequestResponse(
            id=r.id,
            document_id=r.document_id,
            user_id=r.user_id,
            purpose=r.purpose,
            visit_date=r.visit_date,
            status=r.status,
            admin_comment=r.admin_comment,
            created_at=r.created_at,
            updated_at=r.updated_at,
            document_title=r.document.title if r.document else None,
            user_name=r.user.full_name if r.user else None
        )
        for r in requests
    ]


@router.get("/{request_id}", response_model=DocumentRequestResponse)
async def get_request_by_id(
    request_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Получить заявку по ID"""
    request = await get_request(db, request_id)
    if not request:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    
    # Проверка прав доступа
    if current_user.role == "researcher" and request.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Доступ запрещен")
    
    return DocumentRequestResponse(
        id=request.id,
        document_id=request.document_id,
        user_id=request.user_id,
        purpose=request.purpose,
        visit_date=request.visit_date,
        status=request.status,
        admin_comment=request.admin_comment,
        created_at=request.created_at,
        updated_at=request.updated_at,
        document_title=request.document.title if request.document else None,
        user_name=request.user.full_name if request.user else None
    )


@router.post("", response_model=DocumentRequestResponse, status_code=status.HTTP_201_CREATED)
async def create_new_request(
    request: DocumentRequestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Создать новую заявку на просмотр документа"""
    created = await create_request(db, request, current_user.id)
    return DocumentRequestResponse(
        id=created.id,
        document_id=created.document_id,
        user_id=created.user_id,
        purpose=created.purpose,
        visit_date=created.visit_date,
        status=created.status,
        admin_comment=created.admin_comment,
        created_at=created.created_at,
        updated_at=created.updated_at
    )


@router.put("/{request_id}", response_model=DocumentRequestResponse)
async def update_request_by_id(
    request_id: int,
    request: DocumentRequestUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Обновить статус заявки (только для архивистов и администраторов)"""
    updated = await update_request(db, request_id, request)
    if not updated:
        raise HTTPException(status_code=404, detail="Заявка не найдена")
    
    return DocumentRequestResponse(
        id=updated.id,
        document_id=updated.document_id,
        user_id=updated.user_id,
        purpose=updated.purpose,
        visit_date=updated.visit_date,
        status=updated.status,
        admin_comment=updated.admin_comment,
        created_at=updated.created_at,
        updated_at=updated.updated_at,
        document_title=updated.document.title if updated.document else None,
        user_name=updated.user.full_name if updated.user else None
    )
