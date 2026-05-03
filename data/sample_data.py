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
            {
                "employee_id": "EMP004",
                "first_name": "Diana",
                "last_name": "Lee",
                "email": "diana@example.com",
                "department": "Finance",
                "start_date": "2023-09-05",
                "salary": 91000.0,
                "manager_id": "EMP001",
            },
            {
                "employee_id": "EMP005",
                "first_name": "Ethan",
                "last_name": "Park",
                "email": "ethan@example.com",
                "department": "Engineering",
                "start_date": "2020-01-20",
                "salary": 105000.0,
                "manager_id": "EMP001",
            },
            # --- intentionally invalid rows below ---
            {
                "employee_id": "BAD_ID",           # wrong format
                "first_name": "Carol",
                "last_name": "White",
                "email": "not-an-email",            # invalid email
                "department": "Finance",
                "start_date": "2023-01-10",
                "salary": -5000.0,                  # negative salary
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
                "manager_id": "EMP003",             # self-referencing manager
            },
            {
                "employee_id": "EMP006",
                "first_name": "Fiona",
                "last_name": "Chen",
                "email": "fiona_bad_email",          # invalid email
                "department": "Legal",
                "start_date": "2024-02-14",
                "salary": 0.0,                       # zero salary
                "manager_id": "EMP002",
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
                "transaction_id": "TXN003",
                "product_sku": "PROD-C",
                "quantity": 3,
                "unit_price": 49.99,
                "discount_pct": 10.0,
                "transaction_date": "2026-04-10",
                "region": "North",
            },
            {
                "transaction_id": "TXN004",
                "product_sku": "PROD-D",
                "quantity": 1,
                "unit_price": 199.00,
                "discount_pct": 0.0,
                "transaction_date": "2026-04-12",
                "region": "APAC",
            },
            # --- intentionally invalid rows below ---
            {
                "transaction_id": "TXN002",
                "product_sku": "PROD-B",
                "quantity": -3,                 # invalid – negative quantity
                "unit_price": 100.0,
                "discount_pct": 150.0,          # invalid – > 100%
                "transaction_date": "2026-04-05",
                "region": "APAC",
            },
            {
                "transaction_id": "TXN005",
                "product_sku": "PROD-E",
                "quantity": 0,                  # invalid – zero quantity
                "unit_price": 15.00,
                "discount_pct": 5.0,
                "transaction_date": "2026-04-15",
                "region": "UnknownRegion",      # invalid region
            },
        ]
    )


def get_sample_products() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "sku": "SKU-A001",
                "name": "Wireless Mouse",
                "category": "Peripherals",
                "unit_cost": 8.50,
                "unit_price": 24.99,
                "stock_qty": 150,
                "reorder_point": 30,
                "supplier_id": "SUP-01",
            },
            {
                "sku": "SKU-B002",
                "name": "USB-C Hub",
                "category": "Accessories",
                "unit_cost": 12.00,
                "unit_price": 34.99,
                "stock_qty": 80,
                "reorder_point": 20,
                "supplier_id": "SUP-02",
            },
            {
                "sku": "SKU-C003",
                "name": "Mechanical Keyboard",
                "category": "Peripherals",
                "unit_cost": 45.00,
                "unit_price": 99.99,
                "stock_qty": 40,
                "reorder_point": 10,
                "supplier_id": "SUP-01",
            },
            # --- intentionally invalid rows below ---
            {
                "sku": "BADSKU",               # wrong format
                "name": "Standing Desk Mat",
                "category": "Ergonomics",
                "unit_cost": 22.00,
                "unit_price": 19.99,           # cost > price (negative margin)
                "stock_qty": 60,
                "reorder_point": 15,
                "supplier_id": "SUP-03",
            },
            {
                "sku": "SKU-E005",
                "name": "Monitor Arm",
                "category": "Mounts",
                "unit_cost": -5.00,            # negative cost
                "unit_price": 49.99,
                "stock_qty": -10,              # negative stock
                "reorder_point": 5,
                "supplier_id": "SUP-04",
            },
        ]
    )
