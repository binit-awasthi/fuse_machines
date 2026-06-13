import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
from app.logger import get_logger

load_dotenv()

logger = get_logger(__name__)

# -------------------------------------------------------------------
# Build the DATABASE_URL from .env variables (never hard-code secrets)
# -------------------------------------------------------------------
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "db")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")
POSTGRES_DB = os.getenv("POSTGRES_DB")

DATABASE_URL = (
    f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}"
    f"@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"
)

try:
    engine = create_engine(DATABASE_URL)
    logger.info("Database engine created successfully.")
except Exception as exc:
    logger.error(f"Failed to create database engine: {exc}")
    raise

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Dependency: yields a DB session and guarantees it is closed."""
    db = SessionLocal()
    try:
        logger.debug("Database session opened.")
        yield db
    finally:
        db.close()
        logger.debug("Database session closed.")
