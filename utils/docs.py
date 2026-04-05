"""
Dynamic Role-Based API Documentation

Generates different API documentation based on user roles.
"""
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from models.user import UserRole
from typing import Dict, List


def get_role_based_openapi_schema(app: FastAPI, user_role: UserRole) -> Dict:
    """
    Generate OpenAPI schema based on user role.
    Shows only endpoints the user is authorized to access.
    """
    
    # Define which endpoints each role can access
    role_endpoints = {
        UserRole.VIEWER: [
            "/auth/login",
            "/users/me",
            "/records/",
            "/records/{record_id}",
            "/records/categories/list",
            "/dashboard/summary",
            "/dashboard/recent",
            "/",
            "/health"
        ],
        UserRole.ANALYST: role_endpoints[UserRole.VIEWER] + [
            "/records/",
            "/records/{record_id}",
            "/dashboard/",
            "/dashboard/categories",
            "/dashboard/trends"
        ],
        UserRole.ADMIN: [
            # Admin can access all endpoints
        ]
    }
    
    # Get all paths from the app
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=f"Finance Dashboard API - {user_role.value.upper()} Role Access",
        routes=app.routes
    )
    
    # Filter paths based on role
    if user_role != UserRole.ADMIN:
        allowed_paths = role_endpoints.get(user_role, [])
        filtered_paths = {
            path: path_info 
            for path, path_info in openapi_schema.get("paths", {}).items()
            if any(path.startswith(allowed_path) for allowed_path in allowed_paths)
        }
        openapi_schema["paths"] = filtered_paths
    
    return openapi_schema


def get_role_description(user_role: UserRole) -> str:
    """Get description for the user's role access level."""
    
    descriptions = {
        UserRole.VIEWER: """
## VIEWER ROLE ACCESS
        
You have **read-only** access to the finance dashboard.

### ✅ What You Can Do:
- **View Financial Records** - Browse and filter all financial data
- **Basic Analytics** - See total income, expenses, and net balance
- **Recent Activity** - View latest transactions
- **Search & Filter** - Find records by category, date, or type

### ❌ What You Cannot Do:
- Create, update, or delete records
- Access detailed analytics and trends
- Manage other users

### 📊 Available Endpoints:
- Authentication & basic record viewing
        """,
        
        UserRole.ANALYST: """
## ANALYST ROLE ACCESS
        
You have **enhanced** access to the finance dashboard.

### ✅ What You Can Do:
- **All Viewer permissions** above
- **Create Records** - Add new financial transactions
- **Update Records** - Modify existing transactions
- **Full Analytics** - Access detailed insights and trends
- **Category Analysis** - Breakdown by spending categories
- **Trend Analysis** - Monthly financial patterns

### ❌ What You Cannot Do:
- Delete records permanently
- Manage other users

### 📊 Available Endpoints:
- All viewer endpoints + record management + full analytics
        """,
        
        UserRole.ADMIN: """
## ADMIN ROLE ACCESS
        
You have **full** access to the finance dashboard.

### ✅ What You Can Do:
- **All Analyst permissions** above
- **Delete Records** - Permanent deletion capability
- **User Management** - Create, update, deactivate users
- **System Control** - Full administrative access

### 📊 Available Endpoints:
- Complete API access - all endpoints available
        """
    }
    
    return descriptions.get(user_role, "Role access information not available.")
