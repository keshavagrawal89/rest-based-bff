from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.routers import employees, employers
from app.middleware.cache import CacheMiddleware
from app.middleware.error_handler import ErrorHandlerMiddleware
from app.core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="BFF Service - REST Patterns Demo",
    version="1.0.0",
    description="Backend for Frontend demonstrating smart REST patterns",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(ErrorHandlerMiddleware)
app.add_middleware(CacheMiddleware)


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting BFF Service")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down BFF Service")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "bff-service"}


# Include routers
app.include_router(
    employees.router,
    prefix="/bff/employees",
    tags=["Employee BFF"]
)

app.include_router(
    employers.router,
    prefix="/bff/employers",
    tags=["Employer BFF"]
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler with consistent error format."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "data": None,
            "errors": [
                {
                    "code": "INTERNAL_ERROR",
                    "message": "An internal error occurred",
                    "path": str(request.url.path)
                }
            ]
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )