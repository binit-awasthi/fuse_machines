"""
crud.py — The Kitchen
All database interactions live here. No HTTP logic, no external calls.
"""
from sqlalchemy.orm import Session
from app import models, schemas
from app.logger import get_logger

logger = get_logger(__name__)


# ═══════════════════════════════════════════════════════════════════
#  CUSTOMER CRUD
# ═══════════════════════════════════════════════════════════════════

def get_customers(db: Session, skip: int = 0, limit: int = 100):
    logger.info(f"Fetching customers (skip={skip}, limit={limit})")
    return db.query(models.Customer).offset(skip).limit(limit).all()


def get_customer(db: Session, customer_number: int):
    logger.info(f"Fetching customer: {customer_number}")
    customer = (
        db.query(models.Customer)
        .filter(models.Customer.customerNumber == customer_number)
        .first()
    )
    if not customer:
        logger.warning(f"Customer not found: ID {customer_number}")
    return customer


def create_customer(db: Session, customer: schemas.CustomerCreate):
    logger.info(f"Creating customer: {customer.customerNumber}")
    db_customer = models.Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    logger.info(f"Customer created successfully: {customer.customerNumber}")
    return db_customer


def update_customer(db: Session, customer_number: int, data: schemas.CustomerUpdate):
    logger.info(f"Updating customer: {customer_number}")
    db_customer = get_customer(db, customer_number)
    if not db_customer:
        return None
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)
    db.commit()
    db.refresh(db_customer)
    logger.info(f"Customer updated: {customer_number}")
    return db_customer


def delete_customer(db: Session, customer_number: int):
    logger.info(f"Deleting customer: {customer_number}")
    db_customer = get_customer(db, customer_number)
    if not db_customer:
        return None
    db.delete(db_customer)
    db.commit()
    logger.info(f"Customer deleted: {customer_number}")
    return db_customer


def get_customer_orders(db: Session, customer_number: int):
    logger.info(f"Fetching orders for customer: {customer_number}")
    return (
        db.query(models.Order)
        .filter(models.Order.customerNumber == customer_number)
        .all()
    )


def get_customer_payments(db: Session, customer_number: int):
    logger.info(f"Fetching payments for customer: {customer_number}")
    return (
        db.query(models.Payment)
        .filter(models.Payment.customerNumber == customer_number)
        .all()
    )


# ═══════════════════════════════════════════════════════════════════
#  COUNT FUNCTIONS  (Task 3 — one per table)
# ═══════════════════════════════════════════════════════════════════

def get_customers_count(db: Session) -> int:
    logger.debug("Counting customers table.")
    count = db.query(models.Customer).count()
    logger.info(f"customers count = {count}")
    return count


def get_orders_count(db: Session) -> int:
    logger.debug("Counting orders table.")
    count = db.query(models.Order).count()
    logger.info(f"orders count = {count}")
    return count


def get_products_count(db: Session) -> int:
    logger.debug("Counting products table.")
    count = db.query(models.Product).count()
    logger.info(f"products count = {count}")
    return count


def get_employees_count(db: Session) -> int:
    logger.debug("Counting employees table.")
    count = db.query(models.Employee).count()
    logger.info(f"employees count = {count}")
    return count


def get_offices_count(db: Session) -> int:
    logger.debug("Counting offices table.")
    count = db.query(models.Office).count()
    logger.info(f"offices count = {count}")
    return count


def get_payments_count(db: Session) -> int:
    logger.debug("Counting payments table.")
    count = db.query(models.Payment).count()
    logger.info(f"payments count = {count}")
    return count


def get_orderdetails_count(db: Session) -> int:
    logger.debug("Counting orderdetails table.")
    count = db.query(models.OrderDetail).count()
    logger.info(f"orderdetails count = {count}")
    return count


def get_productlines_count(db: Session) -> int:
    logger.debug("Counting productlines table.")
    count = db.query(models.ProductLine).count()
    logger.info(f"productlines count = {count}")
    return count
