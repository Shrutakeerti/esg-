from abc import ABC, abstractmethod
from typing import Any, Dict, List

import pandas as pd


def records_from_df(df) -> List[Dict[str, Any]]:
    """Convert DataFrame rows to JSON-safe dicts (dates -> ISO strings)."""
    out = df.to_dict("records")
    for row in out:
        for key, value in row.items():
            if isinstance(value, pd.Timestamp):
                row[key] = value.date().isoformat() if pd.notna(value) else None
            elif pd.isna(value):
                row[key] = None
            elif hasattr(value, "item"):  # numpy scalar -> native Python
                row[key] = value.item()
    return out


class BaseParser(ABC):
    @abstractmethod
    def parse(self, file_obj) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def validate_headers(self, headers: List[str]) -> bool:
        pass
