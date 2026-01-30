from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional, List
from app.models import UserRole, RequestStatus, DocumentType


# ===== User Schemas =====
class UserBase(BaseModel):
    email: EmailStr
    full_name: str


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    role: Optional[UserRole] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    id: int
    role: UserRole
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===== Auth Schemas =====
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    email: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# ===== Fund Schemas =====
class FundBase(BaseModel):
    number: str
    name: str
    description: Optional[str] = None
    start_year: Optional[int] = None
    end_year: Optional[int] = None


class FundCreate(FundBase):
    pass


class FundUpdate(BaseModel):
    number: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None
    start_year: Optional[int] = None
    end_year: Optional[int] = None


class FundResponse(FundBase):
    id: int
    created_at: datetime
    inventories_count: Optional[int] = 0

    class Config:
        from_attributes = True


# ===== Inventory Schemas =====
class InventoryBase(BaseModel):
    number: str
    name: str
    description: Optional[str] = None
    fund_id: int


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(BaseModel):
    number: Optional[str] = None
    name: Optional[str] = None
    description: Optional[str] = None


class InventoryResponse(InventoryBase):
    id: int
    created_at: datetime
    cases_count: Optional[int] = 0

    class Config:
        from_attributes = True


# ===== Case Schemas =====
class CaseBase(BaseModel):
    number: str
    title: str
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    pages_count: Optional[int] = None
    inventory_id: int


class CaseCreate(CaseBase):
    pass


class CaseUpdate(BaseModel):
    number: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    pages_count: Optional[int] = None


class CaseResponse(CaseBase):
    id: int
    created_at: datetime
    documents_count: Optional[int] = 0

    class Config:
        from_attributes = True


# ===== Document Schemas =====
class DocumentBase(BaseModel):
    title: str
    description: Optional[str] = None
    document_type: DocumentType = DocumentType.OTHER
    document_date: Optional[datetime] = None
    page_numbers: Optional[str] = None
    location: Optional[str] = None
    is_digitized: bool = False
    case_id: int


class DocumentCreate(DocumentBase):
    pass


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    document_type: Optional[DocumentType] = None
    document_date: Optional[datetime] = None
    page_numbers: Optional[str] = None
    location: Optional[str] = None
    is_digitized: Optional[bool] = None


class DocumentResponse(DocumentBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    fund_number: Optional[str] = None
    inventory_number: Optional[str] = None
    case_number: Optional[str] = None

    class Config:
        from_attributes = True


class DocumentSearchResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    document_type: DocumentType
    document_date: Optional[datetime] = None
    is_digitized: bool
    fund_name: str
    fund_number: str
    inventory_name: str
    inventory_number: str
    case_title: str
    case_number: str

    class Config:
        from_attributes = True


# ===== Document Request Schemas =====
class DocumentRequestBase(BaseModel):
    document_id: int
    purpose: Optional[str] = None
    visit_date: Optional[datetime] = None


class DocumentRequestCreate(DocumentRequestBase):
    pass


class DocumentRequestUpdate(BaseModel):
    status: Optional[RequestStatus] = None
    admin_comment: Optional[str] = None
    visit_date: Optional[datetime] = None


class DocumentRequestResponse(DocumentRequestBase):
    id: int
    user_id: int
    status: RequestStatus
    admin_comment: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    document_title: Optional[str] = None
    user_name: Optional[str] = None

    class Config:
        from_attributes = True


# ===== Favorite Schemas =====
class FavoriteCreate(BaseModel):
    document_id: int


class FavoriteResponse(BaseModel):
    id: int
    document_id: int
    created_at: datetime
    document: Optional[DocumentResponse] = None

    class Config:
        from_attributes = True


# ===== Statistics Schemas =====
class ArchiveStats(BaseModel):
    total_funds: int
    total_inventories: int
    total_cases: int
    total_documents: int
    digitized_documents: int
    total_users: int
    pending_requests: int
