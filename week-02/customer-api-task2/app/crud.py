from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func
from typing import Optional, List, Tuple
from . import models
from .schemas import CustomerCreate, CustomerUpdate
from .logger import setup_logger

logger = setup_logger(__name__)

# ========== CREATE Operations ==========

def create_customer(db: Session, customer: CustomerCreate) -> models.Customer:
    """
    Create a new customer in the database.
    
    Args:
        db: Database session
        customer: Customer data for creation
        
    Returns:
        Created customer object
    """
    try:
        # Generate new customer number if not provided
        if customer.customerNumber is None:
            max_id = db.query(func.max(models.Customer.customerNumber)).scalar()
            customer.customerNumber = (max_id or 0) + 1
        
        db_customer = models.Customer(**customer.model_dump())
        db.add(db_customer)
        db.commit()
        db.refresh(db_customer)
        
        logger.info(f"Customer created successfully: ID {db_customer.customerNumber}")
        return db_customer
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to create customer: {str(e)}")
        raise

# ========== READ Operations ==========

def get_customer(db: Session, customer_number: int) -> Optional[models.Customer]:
    """
    Get a specific customer by ID with related data.
    
    Args:
        db: Database session
        customer_number: Customer ID to fetch
        
    Returns:
        Customer object or None if not found
    """
    try:
        customer = (
            db.query(models.Customer)
            .options(
                joinedload(models.Customer.orders),
                joinedload(models.Customer.payments)
            )
            .filter(models.Customer.customerNumber == customer_number)
            .first()
        )
        
        if customer:
            logger.info(f"Customer found: ID {customer_number}")
        else:
            logger.warning(f"Customer not found: ID {customer_number}")
            
        return customer
        
    except Exception as e:
        logger.error(f"Error fetching customer {customer_number}: {str(e)}")
        raise

def get_customers(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    country: Optional[str] = None,
    search: Optional[str] = None
) -> Tuple[List[models.Customer], int]:
    """
    Get paginated list of customers.
    
    Args:
        db: Database session
        skip: Number of records to skip (pagination)
        limit: Maximum number of records to return
        country: Optional country filter
        search: Optional search term for customer name
        
    Returns:
        Tuple of (customers list, total count)
    """
    try:
        query = db.query(models.Customer)
        
        # Apply filters
        if country:
            query = query.filter(models.Customer.country == country)
            logger.debug(f"Filtering customers by country: {country}")
            
        if search:
            search_term = f"%{search}%"
            query = query.filter(models.Customer.customerName.ilike(search_term))
            logger.debug(f"Searching customers with term: {search}")
        
        # Get total count before pagination
        total = query.count()
        
        # Apply pagination
        customers = (
            query
            .order_by(models.Customer.customerNumber)
            .offset(skip)
            .limit(limit)
            .all()
        )
        
        logger.info(f"Retrieved {len(customers)} customers (total: {total}, skip: {skip}, limit: {limit})")
        return customers, total
        
    except Exception as e:
        logger.error(f"Error fetching customers: {str(e)}")
        raise

def get_customer_by_name(db: Session, customer_name: str) -> Optional[models.Customer]:
    """
    Get customer by exact name.
    
    Args:
        db: Database session
        customer_name: Exact customer name to search
        
    Returns:
        Customer object or None if not found
    """
    try:
        customer = (
            db.query(models.Customer)
            .filter(models.Customer.customerName == customer_name)
            .first()
        )
        
        if customer:
            logger.info(f"Customer found by name: {customer_name}")
        else:
            logger.warning(f"Customer not found by name: {customer_name}")
            
        return customer
        
    except Exception as e:
        logger.error(f"Error searching customer by name: {str(e)}")
        raise

# ========== UPDATE Operations ==========

def update_customer(
    db: Session,
    customer_number: int,
    customer_update: CustomerUpdate
) -> Optional[models.Customer]:
    """
    Update an existing customer.
    
    Args:
        db: Database session
        customer_number: Customer ID to update
        customer_update: Updated customer data
        
    Returns:
        Updated customer object or None if not found
    """
    try:
        db_customer = (
            db.query(models.Customer)
            .filter(models.Customer.customerNumber == customer_number)
            .first()
        )
        
        if not db_customer:
            logger.warning(f"Customer not found for update: ID {customer_number}")
            return None
        
        # Update only provided fields
        update_data = customer_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_customer, field, value)
        
        db.commit()
        db.refresh(db_customer)
        
        logger.info(f"Customer updated successfully: ID {customer_number}")
        return db_customer
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to update customer {customer_number}: {str(e)}")
        raise

# ========== DELETE Operations ==========

def delete_customer(db: Session, customer_number: int) -> bool:
    """
    Delete a customer and all related records from the database.
    
    This function handles the deletion of:
    - Payment records
    - Order detail records
    - Order records
    - Customer record
    
    Args:
        db: Database session
        customer_number: Customer ID to delete
        
    Returns:
        True if deleted, False if not found
    """
    try:
        # First check if customer exists
        db_customer = (
            db.query(models.Customer)
            .filter(models.Customer.customerNumber == customer_number)
            .first()
        )
        
        if not db_customer:
            logger.warning(f"Customer not found for deletion: ID {customer_number}")
            return False
        
        # Get related orders for this customer
        orders = (
            db.query(models.Order)
            .filter(models.Order.customerNumber == customer_number)
            .all()
        )
        
        # Delete order details for each order
        for order in orders:
            db.query(models.OrderDetail).filter(
                models.OrderDetail.orderNumber == order.orderNumber
            ).delete()
            logger.debug(f"Deleted order details for order {order.orderNumber}")
        
        # Delete orders
        db.query(models.Order).filter(
            models.Order.customerNumber == customer_number
        ).delete()
        logger.debug(f"Deleted orders for customer {customer_number}")
        
        # Delete payments
        db.query(models.Payment).filter(
            models.Payment.customerNumber == customer_number
        ).delete()
        logger.debug(f"Deleted payments for customer {customer_number}")
        
        # Finally delete the customer
        db.delete(db_customer)
        
        # Commit all changes
        db.commit()
        
        logger.info(f"Customer and all related records deleted successfully: ID {customer_number}")
        return True
        
    except Exception as e:
        db.rollback()
        logger.error(f"Failed to delete customer {customer_number}: {str(e)}")
        raise

# ========== Bulk Delete ==========

def delete_customers_bulk(db: Session, customer_numbers: List[int]) -> Tuple[int, List[int]]:
    """
    Delete multiple customers and their related records.
    
    Args:
        db: Database session
        customer_numbers: List of customer IDs to delete
        
    Returns:
        Tuple of (number of deleted customers, list of not found IDs)
    """
    deleted_count = 0
    not_found = []
    
    for customer_number in customer_numbers:
        try:
            success = delete_customer(db, customer_number)
            if success:
                deleted_count += 1
            else:
                not_found.append(customer_number)
        except Exception as e:
            logger.error(f"Error deleting customer {customer_number} in bulk operation: {str(e)}")
            not_found.append(customer_number)
    
    logger.info(f"Bulk delete completed: {deleted_count} deleted, {len(not_found)} not found")
    return deleted_count, not_found

# ========== Customer Orders ==========

def get_customer_orders(db: Session, customer_number: int) -> List[models.Order]:
    """
    Get all orders for a specific customer.
    
    Args:
        db: Database session
        customer_number: Customer ID
        
    Returns:
        List of orders
    """
    try:
        orders = (
            db.query(models.Order)
            .filter(models.Order.customerNumber == customer_number)
            .order_by(models.Order.orderDate.desc())
            .all()
        )
        
        logger.info(f"Retrieved {len(orders)} orders for customer {customer_number}")
        return orders
        
    except Exception as e:
        logger.error(f"Error fetching orders for customer {customer_number}: {str(e)}")
        raise

# ========== Customer Payments ==========

def get_customer_payments(db: Session, customer_number: int) -> List[models.Payment]:
    """
    Get all payments for a specific customer.
    
    Args:
        db: Database session
        customer_number: Customer ID
        
    Returns:
        List of payments
    """
    try:
        payments = (
            db.query(models.Payment)
            .filter(models.Payment.customerNumber == customer_number)
            .order_by(models.Payment.paymentDate.desc())
            .all()
        )
        
        logger.info(f"Retrieved {len(payments)} payments for customer {customer_number}")
        return payments
        
    except Exception as e:
        logger.error(f"Error fetching payments for customer {customer_number}: {str(e)}")
        raise