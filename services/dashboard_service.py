"""
Dashboard Service

Handles dashboard analytics and summary calculations.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from typing import List, Dict, Any
from datetime import datetime, timedelta
from models.financial_record import FinancialRecord, RecordType
from schemas.dashboard import DashboardSummary, CategorySummary, TrendData, RecentActivity


def get_dashboard_summary(db: Session) -> DashboardSummary:
    """
    Get comprehensive dashboard summary with all analytics.
    
    Args:
        db: Database session
        
    Returns:
        Complete dashboard summary
    """
    # Get basic totals
    totals = get_totals(db)
    
    # Get category breakdown
    category_breakdown = get_category_summary(db)
    
    # Get recent transactions
    recent_transactions = get_recent_transactions(db)
    
    # Get monthly trends
    monthly_trends = get_monthly_trends(db)
    
    return DashboardSummary(
        total_income=totals["income"],
        total_expense=totals["expense"],
        net_balance=totals["net"],
        total_records=totals["count"],
        category_breakdown=category_breakdown,
        recent_transactions=recent_transactions,
        monthly_trends=monthly_trends,
        last_updated=datetime.now()
    )


def get_totals(db: Session) -> Dict[str, Any]:
    """
    Get total income, expense, and record count.
    
    Args:
        db: Database session
        
    Returns:
        Dictionary with totals
    """
    # Get income total
    income_result = db.query(func.sum(FinancialRecord.amount)).filter(
        and_(
            FinancialRecord.type == RecordType.INCOME,
            FinancialRecord.is_deleted == False
        )
    ).scalar()
    
    # Get expense total
    expense_result = db.query(func.sum(FinancialRecord.amount)).filter(
        and_(
            FinancialRecord.type == RecordType.EXPENSE,
            FinancialRecord.is_deleted == False
        )
    ).scalar()
    
    # Get record count
    count_result = db.query(func.count(FinancialRecord.id)).filter(
        FinancialRecord.is_deleted == False
    ).scalar()
    
    income = float(income_result) if income_result else 0.0
    expense = float(expense_result) if expense_result else 0.0
    
    return {
        "income": income,
        "expense": expense,
        "net": income - expense,
        "count": count_result or 0
    }


def get_category_summary(db: Session) -> List[CategorySummary]:
    """
    Get category-wise financial summary.
    
    Args:
        db: Database session
        
    Returns:
        List of category summaries
    """
    # Get category totals by record type
    category_totals = (
        db.query(
            FinancialRecord.category,
            FinancialRecord.type,
            func.sum(FinancialRecord.amount).label("total_amount"),
            func.count(FinancialRecord.id).label("record_count")
        )
        .filter(FinancialRecord.is_deleted == False)
        .group_by(FinancialRecord.category, FinancialRecord.type)
        .all()
    )
    
    return [
        CategorySummary(
            category=category,
            total_amount=float(total_amount),
            record_count=record_count,
            type=record_type.value
        )
        for category, record_type, total_amount, record_count in category_totals
    ]


def get_recent_transactions(db: Session, limit: int = 10) -> List[Dict]:
    """
    Get recent financial transactions.
    
    Args:
        db: Database session
        limit: Number of transactions to return
        
    Returns:
        List of recent transactions
    """
    recent_records = (
        db.query(FinancialRecord)
        .filter(FinancialRecord.is_deleted == False)
        .order_by(FinancialRecord.date.desc())
        .limit(limit)
        .all()
    )
    
    return [
        {
            "id": record.id,
            "amount": record.amount,
            "type": record.type.value,
            "category": record.category,
            "date": record.date,
            "description": record.description
        }
        for record in recent_records
    ]


def get_monthly_trends(db: Session, months: int = 12) -> List[TrendData]:
    """
    Get monthly financial trends.
    
    Args:
        db: Database session
        months: Number of months to analyze
        
    Returns:
        List of monthly trend data
    """
    # Calculate start date
    start_date = datetime.now() - timedelta(days=months * 30)
    
    # Get monthly data
    monthly_data = (
        db.query(
            extract('year', FinancialRecord.date).label('year'),
            extract('month', FinancialRecord.date).label('month'),
            FinancialRecord.type,
            func.sum(FinancialRecord.amount).label('total')
        )
        .filter(
            and_(
                FinancialRecord.date >= start_date,
                FinancialRecord.is_deleted == False
            )
        )
        .group_by(
            extract('year', FinancialRecord.date),
            extract('month', FinancialRecord.date),
            FinancialRecord.type
        )
        .all()
    )
    
    # Organize data by month
    monthly_dict = {}
    for year, month, record_type, total in monthly_data:
        period_key = f"{int(year)}-{int(month):02d}"
        if period_key not in monthly_dict:
            monthly_dict[period_key] = {"income": 0.0, "expense": 0.0}
        
        if record_type == RecordType.INCOME:
            monthly_dict[period_key]["income"] = float(total)
        else:
            monthly_dict[period_key]["expense"] = float(total)
    
    # Create trend data
    trends = []
    for period in sorted(monthly_dict.keys())[-months:]:  # Get last N months
        data = monthly_dict[period]
        trends.append(TrendData(
            period=period,
            income=data["income"],
            expense=data["expense"],
            net=data["income"] - data["expense"]
        ))
    
    return trends


def get_weekly_trends(db: Session, weeks: int = 8) -> List[TrendData]:
    """
    Get weekly financial trends.
    
    Args:
        db: Database session
        weeks: Number of weeks to analyze
        
    Returns:
        List of weekly trend data
    """
    # Similar implementation to monthly trends but for weeks
    # This would require more complex date calculations
    # For now, return empty list as it's a bonus feature
    return []
