from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Optional, List
from datetime import date
from decimal import Decimal
from .logger import setup_logger

logger = setup_logger(__name__)

# ========== Customer Schemas ==========

class CustomerBase(BaseModel):
    """Base schema for customer data"""
    customerName: str = Field(..., max_length=50)
    contactLastName: str = Field(..., max_length=50)
    contactFirstName: str = Field(..., max_length=50)
    phone: str = Field(..., max_length=50)
    addressLine1: str = Field(..., max_length=50)
    addressLine2: Optional[str] = Field(None, max_length=50)
    city: str = Field(..., max_length=50)
    state: Optional[str] = Field(None, max_length=50)
    postalCode: Optional[str] = Field(None, max_length=15)
    country: str = Field(..., max_length=50)
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = Field(None, max_digits=10, decimal_places=2)
    
    @field_validator('customerName', 'contactLastName', 'contactFirstName')
    @classmethod
    def validate_names(cls, v: str) -> str:
        """Validate that names are not empty strings"""
        if not v or not v.strip():
            logger.warning(f"Validation error: empty name field")
            raise ValueError('Name field cannot be empty')
        return v.strip()
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """Basic phone validation"""
        if not v or len(v.strip()) < 5:
            logger.warning(f"Validation error: invalid phone format - {v}")
            raise ValueError('Phone number must be at least 5 characters')
        return v.strip()


class CustomerCreate(CustomerBase):
    """Schema for creating a new customer - ID is optional"""
    customerNumber: Optional[int] = None
    
    @field_validator('customerNumber')
    @classmethod
    def validate_customer_number(cls, v: Optional[int]) -> Optional[int]:
        """Validate customer number if provided"""
        if v is not None and v <= 0:
            logger.warning(f"Validation error: invalid customer number - {v}")
            raise ValueError('Customer number must be positive')
        return v


class CustomerUpdate(BaseModel):
    """Schema for updating a customer - all fields optional"""
    customerName: Optional[str] = Field(None, max_length=50)
    contactLastName: Optional[str] = Field(None, max_length=50)
    contactFirstName: Optional[str] = Field(None, max_length=50)
    phone: Optional[str] = Field(None, max_length=50)
    addressLine1: Optional[str] = Field(None, max_length=50)
    addressLine2: Optional[str] = Field(None, max_length=50)
    city: Optional[str] = Field(None, max_length=50)
    state: Optional[str] = Field(None, max_length=50)
    postalCode: Optional[str] = Field(None, max_length=15)
    country: Optional[str] = Field(None, max_length=50)
    salesRepEmployeeNumber: Optional[int] = None
    creditLimit: Optional[Decimal] = Field(None, max_digits=10, decimal_places=2)
    
    @model_validator(mode='after')
    def validate_at_least_one_field(self):
        """Ensure at least one field is provided for update"""
        # Check if all fields are None
        all_none = all(
            getattr(self, field) is None 
            for field in self.model_fields
        )
        if all_none:
            logger.warning("Validation error: no fields provided for update")
            raise ValueError('At least one field must be provided for update')
        return self
    
    @field_validator('customerName', 'contactLastName', 'contactFirstName')
    @classmethod
    def validate_names(cls, v: Optional[str]) -> Optional[str]:
        """Validate that names are not empty strings if provided"""
        if v is not None and (not v or not v.strip()):
            logger.warning(f"Validation error: empty name field")
            raise ValueError('Name field cannot be empty')
        return v.strip() if v else v
    
    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: Optional[str]) -> Optional[str]:
        """Basic phone validation if provided"""
        if v is not None and len(v.strip()) < 5:
            logger.warning(f"Validation error: invalid phone format - {v}")
            raise ValueError('Phone number must be at least 5 characters')
        return v.strip() if v else v
    
    @field_validator('creditLimit')
    @classmethod
    def validate_credit_limit(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Validate credit limit if provided"""
        if v is not None and v < 0:
            logger.warning(f"Validation error: negative credit limit - {v}")
            raise ValueError('Credit limit cannot be negative')
        return v


class CustomerOut(CustomerBase):
    """Schema for customer output - includes ID and relationships"""
    customerNumber: int
    orders: Optional[List['OrderOut']] = []
    payments: Optional[List['PaymentOut']] = []
    
    class Config:
        from_attributes = True


# ========== Payment Schemas ==========

class PaymentBase(BaseModel):
    """Base schema for payment data"""
    checkNumber: str = Field(..., max_length=50)
    paymentDate: date
    amount: Decimal = Field(..., max_digits=10, decimal_places=2)
    
    @field_validator('amount')
    @classmethod
    def validate_amount(cls, v: Decimal) -> Decimal:
        """Validate payment amount is positive"""
        if v <= 0:
            logger.warning(f"Validation error: non-positive payment amount - {v}")
            raise ValueError('Payment amount must be positive')
        return v


class PaymentOut(PaymentBase):
    """Schema for payment output"""
    customerNumber: int
    
    class Config:
        from_attributes = True


# ========== Order Schemas ==========

class OrderBase(BaseModel):
    """Base schema for order data"""
    orderDate: date
    requiredDate: date
    shippedDate: Optional[date] = None
    status: str = Field(..., max_length=15)
    comments: Optional[str] = None
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v: str) -> str:
        """Validate order status"""
        valid_statuses = ['Shipped', 'Cancelled', 'Resolved', 'Disputed', 'In Process', 'On Hold']
        if v not in valid_statuses:
            logger.warning(f"Validation error: invalid order status - {v}")
            raise ValueError(f'Status must be one of: {valid_statuses}')
        return v


class OrderOut(OrderBase):
    """Schema for order output"""
    orderNumber: int
    customerNumber: int
    
    class Config:
        from_attributes = True


# ========== Pagination Schema ==========

class PaginatedResponse(BaseModel):
    """Schema for paginated responses"""
    items: List
    total: int
    skip: int
    limit: int
    has_more: bool
    
    class Config:
        from_attributes = True


# Update forward references
CustomerOut.model_rebuild()