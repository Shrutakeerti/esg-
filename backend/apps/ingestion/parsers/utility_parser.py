from typing import Any, Dict, List

import pandas as pd

from .base import BaseParser, records_from_df


class UtilityParser(BaseParser):
    """
    Handles utility portal CSV exports.
    Real utility bills/exports contain:
    - Account Number, Meter ID
    - Billing Period Start/End (often mid-month)
    - Usage in kWh, sometimes MWh or GJ
    - Tariff: Commercial, Industrial, Time-of-Use
    - Read type: Actual vs Estimated
    """

    COLUMN_MAP = {
        "ACCOUNT NUMBER": "account_number",
        "METER ID": "meter_id",
        "BILLING PERIOD START": "period_start",
        "BILLING PERIOD END": "period_end",
        "USAGE": "usage",
        "UNIT": "unit",
        "TARIFF": "tariff",
        "FACILITY": "facility_code",
        "READ DATE": "read_date",
        "ESTIMATED": "is_estimated",
    }

    UNIT_MAP = {
        "KWH": "kWh",
        "MWH": "kWh",
        "GJ": "kWh",
        "THERMS": "kWh",
    }

    def validate_headers(self, headers: List[str]) -> bool:
        mapped = [h for h in headers if h.upper() in self.COLUMN_MAP]
        return len(mapped) >= 3

    def parse(self, file_obj) -> List[Dict[str, Any]]:
        df = pd.read_csv(file_obj, encoding="utf-8-sig")
        df.columns = [c.strip().upper() for c in df.columns]
        df = df.rename(columns=self.COLUMN_MAP)

        for col in ["period_start", "period_end", "read_date"]:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce")

        if "usage" in df.columns:
            df["usage"] = pd.to_numeric(df["usage"], errors="coerce")

        if "unit" in df.columns:
            raw_unit = df["unit"].astype(str).str.upper().str.strip()
            df["original_unit"] = raw_unit

            mwh = raw_unit == "MWH"
            gj = raw_unit == "GJ"
            therms = raw_unit == "THERMS"

            if "usage" in df.columns:
                df.loc[mwh, "usage"] = df.loc[mwh, "usage"] * 1000
                df.loc[gj, "usage"] = df.loc[gj, "usage"] * 277.778
                df.loc[therms, "usage"] = df.loc[therms, "usage"] * 29.3071

            df["unit"] = "kWh"

        return records_from_df(df)
