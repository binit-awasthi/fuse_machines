from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from .router import router as customer_router
from .database import engine, Base, check_db_connection
from .logger import setup_logger
import time

# Setup logger
logger = setup_logger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)
logger.info("Database tables created/verified")

# Create FastAPI app
app = FastAPI(
    title="Customer API",
    description="""
    A professional Customer Management API built with FastAPI.
    
    ## Features
    - **CRUD Operations**: Complete Create, Read, Update, Delete functionality
    - **Pagination**: Efficient data retrieval with skip/limit
    - **Filtering**: Search customers by country or name
    - **Relationships**: View customer orders and payments
    - **Validation**: Automatic request/response validation
    - **Logging**: Comprehensive activity tracking
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all incoming requests and their processing time"""
    start_time = time.time()
    logger.info(f"Request: {request.method} {request.url.path}")
    
    response = await call_next(request)
    
    process_time = time.time() - start_time
    logger.info(f"Response: {response.status_code} - Processed in {process_time:.3f}s")
    
    return response

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Handle unexpected errors"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "An unexpected error occurred"}
    )

# Include routers
app.include_router(customer_router)
logger.info("Routers registered")

# Health check endpoint
@app.get("/", tags=["health"])
async def root():
    """Root endpoint for API health check"""
    return {
        "message": "Customer API is running",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }

@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint with database status"""
    db_status = check_db_connection()
    health_status = {
        "status": "healthy" if db_status else "unhealthy",
        "database": "connected" if db_status else "disconnected",
        "api": "running"
    }
    logger.info(f"Health check: {health_status}")
    return health_status

# Startup event
@app.on_event("startup")
async def startup_event():
    """Execute on application startup"""
    logger.info("=== Customer API Starting ===")
    logger.info("API documentation available at http://localhost:8000/docs")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Execute on application shutdown"""
    logger.info("=== Customer API Shutting Down ===")