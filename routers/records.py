"""
Financial Records Router

Handles financial record CRUD operations with role-based access control.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from database import get_db
from schemas.financial_record import FinancialRecordCreate, FinancialRecordUpdate, FinancialRecordResponse
from services.financial_record_service import (
    create_record, get_records, get_record_by_id, 
    update_record, delete_record, get_categories
)
from middleware.auth import get_current_user, require_analyst_or_above, require_admin
from models.user import User
from models.financial_record import RecordType

records_router = APIRouter(prefix="/records", tags=["Financial Records"])


@records_router.get("/", response_model=List[FinancialRecordResponse], summary="List financial records")
def list_records(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    record_type: Optional[RecordType] = Query(None, description="Filter by record type"),
    category: Optional[str] = Query(None, description="Filter by category"),
    date_from: Optional[datetime] = Query(None, description="Filter by start date"),
    date_to: Optional[datetime] = Query(None, description="Filter by end date"),
    search: Optional[str] = Query(None, description="Search in description, notes, and category"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get financial records with filtering and pagination.
    
    This endpoint is accessible to all authenticated users.
    
    **Filters:**
    - **record_type**: Filter by income/expense
    - **category**: Filter by specific category
    - **date_from**: Start date for date range filter
    - **date_to**: End date for date range filter
    - **search**: Search text in description, notes, and category
    
    **Pagination:**
    - **skip**: Number of records to skip (for pagination)
    - **limit**: Maximum number of records to return
    """
    return get_records(
        db=db,
        skip=skip,
        limit=limit,
        record_type=record_type,
        category=category,
        date_from=date_from,
        date_to=date_to,
        search=search
    )


@records_router.post("/", response_model=FinancialRecordResponse, summary="Create financial record")
def create_financial_record(
    record_data: FinancialRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_above)
):
    """
    Create a new financial record.
    
    This endpoint is accessible to Analysts and Administrators.
    
    - **amount**: Transaction amount (must be positive)
    - **type**: Record type (income/expense)
    - **category**: Transaction category
    - **date**: Transaction date and time
    - **notes**: Additional notes (optional)
    - **description**: Transaction description (optional)
    """
    return create_record(db, record_data, current_user.id)


@records_router.get("/{record_id}", response_model=FinancialRecordResponse, summary="Get financial record")
def get_financial_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get a specific financial record by ID.
    
    This endpoint is accessible to all authenticated users.
    """
    record = get_record_by_id(db, record_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Financial record not found"
        )
    return record


@records_router.patch("/{record_id}", response_model=FinancialRecordResponse, summary="Update financial record")
def update_financial_record(
    record_id: int,
    record_data: FinancialRecordUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_above)
):
    """
    Update a financial record.
    
    This endpoint is accessible to Analysts and Administrators.
    """
    return update_record(db, record_id, record_data, current_user.id)


@records_router.delete("/{record_id}", summary="Delete financial record")
def delete_financial_record(
    record_id: int,
    hard_delete: bool = Query(False, description="Permanently delete the record"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete a financial record.
    
    This endpoint is only accessible to Administrators.
    
    - **hard_delete**: If true, permanently deletes the record. 
                     If false (default), performs soft delete.
    """
    delete_record(db, record_id, hard_delete=hard_delete)
    return {"message": "Financial record deleted successfully"}


@records_router.get("/categories/list", response_model=List[str], summary="Get all categories")
def list_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get all unique categories from financial records.
    
    This endpoint is accessible to all authenticated users.
    """
    return get_categories(db)
