"""
Dashboard Schemas

Defines schemas for dashboard analytics and summary data.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


class CategorySummary(BaseModel):
    """Schema for category-wise financial summary."""
    category: str = Field(..., description="Category name")
    total_amount: float = Field(..., description="Total amount for this category")
    record_count: int = Field(..., description="Number of records in this category")
    type: str = Field(..., description="Record type (income/expense)")


class TrendData(BaseModel):
    """Schema for trend analysis data."""
    period: str = Field(..., description="Time period (e.g., '2024-01', 'Week 1')")
    income: float = Field(..., description="Total income for period")
    expense: float = Field(..., description="Total expense for period")
    net: float = Field(..., description="Net amount (income - expense)")


class DashboardSummary(BaseModel):
    """Schema for comprehensive dashboard summary."""
    total_income: float = Field(..., description="Total income amount")
    total_expense: float = Field(..., description="Total expense amount")
    net_balance: float = Field(..., description="Net balance (income - expense)")
    total_records: int = Field(..., description="Total number of records")
    category_breakdown: List[CategorySummary] = Field(..., description="Category-wise breakdown")
    recent_transactions: List[Dict] = Field(..., description="Recent transactions")
    monthly_trends: List[TrendData] = Field(..., description="Monthly trend data")
    last_updated: datetime = Field(..., description="Last update timestamp")


class FinancialSummary(BaseModel):
    """Schema for basic financial summary."""
    total_income: float = Field(..., description="Total income amount")
    total_expense: float = Field(..., description="Total expense amount")
    net_balance: float = Field(..., description="Net balance (income - expense)")
    total_records: int = Field(..., description="Total number of records")


class RecentActivity(BaseModel):
    """Schema for recent activity display."""
    id: int
    amount: float
    type: str
    category: str
    date: datetime
    description: Optional[str]

    class Config:
        from_attributes = True
