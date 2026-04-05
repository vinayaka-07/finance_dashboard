"""
Financial Record Schemas

Defines schemas for financial record operations.
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime
from models.financial_record import RecordType


class FinancialRecordCreate(BaseModel):
    """Schema for creating a financial record."""
    amount: float = Field(..., gt=0, description="Transaction amount (must be positive)")
    type: RecordType = Field(..., description="Record type (income/expense)")
    category: str = Field(..., min_length=1, max_length=100, description="Transaction category")
    date: datetime = Field(..., description="Transaction date and time")
    notes: Optional[str] = Field(None, max_length=1000, description="Additional notes")
    description: Optional[str] = Field(None, max_length=500, description="Transaction description")

    @field_validator('category')
    def normalize_category(cls, v):
        """Normalize category to lowercase and strip whitespace."""
        return v.strip().lower()


class FinancialRecordUpdate(BaseModel):
    """Schema for updating a financial record."""
    amount: Optional[float] = Field(None, gt=0, description="Transaction amount (must be positive)")
    type: Optional[RecordType] = Field(None, description="Record type (income/expense)")
    category: Optional[str] = Field(None, min_length=1, max_length=100, description="Transaction category")
    date: Optional[datetime] = Field(None, description="Transaction date and time")
    notes: Optional[str] = Field(None, max_length=1000, description="Additional notes")
    description: Optional[str] = Field(None, max_length=500, description="Transaction description")

    @field_validator('category')
    def normalize_category(cls, v):
        """Normalize category to lowercase and strip whitespace."""
        if v is not None:
            return v.strip().lower()
        return v


class FinancialRecordResponse(BaseModel):
    """Schema for financial record response."""
    id: int
    amount: float
    type: RecordType
    category: str
    date: datetime
    notes: Optional[str]
    description: Optional[str]
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True
