"""
Dashboard Router

Handles dashboard analytics and summary endpoints.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from database import get_db
from schemas.dashboard import DashboardSummary, CategorySummary, TrendData, FinancialSummary
from schemas.financial_record import FinancialRecordResponse
from services.dashboard_service import (
    get_dashboard_summary, get_category_summary, get_monthly_trends, get_totals
)
from middleware.auth import get_current_user, require_analyst_or_above
from models.user import User
from typing import List

dashboard_router = APIRouter(prefix="/dashboard", tags=["Dashboard Analytics"])


@dashboard_router.get("/", response_model=DashboardSummary, summary="Get complete dashboard summary")
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_above)
):
    """
    Get comprehensive dashboard summary with all analytics.
    
    This endpoint is accessible to Analysts and Administrators.
    
    Returns:
    - Total income, expense, and net balance
    - Category-wise breakdown
    - Recent transactions
    - Monthly trends
    - Total record count
    """
    return get_dashboard_summary(db)


@dashboard_router.get("/summary", response_model=FinancialSummary, summary="Get basic financial summary")
def get_financial_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get basic financial summary (totals only).
    
    This endpoint is accessible to all authenticated users.
    
    Returns:
    - Total income
    - Total expense  
    - Net balance
    - Total record count
    """
    return get_totals(db)


@dashboard_router.get("/categories", response_model=List[CategorySummary], summary="Get category breakdown")
def get_category_breakdown(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_above)
):
    """
    Get category-wise financial breakdown.
    
    This endpoint is accessible to Analysts and Administrators.
    
    Returns:
    - Category name
    - Total amount per category
    - Record count per category
    - Record type (income/expense)
    """
    return get_category_summary(db)


@dashboard_router.get("/trends", response_model=List[TrendData], summary="Get financial trends")
def get_financial_trends(
    months: int = Query(12, ge=1, le=24, description="Number of months to analyze"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_analyst_or_above)
):
    """
    Get monthly financial trends.
    
    This endpoint is accessible to Analysts and Administrators.
    
    Returns:
    - Monthly income, expense, and net amounts
    - Trend data for specified number of months
    """
    return get_monthly_trends(db, months)


@dashboard_router.get("/recent", response_model=List[FinancialRecordResponse], summary="Get recent activity")
def get_recent_activity(
    limit: int = Query(10, ge=1, le=50, description="Number of recent transactions"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get recent financial transactions.
    
    This endpoint is accessible to all authenticated users.
    
    Returns:
    - Recent transactions with basic details
    - Ordered by date (most recent first)
    """
    from services.dashboard_service import get_recent_transactions
    return get_recent_transactions(db, limit)
