from typing import Any, Dict, List

import pandas as pd

from .base import BaseParser, records_from_df


class TravelParser(BaseParser):
    """
    Handles Concur/Navan/Expensify CSV report exports.
    Real travel data:
    - Employee ID, Trip ID
    - Category: Flight, Hotel, Ground
    - For flights: Origin/Destination IATA codes, sometimes distance missing
    - For hotels: City, Nights, Amount
    - For ground: Vendor (Uber, taxi), distance often missing
    - Dates in MM/DD/YYYY or ISO
    """

    COLUMN_MAP = {
        "EMPLOYEE ID": "employee_id",
        "TRIP ID": "trip_id",
        "CATEGORY": "category",
        "ORIGIN": "origin",
        "DESTINATION": "destination",
        "DISTANCE": "distance",
        "DISTANCE UNIT": "distance_unit",
        "AMOUNT": "amount",
        "CURRENCY": "currency",
        "START DATE": "start_date",
        "END DATE": "end_date",
        "VENDOR": "vendor",
        "PURPOSE": "purpose",
    }

    def validate_headers(self, headers: List[str]) -> bool:
        mapped = [h for h in headers if h.upper() in self.COLUMN_MAP]
        return len(mapped) >= 3

    def parse(self, file_obj) -> List[Dict[str, Any]]:
        df = pd.read_csv(file_obj, encoding="utf-8-sig")
        df.columns = [c.strip().upper() for c in df.columns]
        df = df.rename(columns=self.COLUMN_MAP)

        if "category" in df.columns:
            df["category"] = df["category"].astype(str).str.upper().str.strip()
            df["category"] = df["category"].replace(
                {
                    "AIR": "FLIGHT",
                    "PLANE": "FLIGHT",
                    "CAR": "GROUND_TRANSPORT",
                    "RAIL": "GROUND_TRANSPORT",
                    "TRAIN": "GROUND_TRANSPORT",
                }
            )

        for col in ["start_date", "end_date"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")

        return records_from_df(df)
