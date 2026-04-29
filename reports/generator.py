"""Report generation: Excel and CSV outputs from validated data."""

from pathlib import Path
from datetime import datetime
import pandas as pd

from validators.engine import ValidationResult


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def save_excel_report(
    valid_df: pd.DataFrame,
    result: ValidationResult,
    output_dir: Path,
    report_name: str = "validation_report",
) -> Path:
    """
    Write a multi-sheet Excel workbook:
      - Sheet 'Valid Data'    : rows that passed validation
      - Sheet 'Errors'        : error details
      - Sheet 'Summary'       : high-level stats
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{report_name}_{_timestamp()}.xlsx"

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        # Valid data
        valid_df.to_excel(writer, sheet_name="Valid Data", index=False)

        # Error details
        if result.errors:
            pd.DataFrame(result.errors).to_excel(writer, sheet_name="Errors", index=False)

        # Summary
        summary = pd.DataFrame(
            [
                {"Metric": "Total Rows", "Value": result.total_rows},
                {"Metric": "Valid Rows", "Value": result.valid_rows},
                {"Metric": "Invalid Rows", "Value": result.invalid_rows},
                {"Metric": "Pass Rate (%)", "Value": f"{result.pass_rate:.1f}"},
            ]
        )
        summary.to_excel(writer, sheet_name="Summary", index=False)

    return path


def save_csv_report(valid_df: pd.DataFrame, output_dir: Path, report_name: str = "valid_data") -> Path:
    """Save only the valid rows as a CSV."""
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"{report_name}_{_timestamp()}.csv"
    valid_df.to_csv(path, index=False)
    return path
