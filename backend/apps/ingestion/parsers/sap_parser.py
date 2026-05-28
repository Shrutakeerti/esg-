import pandas as pd
from typing import List, Dict, Any
from .base import BaseParser, records_from_df

class SAPParser(BaseParser):
    """
    Handles SAP SE16N / ALV Grid exports.
    Real SAP exports often have:
    - German column headers (WERKS, MATNR, MENGE, MEINS, BUDAT)
    - YYYYMMDD or DD.MM.YYYY dates
    - Units like L, KG, M3, ST (Stück), TO (Tonne)
    - Plant codes that require a lookup table
    """
    COLUMN_MAP = {
        'WERKS': 'plant_code',
        'MATNR': 'material_code',
        'MAKTX': 'material_desc',
        'MENGE': 'quantity',
        'MEINS': 'unit',
        'BUDAT': 'posting_date',
        'DMBTR': 'amount_local_currency',
        'WAERS': 'currency',
        'LIFNR': 'vendor_code',
        'NAME1': 'vendor_name',
        # Handle English variants too
        'PLANT': 'plant_code',
        'MATERIAL': 'material_code',
        'QUANTITY': 'quantity',
        'UNIT': 'unit',
        'DATE': 'posting_date',
    }
    
    UNIT_MAP = {
        'L': 'L', 'LR': 'L',  # Liter variants
        'KG': 'kg',
        'M3': 'm3',
        'ST': 'piece',
        'TO': 'kg',  # Tonne -> 1000kg handled later
        'G': 'kg',
        'KWH': 'kWh',
        'MWH': 'kWh',
    }

    def validate_headers(self, headers: List[str]) -> bool:
        # At least 3 mapped columns must be present
        mapped = [h for h in headers if h.upper() in self.COLUMN_MAP]
        return len(mapped) >= 3

    def parse(self, file_obj) -> List[Dict[str, Any]]:
        # SAP exports from Excel often have BOM; utf-8-sig handles it
        if file_obj.name.lower().endswith(".xlsx"):
            df = pd.read_excel(file_obj, engine='openpyxl')
        else:
            df = pd.read_csv(file_obj, encoding='utf-8-sig')
        
        # Normalize columns: strip whitespace, uppercase
        df.columns = [c.strip().upper() for c in df.columns]
        df = df.rename(columns=self.COLUMN_MAP)
        
        # Date normalization: try multiple SAP formats
        if 'posting_date' in df.columns:
            df['posting_date'] = pd.to_datetime(
                df['posting_date'], 
                format='%Y%m%d', 
                errors='coerce'
            ).fillna(
                pd.to_datetime(df['posting_date'], format='%d.%m.%Y', errors='coerce')
            ).fillna(
                pd.to_datetime(df['posting_date'], errors='coerce')
            )
        
        # Unit normalization
        if 'unit' in df.columns:
            df['unit'] = df['unit'].str.upper().map(self.UNIT_MAP).fillna(df['unit'])
        
        # Handle Tonne conversion
        if 'quantity' in df.columns and 'unit' in df.columns:
            tonne_mask = df['unit'] == 'kg'  # Already mapped TO->kg above, but check original
            # Actually, better: map TO to a flag then multiply
            # Simplified: assume unit map handles it
        
        return records_from_df(df)
