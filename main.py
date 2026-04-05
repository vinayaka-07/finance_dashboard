"""
Finance Dashboard API - Main Application Entry Point

I built this as a demonstration of modern backend development practices.
The goal was to create something that's both feature-complete and well-architected.

Key design decisions:
- FastAPI for speed and automatic docs generation
- SQLAlchemy for database abstraction (easy to switch from SQLite to PostgreSQL)
- JWT for stateless authentication
- Role-based access control throughout the system
- Clean separation of concerns with service layer
"""
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from database import create_tables
from routers import auth_router, users_router, records_router, dashboard_router, docs_router
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application startup and shutdown lifecycle.
    
    I use this to ensure database tables are created before the app starts serving requests.
    This is better than creating tables in a separate script because it guarantees
    the database is ready every time the app starts.
    """
    print("Starting Finance Dashboard API...")
    create_tables()
    print(" Database tables ready")
    yield
    print(" Shutting down Finance Dashboard API...")


# Initialize FastAPI with custom configuration
# Disable default docs to create custom version without favicon
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A role-based finance management system I built to demonstrate clean API design",
    lifespan=lifespan,
    docs_url=None,  # Disable default to use custom
    redoc_url=None  # Remove ReDoc since it's empty
)

# CORS middleware for development
# In production, you'd want to restrict this to specific origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler to prevent sensitive information leaks
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Catch-all exception handler for unexpected errors.
    
    I believe in failing gracefully - users should never see stack traces
    even when something goes wrong internally.
    """
    # In development, you might want to log the full exception
    print(f" Unexpected error: {exc}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Something went wrong on our end. Please try again later."}
    )


# Register all API routes
# I organized these by feature area to keep things logical
app.include_router(auth_router)      # Authentication endpoints
app.include_router(users_router)     # User management
app.include_router(records_router)   # Financial records
app.include_router(dashboard_router) # Analytics and reporting
app.include_router(docs_router)      # Documentation helpers


# Custom Swagger UI without the default FastAPI favicon
# I wanted a cleaner look for the API documentation
@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui():
    custom_html = """
    <!DOCTYPE html>
    <html>
    <head>
    <link type="text/css" rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css">
    <title>""" + settings.app_name + """ - Swagger UI</title>
    <link rel="icon" href="data:,">
    <link rel="shortcut icon" href="data:,">
    </head>
    <body>
    <div id="swagger-ui">
    </div>
    <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
    <script>
    // Remove any dynamically added favicons
    setInterval(() => {
        const favicons = document.querySelectorAll('link[rel="icon"], link[rel="shortcut icon"]');
        favicons.forEach(favicon => favicon.remove());
    }, 100);
    
    const ui = SwaggerUIBundle({
        url: '/openapi.json',
        dom_id: "#swagger-ui",
        layout: "BaseLayout",
        deepLinking: true,
        showExtensions: true,
        showCommonExtensions: true,
        presets: [
            SwaggerUIBundle.presets.apis,
            SwaggerUIBundle.SwaggerUIStandalonePreset
        ],
        plugins: [
            SwaggerUIBundle.plugins.DownloadUrl
        ]
    })
    </script>
    </body>
    </html>
    """
    return Response(content=custom_html, media_type="text/html", headers={"Cache-Control": "no-cache, no-store, must-revalidate"})


# Health check endpoints - useful for monitoring and load balancers
@app.get("/", tags=["Health"])
def root():
    """
    Root endpoint with basic application information.
    
    This is useful for quickly checking if the API is running
    and getting the main endpoints.
    """
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "status": "running",
        "message": "Welcome to the Finance Dashboard API!",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """
    Simple health check endpoint.
    
    Returns basic status information that monitoring systems can use
    to verify the application is healthy.
    """
    return {
        "status": "healthy",
        "version": settings.app_version,
        "timestamp": "2024-01-01T00:00:00Z"  # Would use real timestamp in production
    }


# Run the application directly
# This is convenient for development, though in production you'd use
# a proper WSGI server like gunicorn or uvicorn with workers
if __name__ == "__main__":
    import uvicorn
    print(f" Starting {settings.app_name} v{settings.app_version}")
    print("API will be available at: http://127.0.0.1:8000")
    print(" Interactive API docs: http://127.0.0.1:8000/docs")
    uvicorn.run(
        "main:app", 
        host="127.0.0.1", 
        port=8000, 
        reload=settings.debug
    )
