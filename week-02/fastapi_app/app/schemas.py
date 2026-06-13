from __future__ import annotations
from datetime import date
from decimal import Decimal
from typing import Optional, List
from pydantic import BaseModel, field_validator
from app.logger import get_logger

logger = get_logger(__name__)


# ─────────────────────────────────────────────
#  Payment schemas
# ─────────────────────────────────────────────
class PaymentOut(BaseModel):
    customerNumber: int
    checkNumber: str
    paymentDate: date
    amount: Decimal

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
#  Order schemas
# ─────────────────────────────────────────────
class OrderOut(BaseModel):
    orderNumber: int
    orderDate: date
    requiredDate: date
    shippedDate: Optional[date] = None
    status: str
    comments: Optional[str] = None
    customerNumber: int

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
#  Customer schemas
# ─────────────────────────────────────────────
class CustomerCreate(BaseModel):
    customerNumber: int
    customerName: str
    contactLastName: str
    contactFirstName: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str] = None
    city: str
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: str
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = None

    @field_validator("customerName")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            logger.warning("Validation error: customerName is empty.")
            raise ValueError("customerName must not be empty.")
        return v


class CustomerUpdate(BaseModel):
    """All fields optional — only send what you want to change."""
    customerName: Optional[str] = None
    contactLastName: Optional[str] = None
    contactFirstName: Optional[str] = None
    phone: Optional[str] = None
    addressLine1: Optional[str] = None
    addressLine2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: Optional[str] = None
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = None


class CustomerOut(BaseModel):
    customerNumber: int
    customerName: str
    contactLastName: str
    contactFirstName: str
    phone: str
    addressLine1: str
    addressLine2: Optional[str] = None
    city: str
    state: Optional[str] = None
    postalCode: Optional[str] = None
    country: str
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = None
    orders: List[OrderOut] = []
    payments: List[PaymentOut] = []

    model_config = {"from_attributes": True}


# ─────────────────────────────────────────────
#  Count / dashboard schema (Task 3)
# ─────────────────────────────────────────────
class TableCountOut(BaseModel):
    count: int


class OverallCountsOut(BaseModel):
    customers: int
    orders: int
    products: int
    employees: int
    offices: int
    payments: int
    orderdetails: int
    productlines: int
