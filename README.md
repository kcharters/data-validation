# Data Validation & Reporting

Python CLI tool that validates CSV/Excel files against strict Pydantic schemas and generates multi-sheet Excel + CSV reports.

## Features
- **Pydantic v2** schemas with field-level and cross-field validators
- Row-by-row validation with detailed error reporting
- Multi-sheet Excel output (Valid Data / Errors / Summary)
- Rich terminal output with coloured summary table
- Ships with Employee and Sales schemas — easy to extend

## Getting Started

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

# Run demo with built-in sample data
python main.py

# Validate your own file
python main.py --file my_employees.csv --type employees
python main.py --file sales_q1.xlsx --type sales
```

Output is written to `output/`.

## Adding a Schema

1. Define a new Pydantic model in `validators/schemas.py`
2. Register it in `SCHEMAS` dict in `main.py`

```python
class InvoiceRecord(BaseModel):
    invoice_id: str
    amount: float
    due_date: date
    ...
```

## Project Structure

```
data-validation/
  main.py               # CLI entry point
  validators/
    schemas.py          # Pydantic schemas
    engine.py           # validation engine
  reports/
    generator.py        # Excel / CSV report writer
  data/
    sample_data.py      # built-in demo data
  output/               # generated reports (git-ignored)
  requirements.txt
```
