"""
Data Validation & Reporting – entry point.

Usage:
    python main.py                      # runs demo with sample data
    python main.py --file data.csv      # validate a real CSV file
    python main.py --type sales         # use sales schema (default: employees)
"""

import argparse
import sys
from pathlib import Path

import pandas as pd
from rich.console import Console
from rich.table import Table

from validators.schemas import EmployeeRecord, SalesRecord
from validators.engine import validate_dataframe
from reports.generator import save_excel_report, save_csv_report
from data.sample_data import get_sample_employees, get_sample_sales

console = Console()

SCHEMAS = {
    "employees": EmployeeRecord,
    "sales": SalesRecord,
}

OUTPUT_DIR = Path("output")


def print_summary(result, output_path: Path | None = None) -> None:
    table = Table(title="Validation Summary", show_header=True, header_style="bold cyan")
    table.add_column("Metric", style="bold")
    table.add_column("Value", justify="right")

    table.add_row("Total Rows", str(result.total_rows))
    table.add_row("Valid Rows", f"[green]{result.valid_rows}[/green]")
    table.add_row("Invalid Rows", f"[red]{result.invalid_rows}[/red]")
    table.add_row("Pass Rate", f"{result.pass_rate:.1f}%")
    if output_path:
        table.add_row("Report Saved", str(output_path))

    console.print(table)

    if result.errors:
        console.print("\n[bold red]Validation Errors:[/bold red]")
        err_table = Table(show_header=True, header_style="bold red")
        err_table.add_column("Row")
        err_table.add_column("Field")
        err_table.add_column("Issue")

        for e in result.errors[:20]:  # cap display at 20
            err_table.add_row(str(e["row"]), e["field"], e["message"])

        console.print(err_table)
        if len(result.errors) > 20:
            console.print(f"[dim]... and {len(result.errors) - 20} more errors (see report)[/dim]")


def run(file_path: str | None, schema_type: str) -> int:
    schema = SCHEMAS.get(schema_type)
    if schema is None:
        console.print(f"[red]Unknown schema type: {schema_type}. Choose from: {list(SCHEMAS)}[/red]")
        return 1

    if file_path:
        path = Path(file_path)
        if not path.exists():
            console.print(f"[red]File not found: {path}[/red]")
            return 1
        df = pd.read_csv(path) if path.suffix == ".csv" else pd.read_excel(path)
        console.print(f"Loaded [bold]{len(df)}[/bold] rows from [cyan]{path}[/cyan]")
    else:
        console.print("[yellow]No file specified – using built-in sample data.[/yellow]")
        df = get_sample_employees() if schema_type == "employees" else get_sample_sales()

    console.print(f"Validating with schema: [bold]{schema.__name__}[/bold]\n")
    valid_df, result = validate_dataframe(df, schema)

    output_path = save_excel_report(valid_df, result, OUTPUT_DIR, report_name=schema_type)
    save_csv_report(valid_df, OUTPUT_DIR, report_name=f"{schema_type}_valid")

    print_summary(result, output_path)
    return 0 if result.is_clean else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate CSV/Excel data and generate reports.")
    parser.add_argument("--file", help="Path to CSV or Excel file to validate")
    parser.add_argument("--type", default="employees", choices=list(SCHEMAS), help="Schema type to validate against")
    args = parser.parse_args()

    sys.exit(run(args.file, args.type))


if __name__ == "__main__":
    main()
