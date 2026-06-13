# Customer API

A professional RESTful API for managing customers built with FastAPI and PostgreSQL.

## Architecture

This project follows a clean layered architecture:

1. **database.py** - Database connection and session management
2. **models.py** - SQLAlchemy ORM models
3. **schemas.py** - Pydantic validation schemas
4. **crud.py** - Database operations (Create, Read, Update, Delete)
5. **router.py** - HTTP endpoints and request handling
6. **logger.py** - Centralized logging configuration

## Setup

### Prerequisites
- Python 3.8+
- PostgreSQL
- Docker (optional, for database)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd customer-api