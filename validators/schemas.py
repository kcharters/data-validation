"""Pydantic schemas used to validate each row of incoming data."""

from datetime import date
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator, model_validator

VALID_REGIONS = {"North", "South", "East", "West", "EMEA", "APAC", "AMER"}


class EmployeeRecord(BaseModel):
    """Validates a row from an employee CSV/Excel import."""

    employee_id: str
    first_name: str
    last_name: str
    email: EmailStr
    department: str
    start_date: date
    salary: float
    manager_id: Optional[str] = None

    @field_validator("employee_id")
    @classmethod
    def id_format(cls, v: str) -> str:
        if not v.startswith("EMP") or not v[3:].isdigit():
            raise ValueError("employee_id must be in format EMP####")
        return v

    @field_validator("salary")
    @classmethod
    def salary_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("salary must be a positive number")
        return v

    @model_validator(mode="after")
    def manager_not_self(self) -> "EmployeeRecord":
        if self.manager_id and self.manager_id == self.employee_id:
            raise ValueError("An employee cannot be their own manager")
        return self


class SalesRecord(BaseModel):
    """Validates a row from a sales transaction CSV/Excel import."""

    transaction_id: str
    product_sku: str
    quantity: int
    unit_price: float
    discount_pct: float = 0.0
    transaction_date: date
    region: str

    @field_validator("quantity")
    @classmethod
    def qty_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("quantity must be >= 1")
        return v

    @field_validator("discount_pct")
    @classmethod
    def discount_range(cls, v: float) -> float:
        if not (0.0 <= v <= 100.0):
            raise ValueError("discount_pct must be between 0 and 100")
        return v

    @field_validator("region")
    @classmethod
    def valid_region(cls, v: str) -> str:
        if v not in VALID_REGIONS:
            raise ValueError(f"region must be one of {sorted(VALID_REGIONS)}")
        return v


class ProductRecord(BaseModel):
    """Validates a row from a product inventory CSV/Excel import."""

    sku: str
    name: str
    category: str
    unit_cost: float
    unit_price: float
    stock_qty: int
    reorder_point: int
    supplier_id: str

    @field_validator("sku")
    @classmethod
    def sku_format(cls, v: str) -> str:
        if not v.startswith("SKU-") or len(v) < 6:
            raise ValueError("sku must be in format SKU-XXXX")
        return v

    @field_validator("unit_cost", "unit_price")
    @classmethod
    def price_positive(cls, v: float) -> float:
        if v < 0:
            raise ValueError("price/cost must be >= 0")
        return v

    @field_validator("stock_qty", "reorder_point")
    @classmethod
    def qty_non_negative(cls, v: int) -> int:
        if v < 0:
            raise ValueError("quantity must be >= 0")
        return v

    @model_validator(mode="after")
    def margin_check(self) -> "ProductRecord":
        if self.unit_price > 0 and self.unit_cost > self.unit_price:
            raise ValueError("unit_cost exceeds unit_price (negative margin)")
        return self
