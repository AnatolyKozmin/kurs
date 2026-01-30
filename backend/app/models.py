from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    ARCHIVIST = "archivist"
    RESEARCHER = "researcher"


class RequestStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    COMPLETED = "completed"


class DocumentType(str, enum.Enum):
    DECREE = "decree"  # Указ
    LETTER = "letter"  # Письмо
    PHOTO = "photo"  # Фотография
    MAP = "map"  # Карта
    REPORT = "report"  # Отчёт
    CONTRACT = "contract"  # Договор
    OTHER = "other"  # Другое


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(20), default=UserRole.RESEARCHER.value)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    requests = relationship("DocumentRequest", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")


class Fund(Base):
    """Фонд - верхний уровень иерархии архива"""
    __tablename__ = "funds"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(50), unique=True, nullable=False)  # Номер фонда
    name = Column(String(500), nullable=False)
    description = Column(Text)
    start_year = Column(Integer)
    end_year = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    inventories = relationship("Inventory", back_populates="fund", cascade="all, delete-orphan")


class Inventory(Base):
    """Опись - второй уровень иерархии"""
    __tablename__ = "inventories"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(50), nullable=False)
    name = Column(String(500), nullable=False)
    description = Column(Text)
    fund_id = Column(Integer, ForeignKey("funds.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    fund = relationship("Fund", back_populates="inventories")
    cases = relationship("Case", back_populates="inventory", cascade="all, delete-orphan")


class Case(Base):
    """Дело - третий уровень иерархии"""
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(50), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    start_date = Column(DateTime(timezone=True))
    end_date = Column(DateTime(timezone=True))
    pages_count = Column(Integer)
    inventory_id = Column(Integer, ForeignKey("inventories.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    inventory = relationship("Inventory", back_populates="cases")
    documents = relationship("Document", back_populates="case", cascade="all, delete-orphan")


class Document(Base):
    """Документ - нижний уровень иерархии"""
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text)
    document_type = Column(String(20), default=DocumentType.OTHER.value)
    document_date = Column(DateTime(timezone=True))
    page_numbers = Column(String(100))  # Номера страниц в деле
    location = Column(String(255))  # Физическое местоположение
    is_digitized = Column(Boolean, default=False)
    case_id = Column(Integer, ForeignKey("cases.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    case = relationship("Case", back_populates="documents")
    requests = relationship("DocumentRequest", back_populates="document")
    favorites = relationship("Favorite", back_populates="document")


class DocumentRequest(Base):
    """Заявка на просмотр документа"""
    __tablename__ = "document_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    status = Column(String(20), default=RequestStatus.PENDING.value)
    purpose = Column(Text)  # Цель запроса
    visit_date = Column(DateTime(timezone=True))  # Желаемая дата посещения
    admin_comment = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="requests")
    document = relationship("Document", back_populates="requests")


class Favorite(Base):
    """Избранные документы пользователя"""
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="favorites")
    document = relationship("Document", back_populates="favorites")
