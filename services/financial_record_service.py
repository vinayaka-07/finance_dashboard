"""
Financial Record Service

Handles financial record business logic with filtering and pagination.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from fastapi import HTTPException, status
from typing import List, Optional, Dict, Any
from datetime import datetime
from models.financial_record import FinancialRecord, RecordType
from models.user import User
from schemas.financial_record import FinancialRecordCreate, FinancialRecordUpdate, FinancialRecordResponse


def create_record(db: Session, record_data: FinancialRecordCreate, user_id: int) -> FinancialRecordResponse:
    """
    Create a new financial record.
    
    Args:
        db: Database session
        record_data: Record creation data
        user_id: ID of user creating the record
        
    Returns:
        Created record response
    """
    db_record = FinancialRecord(
        amount=record_data.amount,
        type=record_data.type,
        category=record_data.category,
        date=record_data.date,
        notes=record_data.notes,
        description=record_data.description,
        created_by=user_id
    )
    
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    return FinancialRecordResponse.model_validate(db_record)


def get_records(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    record_type: Optional[RecordType] = None,
    category: Optional[str] = None,
    date_from: Optional[datetime] = None,
    date_to: Optional[datetime] = None,
    search: Optional[str] = None
) -> List[FinancialRecordResponse]:
    """
    Get financial records with filtering and pagination.
    
    Args:
        db: Database session
        skip: Number of records to skip
        limit: Maximum number of records to return
        record_type: Filter by record type
        category: Filter by category
        date_from: Filter by start date
        date_to: Filter by end date
        search: Search in description and notes
        
    Returns:
        List of financial record responses
    """
    # Build query with filters
    query = db.query(FinancialRecord).filter(FinancialRecord.is_deleted == False)
    
    # Apply filters
    if record_type:
        query = query.filter(FinancialRecord.type == record_type)
    
    if category:
        query = query.filter(FinancialRecord.category == category.lower())
    
    if date_from:
        query = query.filter(FinancialRecord.date >= date_from)
    
    if date_to:
        query = query.filter(FinancialRecord.date <= date_to)
    
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                FinancialRecord.description.ilike(search_term),
                FinancialRecord.notes.ilike(search_term),
                FinancialRecord.category.ilike(search_term)
            )
        )
    
    # Order by date (most recent first) and apply pagination
    records = query.order_by(FinancialRecord.date.desc()).offset(skip).limit(limit).all()
    
    return [FinancialRecordResponse.model_validate(record) for record in records]


def get_record_by_id(db: Session, record_id: int) -> Optional[FinancialRecordResponse]:
    """
    Get financial record by ID.
    
    Args:
        db: Database session
        record_id: Record ID
        
    Returns:
        Financial record response or None if not found
    """
    record = db.query(FinancialRecord).filter(
        FinancialRecord.id == record_id,
        FinancialRecord.is_deleted == False
    ).first()
    
    if record:
        return FinancialRecordResponse.model_validate(record)
    return None


def update_record(
    db: Session, 
    record_id: int, 
    record_data: FinancialRecordUpdate,
    user_id: int
) -> FinancialRecordResponse:
    """
    Update a financial record.
    
    Args:
        db: Database session
        record_id: Record ID
        record_data: Update data
        user_id: ID of user updating the record
        
    Returns:
        Updated record response
        
    Raises:
        HTTPException: If record not found
    """
    record = db.query(FinancialRecord).filter(
        FinancialRecord.id == record_id,
        FinancialRecord.is_deleted == False
    ).first()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial record not found"
        )
    
    # Update record fields
    update_data = record_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(record, field, value)
    
    db.commit()
    db.refresh(record)
    
    return FinancialRecordResponse.model_validate(record)


def delete_record(db: Session, record_id: int, hard_delete: bool = False) -> bool:
    """
    Delete a financial record (soft delete by default).
    
    Args:
        db: Database session
        record_id: Record ID
        hard_delete: Whether to permanently delete the record
        
    Returns:
        True if deletion successful
        
    Raises:
        HTTPException: If record not found
    """
    record = db.query(FinancialRecord).filter(FinancialRecord.id == record_id).first()
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial record not found"
        )
    
    if hard_delete:
        # Permanent deletion
        db.delete(record)
    else:
        # Soft delete
        record.is_deleted = True
    
    db.commit()
    return True


def get_categories(db: Session) -> List[str]:
    """
    Get all unique categories from financial records.
    
    Args:
        db: Database session
        
    Returns:
        List of unique category names
    """
    categories = db.query(FinancialRecord.category).filter(
        FinancialRecord.is_deleted == False
    ).distinct().all()
    
    return [cat[0] for cat in categories]
