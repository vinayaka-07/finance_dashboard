"""
Financial Record Model

Defines financial transactions/entries with support for income and expense tracking.
Includes soft delete functionality for data integrity.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Enum as SAEnum, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base


class RecordType(str, enum.Enum):
    """Financial record types."""
    INCOME = "income"
    EXPENSE = "expense"


class FinancialRecord(Base):
    """
    Financial record model representing income and expense entries.
    
    Attributes:
        id: Primary key
        amount: Monetary amount
        type: Record type (income/expense)
        category: Transaction category (e.g., salary, rent, food)
        date: Transaction date
        notes: Additional notes (optional)
        description: Transaction description (optional)
        is_deleted: Soft delete flag
        created_by: Foreign key to user who created the record
        created_at: Record creation timestamp
        updated_at: Last update timestamp
        deleted_at: Soft delete timestamp
    """
    __tablename__ = "financial_records"

    id = Column(Integer, primary_key=True, index=True)
    amount = Column(Float, nullable=False)
    type = Column(SAEnum(RecordType), nullable=False)
    category = Column(String(100), nullable=False, index=True)
    date = Column(DateTime(timezone=True), nullable=False, index=True)
    notes = Column(Text, nullable=True)
    description = Column(String(500), nullable=True)
    is_deleted = Column(Boolean, default=False, nullable=False)  # Soft delete

    # Foreign keys
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    created_by_user = relationship("User", back_populates="financial_records")

    def __repr__(self):
        return f"<FinancialRecord(amount={self.amount}, type='{self.type.value}', category='{self.category}')>"
