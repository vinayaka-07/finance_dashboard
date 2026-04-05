"""
Role-Based Documentation Router

Provides dynamic API documentation based on user roles.
"""
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from database import get_db
from middleware.auth import get_current_user
from models.user import User, UserRole
from utils.docs import get_role_description


docs_router = APIRouter()
security = HTTPBearer(auto_error=False)


@docs_router.get("/docs/role-based", response_class=HTMLResponse)
def get_role_based_docs(
    request: Request,
    credentials: dict = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Get role-based API documentation.
    Shows only endpoints the current user can access.
    """
    try:
        # Check if credentials are provided
        if not credentials:
            raise Exception("No credentials")
            
        # Get current user using the same auth as other endpoints
        current_user = get_current_user(credentials=credentials, db=db)
        
        # Get role description
        role_description = get_role_description(current_user.role)
        
        # Generate available endpoints based on role
        endpoints = get_role_endpoints(current_user.role)
        
        # Create custom HTML with role-based documentation
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Finance Dashboard API - {current_user.role.value.upper()} Access</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .role-header {{ background: #f0f8ff; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
                .endpoint-list {{ margin: 20px 0; }}
                .endpoint {{ background: #f9f9f9; padding: 15px; margin: 10px 0; border-left: 4px solid #007bff; }}
                .method {{ background: #007bff; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px; margin-right: 10px; }}
                .path {{ font-weight: bold; color: #333; }}
                .description {{ color: #666; margin: 5px 0; }}
                .login-prompt {{ background: #fff3cd; padding: 15px; border-radius: 5px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="role-header">
                <h1>🔐 Finance Dashboard API</h1>
                <h2>{current_user.role.value.upper()} Role Access</h2>
                <p><strong>User:</strong> {current_user.username} ({current_user.email})</p>
            </div>
            
            <div class="role-description">
                {role_description}
            </div>
            
            <div class="endpoint-list">
                <h3>📚 Available API Endpoints</h3>
                {generate_endpoint_html(endpoints)}
            </div>
            
            <div class="login-prompt">
                <h3>🔄 Switch Role</h3>
                <p>To see different endpoint access levels, logout and login with a different role:</p>
                <ul>
                    <li><strong>Admin:</strong> admin / Admin123!</li>
                    <li><strong>Analyst:</strong> analyst / Analyst123!</li>
                    <li><strong>Viewer:</strong> viewer / Viewer123!</li>
                </ul>
                <p><a href="/docs">View Interactive API Documentation</a></p>
            </div>
        </body>
        </html>
        """
        
        return HTMLResponse(content=html_content)
        
    except:
        # User not authenticated - show login prompt
        login_prompt = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Finance Dashboard API - Please Login</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .login-prompt {{ background: #f8d7da; padding: 20px; border-radius: 8px; text-align: center; }}
            </style>
        </head>
        <body>
            <div class="login-prompt">
                <h1>🔐 Authentication Required</h1>
                <p>Please login to see your role-based API documentation.</p>
                <p>Use the <a href="/docs">Interactive API Documentation</a> to login first.</p>
                <p><a href="/docs">Click here to login</a></p>
            </div>
        </body>
        </html>
        """
        return HTMLResponse(content=login_prompt)


@docs_router.get("/docs/standard", response_class=HTMLResponse)
def get_standard_docs():
    """
    Get standard API documentation (all endpoints).
    """
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Finance Dashboard API - Standard Documentation</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; text-align: center; }}
            .redirect {{ background: #d4edda; padding: 20px; border-radius: 8px; }}
        </style>
        </head>
        <body>
            <div class="redirect">
                <h1>📚 Finance Dashboard API</h1>
                <h2>Standard Documentation</h2>
                <p>Redirecting to interactive API documentation...</p>
                <meta http-equiv="refresh" content="2; url=/docs">
                <p>If not redirected, <a href="/docs">click here</a>.</p>
            </div>
        </body>
    </html>
    """


def get_role_endpoints(user_role: UserRole) -> dict:
    """Get available endpoints based on user role."""
    
    endpoints = {
        UserRole.VIEWER: [
            {"path": "/auth/login", "methods": ["POST"], "description": "User authentication"},
            {"path": "/users/me", "methods": ["GET"], "description": "Get current user information"},
            {"path": "/records/", "methods": ["GET"], "description": "List financial records (filtered)"},
            {"path": "/records/{id}", "methods": ["GET"], "description": "Get specific financial record"},
            {"path": "/records/categories/list", "methods": ["GET"], "description": "Get all categories"},
            {"path": "/dashboard/summary", "methods": ["GET"], "description": "Get basic financial summary"},
            {"path": "/dashboard/recent", "methods": ["GET"], "description": "Get recent activity"},
            {"path": "/", "methods": ["GET"], "description": "API root information"},
            {"path": "/health", "methods": ["GET"], "description": "Health check"}
        ],
        UserRole.ANALYST: [
            {"path": "/auth/login", "methods": ["POST"], "description": "User authentication"},
            {"path": "/users/me", "methods": ["GET"], "description": "Get current user information"},
            {"path": "/records/", "methods": ["GET", "POST"], "description": "List financial records (filtered)"},
            {"path": "/records/{id}", "methods": ["GET", "PATCH"], "description": "Get specific financial record"},
            {"path": "/records/categories/list", "methods": ["GET"], "description": "Get all categories"},
            {"path": "/dashboard/summary", "methods": ["GET"], "description": "Get basic financial summary"},
            {"path": "/dashboard/recent", "methods": ["GET"], "description": "Get recent activity"},
            {"path": "/dashboard/", "methods": ["GET"], "description": "Complete dashboard summary"},
            {"path": "/dashboard/categories", "methods": ["GET"], "description": "Category breakdown"},
            {"path": "/dashboard/trends", "methods": ["GET"], "description": "Financial trends"},
            {"path": "/", "methods": ["GET"], "description": "API root information"},
            {"path": "/health", "methods": ["GET"], "description": "Health check"}
        ],
        UserRole.ADMIN: [
            {"path": "/auth/login", "methods": ["POST"], "description": "User authentication"},
            {"path": "/users/", "methods": ["GET", "POST"], "description": "User management"},
            {"path": "/users/me", "methods": ["GET"], "description": "Get current user information"},
            {"path": "/users/{id}", "methods": ["GET", "PATCH"], "description": "User details and updates"},
            {"path": "/records/", "methods": ["GET", "POST"], "description": "List financial records (filtered)"},
            {"path": "/records/{id}", "methods": ["GET", "PATCH", "DELETE"], "description": "Get specific financial record"},
            {"path": "/records/categories/list", "methods": ["GET"], "description": "Get all categories"},
            {"path": "/dashboard/summary", "methods": ["GET"], "description": "Get basic financial summary"},
            {"path": "/dashboard/recent", "methods": ["GET"], "description": "Get recent activity"},
            {"path": "/dashboard/", "methods": ["GET"], "description": "Complete dashboard summary"},
            {"path": "/dashboard/categories", "methods": ["GET"], "description": "Category breakdown"},
            {"path": "/dashboard/trends", "methods": ["GET"], "description": "Financial trends"},
            {"path": "/", "methods": ["GET"], "description": "API root information"},
            {"path": "/health", "methods": ["GET"], "description": "Health check"}
        ]
    }
    
    return endpoints.get(user_role, [])


def generate_endpoint_html(endpoints: list) -> str:
    """Generate HTML for available endpoints."""
    html = ""
    
    for endpoint in endpoints:
        methods_html = ""
        for method in endpoint["methods"]:
            methods_html += f'<span class="method">{method.upper()}</span>'
        
        html += f"""
        <div class="endpoint">
            <div class="path">{endpoint["path"]}</div>
            <div class="description">
                {methods_html} {endpoint["description"]}
            </div>
        </div>
        """
    
    return html
