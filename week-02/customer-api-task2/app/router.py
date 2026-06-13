from fastapi import APIRouter, Depends, HTTPException, Query, Path, status
from sqlalchemy.orm import Session
from typing import List, Optional
from . import crud
from . import schemas
from .database import get_db
from .logger import setup_logger

# Setup logger
logger = setup_logger(__name__)

# Create router
router = APIRouter(
    prefix="/customers",
    tags=["customers"],
    responses={
        404: {"description": "Customer not found"},
        500: {"description": "Internal server error"}
    }
)

# ========== CREATE ==========

@router.post(
    "/",
    response_model=schemas.CustomerOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new customer"
)
def create_customer(
    customer: schemas.CustomerCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new customer with the provided data.
    
    - **customerNumber**: Optional - if not provided, will be auto-generated
    - **customerName**: Required - company name
    - **contactFirstName**: Required - first name of contact person
    - **contactLastName**: Required - last name of contact person
    - Other fields as specified in the schema
    """
    logger.info(f"POST /customers - Creating new customer: {customer.customerName}")
    
    try:
        # Check for duplicate customer number if provided
        if customer.customerNumber:
            existing = crud.get_customer(db, customer.customerNumber)
            if existing:
                logger.warning(f"Customer with ID {customer.customerNumber} already exists")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Customer with number {customer.customerNumber} already exists"
                )
        
        db_customer = crud.create_customer(db=db, customer=customer)
        logger.info(f"Customer created successfully: ID {db_customer.customerNumber}")
        return db_customer
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating customer: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create customer"
        )

# ========== READ (List with Pagination) ==========

@router.get(
    "/",
    response_model=schemas.PaginatedResponse,
    summary="List all customers with pagination"
)
def list_customers(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Number of records to return"),
    country: Optional[str] = Query(None, description="Filter by country"),
    search: Optional[str] = Query(None, description="Search by customer name"),
    db: Session = Depends(get_db)
):
    """
    Retrieve a paginated list of customers.
    
    - **skip**: Number of records to skip (default: 0)
    - **limit**: Maximum records to return (default: 10, max: 100)
    - **country**: Optional filter by country
    - **search**: Optional search term for customer name
    """
    logger.info(f"GET /customers - Listing customers (skip={skip}, limit={limit}, country={country}, search={search})")
    
    try:
        customers, total = crud.get_customers(
            db=db,
            skip=skip,
            limit=limit,
            country=country,
            search=search
        )
        
        # Convert SQLAlchemy models to Pydantic schemas
        customer_list = []
        for c in customers:
            try:
                # Use model_validate with from_attributes=True
                customer_out = schemas.CustomerOut.model_validate(c, from_attributes=True)
                customer_list.append(customer_out)
            except Exception as e:
                logger.error(f"Error validating customer {c.customerNumber}: {str(e)}")
                continue
        
        response = schemas.PaginatedResponse(
            items=customer_list,
            total=total,
            skip=skip,
            limit=limit,
            has_more=(skip + limit) < total
        )
        
        logger.info(f"Returning {len(customer_list)} customers out of {total} total")
        return response
        
    except Exception as e:
        logger.error(f"Error listing customers: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve customers"
        )

# ========== READ (Single Customer) ==========

@router.get(
    "/{customerNumber}",
    response_model=schemas.CustomerOut,
    summary="Get a specific customer by ID"
)
def get_customer(
    customerNumber: int = Path(..., ge=1, description="Customer number"),
    db: Session = Depends(get_db)
):
    """
    Retrieve a specific customer by their customer number.
    
    - **customerNumber**: The unique identifier of the customer
    - Returns customer details including orders and payments
    - Returns 404 if customer not found
    """
    logger.info(f"GET /customers/{customerNumber} - Fetching customer details")
    
    try:
        db_customer = crud.get_customer(db, customer_number=customerNumber)
        
        if db_customer is None:
            logger.warning(f"Customer not found: ID {customerNumber}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with number {customerNumber} not found"
            )
        
        logger.info(f"Customer found: ID {customerNumber}")
        return db_customer
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching customer {customerNumber}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve customer"
        )

# ========== UPDATE ==========

@router.put(
    "/{customerNumber}",
    response_model=schemas.CustomerOut,
    summary="Update a customer"
)
def update_customer(
    customerNumber: int = Path(..., ge=1, description="Customer number to update"),
    customer_update: schemas.CustomerUpdate = None,
    db: Session = Depends(get_db)
):
    """
    Update an existing customer's information.
    
    - **customerNumber**: The customer to update
    - Only provided fields will be updated
    - Returns 404 if customer not found
    """
    logger.info(f"PUT /customers/{customerNumber} - Updating customer")
    
    try:
        if customer_update is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Request body is required"
            )
        
        # Check if customer exists
        existing = crud.get_customer(db, customer_number=customerNumber)
        if not existing:
            logger.warning(f"Customer not found for update: ID {customerNumber}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with number {customerNumber} not found"
            )
        
        db_customer = crud.update_customer(
            db=db,
            customer_number=customerNumber,
            customer_update=customer_update
        )
        
        logger.info(f"Customer updated successfully: ID {customerNumber}")
        return db_customer
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating customer {customerNumber}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update customer"
        )

# ========== DELETE ==========

@router.delete(
    "/{customerNumber}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a customer"
)
def delete_customer(
    customerNumber: int = Path(..., ge=1, description="Customer number to delete"),
    db: Session = Depends(get_db)
):
    """
    Delete a customer from the database.
    
    - **customerNumber**: The customer to delete
    - Returns 404 if customer not found
    - Returns 204 on successful deletion
    """
    logger.info(f"DELETE /customers/{customerNumber} - Deleting customer")
    
    try:
        success = crud.delete_customer(db, customer_number=customerNumber)
        
        if not success:
            logger.warning(f"Customer not found for deletion: ID {customerNumber}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with number {customerNumber} not found"
            )
        
        logger.info(f"Customer deleted successfully: ID {customerNumber}")
        return None
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting customer {customerNumber}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete customer"
        )

# ========== Customer Orders ==========

@router.get(
    "/{customerNumber}/orders",
    response_model=List[schemas.OrderOut],
    summary="Get customer orders"
)
def get_customer_orders(
    customerNumber: int = Path(..., ge=1, description="Customer number"),
    db: Session = Depends(get_db)
):
    """
    Retrieve all orders for a specific customer.
    
    - **customerNumber**: The customer ID
    - Returns list of orders or empty list
    """
    logger.info(f"GET /customers/{customerNumber}/orders - Fetching customer orders")
    
    try:
        # Verify customer exists
        customer = crud.get_customer(db, customer_number=customerNumber)
        if not customer:
            logger.warning(f"Customer not found: ID {customerNumber}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with number {customerNumber} not found"
            )
        
        orders = crud.get_customer_orders(db, customer_number=customerNumber)
        logger.info(f"Found {len(orders)} orders for customer {customerNumber}")
        return orders
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching orders for customer {customerNumber}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve customer orders"
        )

# ========== Customer Payments ==========

@router.get(
    "/{customerNumber}/payments",
    response_model=List[schemas.PaymentOut],
    summary="Get customer payments"
)
def get_customer_payments(
    customerNumber: int = Path(..., ge=1, description="Customer number"),
    db: Session = Depends(get_db)
):
    """
    Retrieve all payments for a specific customer.
    
    - **customerNumber**: The customer ID
    - Returns list of payments or empty list
    """
    logger.info(f"GET /customers/{customerNumber}/payments - Fetching customer payments")
    
    try:
        # Verify customer exists
        customer = crud.get_customer(db, customer_number=customerNumber)
        if not customer:
            logger.warning(f"Customer not found: ID {customerNumber}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Customer with number {customerNumber} not found"
            )
        
        payments = crud.get_customer_payments(db, customer_number=customerNumber)
        logger.info(f"Found {len(payments)} payments for customer {customerNumber}")
        return payments
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching payments for customer {customerNumber}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve customer payments"
        )