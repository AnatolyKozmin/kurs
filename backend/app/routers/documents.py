from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.database import get_db
from app.schemas import DocumentCreate, DocumentUpdate, DocumentResponse, DocumentSearchResponse
from app.crud import (
    get_documents, get_document, create_document, update_document, 
    delete_document, search_documents
)
from app.auth import get_current_user, get_current_archivist_or_admin
from app.models import User, DocumentType

router = APIRouter(prefix="/documents", tags=["Документы"])


@router.get("", response_model=List[DocumentResponse])
async def list_documents(
    case_id: Optional[int] = None,
    document_type: Optional[DocumentType] = None,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список документов (можно фильтровать по делу и типу)"""
    documents = await get_documents(db, case_id=case_id, document_type=document_type, skip=skip, limit=limit)
    return documents


@router.get("/search", response_model=List[DocumentSearchResponse])
async def search_documents_endpoint(
    q: Optional[str] = Query(None, description="Поисковый запрос"),
    document_type: Optional[DocumentType] = Query(None, description="Тип документа"),
    fund_id: Optional[int] = Query(None, description="ID фонда"),
    year_from: Optional[int] = Query(None, description="Год от"),
    year_to: Optional[int] = Query(None, description="Год до"),
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """Поиск документов с фильтрами"""
    documents = await search_documents(
        db, query=q, document_type=document_type, fund_id=fund_id,
        year_from=year_from, year_to=year_to, skip=skip, limit=limit
    )
    
    result = []
    for doc in documents:
        case = doc.case
        inventory = case.inventory if case else None
        fund = inventory.fund if inventory else None
        
        result.append(DocumentSearchResponse(
            id=doc.id,
            title=doc.title,
            description=doc.description,
            document_type=doc.document_type,
            document_date=doc.document_date,
            is_digitized=doc.is_digitized,
            fund_name=fund.name if fund else "",
            fund_number=fund.number if fund else "",
            inventory_name=inventory.name if inventory else "",
            inventory_number=inventory.number if inventory else "",
            case_title=case.title if case else "",
            case_number=case.number if case else ""
        ))
    
    return result


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document_by_id(document_id: int, db: AsyncSession = Depends(get_db)):
    """Получить документ по ID"""
    document = await get_document(db, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Документ не найден")
    
    case = document.case
    inventory = case.inventory if case else None
    fund = inventory.fund if inventory else None
    
    return DocumentResponse(
        id=document.id,
        title=document.title,
        description=document.description,
        document_type=document.document_type,
        document_date=document.document_date,
        page_numbers=document.page_numbers,
        location=document.location,
        is_digitized=document.is_digitized,
        case_id=document.case_id,
        created_at=document.created_at,
        updated_at=document.updated_at,
        fund_number=fund.number if fund else None,
        inventory_number=inventory.number if inventory else None,
        case_number=case.number if case else None
    )


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_new_document(
    document: DocumentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Создать новый документ"""
    return await create_document(db, document)


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document_by_id(
    document_id: int,
    document: DocumentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Обновить документ"""
    updated = await update_document(db, document_id, document)
    if not updated:
        raise HTTPException(status_code=404, detail="Документ не найден")
    return updated


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document_by_id(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_archivist_or_admin)
):
    """Удалить документ"""
    deleted = await delete_document(db, document_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Документ не найден")
