"""Core validation engine: validates a DataFrame row-by-row against a Pydantic schema."""

from dataclasses import dataclass, field
from typing import Any, Type
import pandas as pd
from pydantic import BaseModel, ValidationError


@dataclass
class ValidationResult:
    total_rows: int = 0
    valid_rows: int = 0
    invalid_rows: int = 0
    errors: list[dict[str, Any]] = field(default_factory=list)

    @property
    def pass_rate(self) -> float:
        return (self.valid_rows / self.total_rows * 100) if self.total_rows else 0.0

    @property
    def is_clean(self) -> bool:
        return self.invalid_rows == 0


def validate_dataframe(df: pd.DataFrame, schema: Type[BaseModel]) -> tuple[pd.DataFrame, ValidationResult]:
    """
    Validate each row of *df* against *schema*.

    Returns:
        valid_df   : DataFrame of rows that passed validation
        result     : ValidationResult with error details
    """
    result = ValidationResult(total_rows=len(df))
    valid_indices: list[int] = []

    for idx, row in df.iterrows():
        try:
            schema.model_validate(row.to_dict())
            valid_indices.append(int(str(idx)))
            result.valid_rows += 1
        except ValidationError as exc:
            result.invalid_rows += 1
            for error in exc.errors():
                result.errors.append(
                    {
                        "row": idx,
                        "field": ".".join(str(loc) for loc in error["loc"]),
                        "message": error["msg"],
                        "value": row.get(error["loc"][0]) if error["loc"] else None,
                    }
                )

    valid_df = df.loc[valid_indices].reset_index(drop=True)
    return valid_df, result
