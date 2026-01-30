from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
from typing import Optional, List
from app.models import (
    User, Fund, Inventory, Case, Document, 
    DocumentRequest, Favorite, UserRole, RequestStatus, DocumentType
)
from app.schemas import (
    UserCreate, FundCreate, FundUpdate, InventoryCreate, InventoryUpdate,
    CaseCreate, CaseUpdate, DocumentCreate, DocumentUpdate,
    DocumentRequestCreate, DocumentRequestUpdate
)
from app.auth import get_password_hash


# ===== User CRUD =====
async def get_user_by_email(db: AsyncSession, email: str) -> Optional[User]:
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def create_user(db: AsyncSession, user: UserCreate, role: UserRole = UserRole.RESEARCHER) -> User:
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=role
    )
    db.add(db_user)
    await db.flush()
    await db.refresh(db_user)
    return db_user


async def get_users(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[User]:
    result = await db.execute(select(User).offset(skip).limit(limit))
    return result.scalars().all()


# ===== Fund CRUD =====
async def get_funds(db: AsyncSession, skip: int = 0, limit: int = 100) -> List[Fund]:
    result = await db.execute(
        select(Fund)
        .options(selectinload(Fund.inventories))
        .offset(skip).limit(limit)
    )
    return result.scalars().all()


async def get_fund(db: AsyncSession, fund_id: int) -> Optional[Fund]:
    result = await db.execute(
        select(Fund)
        .options(selectinload(Fund.inventories))
        .where(Fund.id == fund_id)
    )
    return result.scalar_one_or_none()


async def create_fund(db: AsyncSession, fund: FundCreate) -> Fund:
    db_fund = Fund(**fund.model_dump())
    db.add(db_fund)
    await db.flush()
    await db.refresh(db_fund)
    return db_fund


async def update_fund(db: AsyncSession, fund_id: int, fund: FundUpdate) -> Optional[Fund]:
    db_fund = await get_fund(db, fund_id)
    if db_fund:
        update_data = fund.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_fund, key, value)
        await db.flush()
        await db.refresh(db_fund)
    return db_fund


async def delete_fund(db: AsyncSession, fund_id: int) -> bool:
    db_fund = await get_fund(db, fund_id)
    if db_fund:
        await db.delete(db_fund)
        return True
    return False


# ===== Inventory CRUD =====
async def get_inventories(db: AsyncSession, fund_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[Inventory]:
    query = select(Inventory).options(selectinload(Inventory.cases))
    if fund_id:
        query = query.where(Inventory.fund_id == fund_id)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


async def get_inventory(db: AsyncSession, inventory_id: int) -> Optional[Inventory]:
    result = await db.execute(
        select(Inventory)
        .options(selectinload(Inventory.cases), selectinload(Inventory.fund))
        .where(Inventory.id == inventory_id)
    )
    return result.scalar_one_or_none()


async def create_inventory(db: AsyncSession, inventory: InventoryCreate) -> Inventory:
    db_inventory = Inventory(**inventory.model_dump())
    db.add(db_inventory)
    await db.flush()
    await db.refresh(db_inventory)
    return db_inventory


async def update_inventory(db: AsyncSession, inventory_id: int, inventory: InventoryUpdate) -> Optional[Inventory]:
    db_inventory = await get_inventory(db, inventory_id)
    if db_inventory:
        update_data = inventory.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_inventory, key, value)
        await db.flush()
        await db.refresh(db_inventory)
    return db_inventory


async def delete_inventory(db: AsyncSession, inventory_id: int) -> bool:
    db_inventory = await get_inventory(db, inventory_id)
    if db_inventory:
        await db.delete(db_inventory)
        return True
    return False


# ===== Case CRUD =====
async def get_cases(db: AsyncSession, inventory_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[Case]:
    query = select(Case).options(selectinload(Case.documents))
    if inventory_id:
        query = query.where(Case.inventory_id == inventory_id)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


async def get_case(db: AsyncSession, case_id: int) -> Optional[Case]:
    result = await db.execute(
        select(Case)
        .options(selectinload(Case.documents), selectinload(Case.inventory))
        .where(Case.id == case_id)
    )
    return result.scalar_one_or_none()


async def create_case(db: AsyncSession, case: CaseCreate) -> Case:
    db_case = Case(**case.model_dump())
    db.add(db_case)
    await db.flush()
    await db.refresh(db_case)
    return db_case


async def update_case(db: AsyncSession, case_id: int, case: CaseUpdate) -> Optional[Case]:
    db_case = await get_case(db, case_id)
    if db_case:
        update_data = case.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_case, key, value)
        await db.flush()
        await db.refresh(db_case)
    return db_case


async def delete_case(db: AsyncSession, case_id: int) -> bool:
    db_case = await get_case(db, case_id)
    if db_case:
        await db.delete(db_case)
        return True
    return False


# ===== Document CRUD =====
async def get_documents(
    db: AsyncSession, 
    case_id: Optional[int] = None,
    document_type: Optional[DocumentType] = None,
    skip: int = 0, 
    limit: int = 100
) -> List[Document]:
    query = select(Document)
    if case_id:
        query = query.where(Document.case_id == case_id)
    if document_type:
        query = query.where(Document.document_type == document_type)
    result = await db.execute(query.offset(skip).limit(limit))
    return result.scalars().all()


async def get_document(db: AsyncSession, document_id: int) -> Optional[Document]:
    result = await db.execute(
        select(Document)
        .options(selectinload(Document.case))
        .where(Document.id == document_id)
    )
    return result.scalar_one_or_none()


async def create_document(db: AsyncSession, document: DocumentCreate) -> Document:
    db_document = Document(**document.model_dump())
    db.add(db_document)
    await db.flush()
    await db.refresh(db_document)
    return db_document


async def update_document(db: AsyncSession, document_id: int, document: DocumentUpdate) -> Optional[Document]:
    db_document = await get_document(db, document_id)
    if db_document:
        update_data = document.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_document, key, value)
        await db.flush()
        await db.refresh(db_document)
    return db_document


async def delete_document(db: AsyncSession, document_id: int) -> bool:
    db_document = await get_document(db, document_id)
    if db_document:
        await db.delete(db_document)
        return True
    return False


async def search_documents(
    db: AsyncSession,
    query: Optional[str] = None,
    document_type: Optional[DocumentType] = None,
    fund_id: Optional[int] = None,
    year_from: Optional[int] = None,
    year_to: Optional[int] = None,
    skip: int = 0,
    limit: int = 50
) -> List[Document]:
    stmt = (
        select(Document)
        .join(Case)
        .join(Inventory)
        .join(Fund)
        .options(
            selectinload(Document.case).selectinload(Case.inventory).selectinload(Inventory.fund)
        )
    )
    
    if query:
        search_filter = or_(
            Document.title.ilike(f"%{query}%"),
            Document.description.ilike(f"%{query}%")
        )
        stmt = stmt.where(search_filter)
    
    if document_type:
        stmt = stmt.where(Document.document_type == document_type)
    
    if fund_id:
        stmt = stmt.where(Fund.id == fund_id)
    
    if year_from:
        stmt = stmt.where(func.extract('year', Document.document_date) >= year_from)
    
    if year_to:
        stmt = stmt.where(func.extract('year', Document.document_date) <= year_to)
    
    result = await db.execute(stmt.offset(skip).limit(limit))
    return result.scalars().all()


# ===== Document Request CRUD =====
async def get_requests(
    db: AsyncSession,
    user_id: Optional[int] = None,
    status: Optional[RequestStatus] = None,
    skip: int = 0,
    limit: int = 100
) -> List[DocumentRequest]:
    query = select(DocumentRequest).options(
        selectinload(DocumentRequest.document),
        selectinload(DocumentRequest.user)
    )
    if user_id:
        query = query.where(DocumentRequest.user_id == user_id)
    if status:
        query = query.where(DocumentRequest.status == status)
    result = await db.execute(query.order_by(DocumentRequest.created_at.desc()).offset(skip).limit(limit))
    return result.scalars().all()


async def get_request(db: AsyncSession, request_id: int) -> Optional[DocumentRequest]:
    result = await db.execute(
        select(DocumentRequest)
        .options(selectinload(DocumentRequest.document), selectinload(DocumentRequest.user))
        .where(DocumentRequest.id == request_id)
    )
    return result.scalar_one_or_none()


async def create_request(db: AsyncSession, request: DocumentRequestCreate, user_id: int) -> DocumentRequest:
    db_request = DocumentRequest(**request.model_dump(), user_id=user_id)
    db.add(db_request)
    await db.flush()
    await db.refresh(db_request)
    return db_request


async def update_request(db: AsyncSession, request_id: int, request: DocumentRequestUpdate) -> Optional[DocumentRequest]:
    db_request = await get_request(db, request_id)
    if db_request:
        update_data = request.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_request, key, value)
        await db.flush()
        await db.refresh(db_request)
    return db_request


# ===== Favorite CRUD =====
async def get_favorites(db: AsyncSession, user_id: int) -> List[Favorite]:
    result = await db.execute(
        select(Favorite)
        .options(selectinload(Favorite.document))
        .where(Favorite.user_id == user_id)
    )
    return result.scalars().all()


async def add_favorite(db: AsyncSession, user_id: int, document_id: int) -> Favorite:
    # Check if already exists
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.document_id == document_id)
    )
    existing = result.scalar_one_or_none()
    if existing:
        return existing
    
    db_favorite = Favorite(user_id=user_id, document_id=document_id)
    db.add(db_favorite)
    await db.flush()
    await db.refresh(db_favorite)
    return db_favorite


async def remove_favorite(db: AsyncSession, user_id: int, document_id: int) -> bool:
    result = await db.execute(
        select(Favorite).where(Favorite.user_id == user_id, Favorite.document_id == document_id)
    )
    favorite = result.scalar_one_or_none()
    if favorite:
        await db.delete(favorite)
        return True
    return False


# ===== Statistics =====
async def get_statistics(db: AsyncSession) -> dict:
    funds_count = await db.execute(select(func.count(Fund.id)))
    inventories_count = await db.execute(select(func.count(Inventory.id)))
    cases_count = await db.execute(select(func.count(Case.id)))
    documents_count = await db.execute(select(func.count(Document.id)))
    digitized_count = await db.execute(select(func.count(Document.id)).where(Document.is_digitized == True))
    users_count = await db.execute(select(func.count(User.id)))
    pending_count = await db.execute(
        select(func.count(DocumentRequest.id)).where(DocumentRequest.status == RequestStatus.PENDING)
    )
    
    return {
        "total_funds": funds_count.scalar(),
        "total_inventories": inventories_count.scalar(),
        "total_cases": cases_count.scalar(),
        "total_documents": documents_count.scalar(),
        "digitized_documents": digitized_count.scalar(),
        "total_users": users_count.scalar(),
        "pending_requests": pending_count.scalar()
    }
