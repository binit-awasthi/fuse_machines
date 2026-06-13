"""
router.py — The Front Desk
Handles HTTP requests, calls crud.py, returns HTTP responses.
Task 3 /overall_counts uses asyncio.gather() for true concurrency.
"""
import asyncio
import time
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db
from app.logger import get_logger

logger = get_logger(__name__)

router = APIRouter()


# ═══════════════════════════════════════════════════════════════════
#  CUSTOMER ENDPOINTS  (Task 2)
# ═══════════════════════════════════════════════════════════════════

@router.get("/customers", response_model=List[schemas.CustomerOut])
def list_customers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.info(f"GET /customers  skip={skip} limit={limit}")
    customers = crud.get_customers(db, skip=skip, limit=limit)
    # Attach related orders and payments
    for c in customers:
        c.orders = crud.get_customer_orders(db, c.customerNumber)
        c.payments = crud.get_customer_payments(db, c.customerNumber)
    logger.info(f"Returning {len(customers)} customers.")
    return customers


@router.get("/customers/{customer_number}", response_model=schemas.CustomerOut)
def get_customer(customer_number: int, db: Session = Depends(get_db)):
    logger.info(f"GET /customers/{customer_number}")
    customer = crud.get_customer(db, customer_number)
    if not customer:
        logger.warning(f"404 — customer {customer_number} not found.")
        raise HTTPException(status_code=404, detail=f"Customer {customer_number} not found.")
    customer.orders = crud.get_customer_orders(db, customer_number)
    customer.payments = crud.get_customer_payments(db, customer_number)
    return customer


@router.post("/customers", response_model=schemas.CustomerOut, status_code=201)
def create_customer(customer: schemas.CustomerCreate, db: Session = Depends(get_db)):
    logger.info(f"POST /customers — creating {customer.customerNumber}")
    return crud.create_customer(db, customer)


@router.put("/customers/{customer_number}", response_model=schemas.CustomerOut)
def update_customer(customer_number: int, data: schemas.CustomerUpdate, db: Session = Depends(get_db)):
    logger.info(f"PUT /customers/{customer_number}")
    updated = crud.update_customer(db, customer_number, data)
    if not updated:
        logger.warning(f"404 — customer {customer_number} not found for update.")
        raise HTTPException(status_code=404, detail=f"Customer {customer_number} not found.")
    return updated


@router.delete("/customers/{customer_number}", response_model=schemas.CustomerOut)
def delete_customer(customer_number: int, db: Session = Depends(get_db)):
    logger.info(f"DELETE /customers/{customer_number}")
    deleted = crud.delete_customer(db, customer_number)
    if not deleted:
        logger.warning(f"404 — customer {customer_number} not found for delete.")
        raise HTTPException(status_code=404, detail=f"Customer {customer_number} not found.")
    return deleted


@router.get("/customers/{customer_number}/orders", response_model=List[schemas.OrderOut])
def get_customer_orders(customer_number: int, db: Session = Depends(get_db)):
    logger.info(f"GET /customers/{customer_number}/orders")
    if not crud.get_customer(db, customer_number):
        raise HTTPException(status_code=404, detail=f"Customer {customer_number} not found.")
    return crud.get_customer_orders(db, customer_number)


@router.get("/customers/{customer_number}/payments", response_model=List[schemas.PaymentOut])
def get_customer_payments(customer_number: int, db: Session = Depends(get_db)):
    logger.info(f"GET /customers/{customer_number}/payments")
    if not crud.get_customer(db, customer_number):
        raise HTTPException(status_code=404, detail=f"Customer {customer_number} not found.")
    return crud.get_customer_payments(db, customer_number)


# ═══════════════════════════════════════════════════════════════════
#  INDIVIDUAL COUNT ENDPOINTS  (Task 3 — Part 1)
# ═══════════════════════════════════════════════════════════════════

@router.get("/customers/count", response_model=schemas.TableCountOut)
def customers_count(db: Session = Depends(get_db)):
    logger.info("GET /customers/count")
    return {"count": crud.get_customers_count(db)}


@router.get("/orders/count", response_model=schemas.TableCountOut)
def orders_count(db: Session = Depends(get_db)):
    logger.info("GET /orders/count")
    return {"count": crud.get_orders_count(db)}


@router.get("/products/count", response_model=schemas.TableCountOut)
def products_count(db: Session = Depends(get_db)):
    logger.info("GET /products/count")
    return {"count": crud.get_products_count(db)}


@router.get("/employees/count", response_model=schemas.TableCountOut)
def employees_count(db: Session = Depends(get_db)):
    logger.info("GET /employees/count")
    return {"count": crud.get_employees_count(db)}


@router.get("/offices/count", response_model=schemas.TableCountOut)
def offices_count(db: Session = Depends(get_db)):
    logger.info("GET /offices/count")
    return {"count": crud.get_offices_count(db)}


@router.get("/payments/count", response_model=schemas.TableCountOut)
def payments_count(db: Session = Depends(get_db)):
    logger.info("GET /payments/count")
    return {"count": crud.get_payments_count(db)}


@router.get("/orderdetails/count", response_model=schemas.TableCountOut)
def orderdetails_count(db: Session = Depends(get_db)):
    logger.info("GET /orderdetails/count")
    return {"count": crud.get_orderdetails_count(db)}


@router.get("/productlines/count", response_model=schemas.TableCountOut)
def productlines_count(db: Session = Depends(get_db)):
    logger.info("GET /productlines/count")
    return {"count": crud.get_productlines_count(db)}


# ═══════════════════════════════════════════════════════════════════
#  AGGREGATED CONCURRENT ENDPOINT  (Task 3 — Part 2)
# ═══════════════════════════════════════════════════════════════════

@router.get("/overall_counts", response_model=schemas.OverallCountsOut)
async def overall_counts(db: Session = Depends(get_db)):
    """
    Fetches row counts for all 8 tables SIMULTANEOUSLY using asyncio.gather().
    This is Factor VIII — Concurrency: non-blocking parallel I/O.
    """
    logger.info("GET /overall_counts — starting all 8 count queries concurrently.")
    start = time.perf_counter()

    # Wrap synchronous SQLAlchemy calls in async-compatible coroutines
    loop = asyncio.get_event_loop()

    def _count(fn):
        return fn(db)

    (
        c_customers,
        c_orders,
        c_products,
        c_employees,
        c_offices,
        c_payments,
        c_orderdetails,
        c_productlines,
    ) = await asyncio.gather(
        loop.run_in_executor(None, _count, crud.get_customers_count),
        loop.run_in_executor(None, _count, crud.get_orders_count),
        loop.run_in_executor(None, _count, crud.get_products_count),
        loop.run_in_executor(None, _count, crud.get_employees_count),
        loop.run_in_executor(None, _count, crud.get_offices_count),
        loop.run_in_executor(None, _count, crud.get_payments_count),
        loop.run_in_executor(None, _count, crud.get_orderdetails_count),
        loop.run_in_executor(None, _count, crud.get_productlines_count),
    )

    elapsed = round(time.perf_counter() - start, 4)
    logger.info(
        f"asyncio.gather() completed in {elapsed}s — "
        f"customers={c_customers}, orders={c_orders}, products={c_products}, "
        f"employees={c_employees}, offices={c_offices}, payments={c_payments}, "
        f"orderdetails={c_orderdetails}, productlines={c_productlines}"
    )

    return {
        "customers": c_customers,
        "orders": c_orders,
        "products": c_products,
        "employees": c_employees,
        "offices": c_offices,
        "payments": c_payments,
        "orderdetails": c_orderdetails,
        "productlines": c_productlines,
    }
