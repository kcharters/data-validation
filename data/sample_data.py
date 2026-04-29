"""Sample data used by the demo / tests."""

import pandas as pd


def get_sample_employees() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "employee_id": "EMP001",
                "first_name": "Alice",
                "last_name": "Smith",
                "email": "alice@example.com",
                "department": "Engineering",
                "start_date": "2022-03-15",
                "salary": 85000.0,
                "manager_id": "EMP010",
            },
            {
                "employee_id": "EMP002",
                "first_name": "Bob",
                "last_name": "Jones",
                "email": "bob@example.com",
                "department": "Marketing",
                "start_date": "2021-07-01",
                "salary": 72000.0,
                "manager_id": None,
            },
            # --- intentionally invalid rows below ---
            {
                "employee_id": "BAD_ID",          # wrong format
                "first_name": "Carol",
                "last_name": "White",
                "email": "not-an-email",           # invalid email
                "department": "Finance",
                "start_date": "2023-01-10",
                "salary": -5000.0,                 # negative salary
                "manager_id": None,
            },
            {
                "employee_id": "EMP003",
                "first_name": "Dave",
                "last_name": "Brown",
                "email": "dave@example.com",
                "department": "HR",
                "start_date": "2020-09-20",
                "salary": 65000.0,
                "manager_id": "EMP003",            # self-referencing manager
            },
        ]
    )


def get_sample_sales() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "transaction_id": "TXN001",
                "product_sku": "PROD-A",
                "quantity": 10,
                "unit_price": 25.50,
                "discount_pct": 5.0,
                "transaction_date": "2026-04-01",
                "region": "EMEA",
            },
            {
                "transaction_id": "TXN002",
                "product_sku": "PROD-B",
                "quantity": -3,               # invalid – negative quantity
                "unit_price": 100.0,
                "discount_pct": 150.0,        # invalid – > 100%
                "transaction_date": "2026-04-05",
                "region": "APAC",
            },
        ]
    )
