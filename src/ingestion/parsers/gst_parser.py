"""
GSTR-3B/2A Extraction Parser
"""

import re
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd


class GSTParser:
    """
    Parser for GST Returns (GSTR-3B and GSTR-2A)
    Extracts key fields from GST filings
    """
    
    def __init__(self):
        self.gstin_pattern = r'\d{2}[A-Z]{5}\d{4}[A-Z]\d[A-Z]\d'
        self.amount_pattern = r'[\d,]+(?:\.\d{2})?'
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse GST return document
        
        Args:
            file_path: Path to GST return file (PDF, Excel, or CSV)
            
        Returns:
            Dict with extracted GST data
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in ['.csv']:
            return self._parse_csv(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            return self._parse_excel(file_path)
        else:
            # For PDFs, return structure expecting OCR text
            return self._parse_generic(file_path)
    
    def _parse_csv(self, file_path: str) -> Dict:
        """Parse GST CSV file"""
        df = pd.read_csv(file_path)
        
        # Try to identify columns
        columns = df.columns.tolist()
        
        # Extract key metrics
        gstr3b_sales = self._extract_column_value(df, ['sales', 'turnover', 'outward_supplies'])
        gstr2a_purchases = self._extract_column_value(df, ['purchases', 'inward_supplies', 'gstr2a'])
        tax_payable = self._extract_column_value(df, ['tax_payable', 'tax_liability'])
        tax_paid = self._extract_column_value(df, ['tax_paid', 'cash_ledger'])
        
        # Extract GSTIN if present
        gstin = self._extract_gstin_from_df(df)
        
        return {
            "format": "csv",
            "gstin": gstin,
            "gstr3b_sales": gstr3b_sales,
            "gstr2a_purchases": gstr2a_purchases,
            "tax_payable": tax_payable,
            "tax_paid": tax_paid,
            "reconciliation_status": self._calculate_reconciliation_status(
                gstr3b_sales, gstr2a_purchases
            ),
            "row_count": len(df),
            "columns": columns
        }
    
    def _parse_excel(self, file_path: str) -> Dict:
        """Parse GST Excel file"""
        try:
            # Try reading first sheet
            df = pd.read_excel(file_path, sheet_name=0)
        except Exception:
            # If fails, try all sheets
            xls = pd.ExcelFile(file_path)
            df = pd.read_excel(xls, sheet_name=xls.sheet_names[0])
        
        # Similar extraction logic as CSV
        gstr3b_sales = self._extract_column_value(df, ['sales', 'turnover', 'outward_supplies'])
        gstr2a_purchases = self._extract_column_value(df, ['purchases', 'inward_supplies', 'gstr2a'])
        tax_payable = self._extract_column_value(df, ['tax_payable', 'tax_liability'])
        tax_paid = self._extract_column_value(df, ['tax_paid', 'cash_ledger'])
        gstin = self._extract_gstin_from_df(df)
        
        return {
            "format": "excel",
            "gstin": gstin,
            "gstr3b_sales": gstr3b_sales,
            "gstr2a_purchases": gstr2a_purchases,
            "tax_payable": tax_payable,
            "tax_paid": tax_paid,
            "reconciliation_status": self._calculate_reconciliation_status(
                gstr3b_sales, gstr2a_purchases
            ),
            "sheet_count": len(pd.ExcelFile(file_path).sheet_names)
        }
    
    def _parse_generic(self, file_path: str) -> Dict:
        """Generic parser for PDF or unstructured GST data"""
        # This would typically be called after OCR
        # Return placeholder structure
        return {
            "format": "unstructured",
            "gstin": None,
            "gstr3b_sales": None,
            "gstr2a_purchases": None,
            "tax_payable": None,
            "tax_paid": None,
            "reconciliation_status": "pending_ocr",
            "note": "Requires OCR extraction first"
        }
    
    def _extract_column_value(self, df: pd.DataFrame, possible_names: List[str]) -> Optional[float]:
        """Extract numeric value from DataFrame column"""
        for col_name in possible_names:
            # Case-insensitive column search
            matching_cols = [col for col in df.columns if col_name.lower() in col.lower()]
            if matching_cols:
                try:
                    # Get the last row's value (most recent period)
                    value = df[matching_cols[0]].iloc[-1]
                    if isinstance(value, (int, float)):
                        return float(value)
                    # Try to parse string number
                    return float(str(value).replace(',', ''))
                except (ValueError, IndexError):
                    continue
        return None
    
    def _extract_gstin_from_df(self, df: pd.DataFrame) -> Optional[str]:
        """Extract GSTIN from DataFrame"""
        for col in df.columns:
            for val in df[col].astype(str).unique():
                match = re.search(self.gstin_pattern, val)
                if match:
                    return match.group()
        return None
    
    def _calculate_reconciliation_status(self, sales: float, purchases: float) -> str:
        """Calculate reconciliation status between GSTR-3B and 2A"""
        if sales is None or purchases is None:
            return "unknown"
        
        if purchases == 0:
            return "no_data"
        
        variance_pct = abs(sales - purchases) / purchases * 100 if purchases > 0 else 0
        
        if variance_pct < 5:
            return "matched"
        elif variance_pct < 10:
            return "minor_variance"
        else:
            return "significant_variance"
    
    def extract_line_items(self, file_path: str) -> List[Dict]:
        """Extract individual line items from GST return"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in ['.csv', '.xlsx', '.xls']:
            if file_ext == '.csv':
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path, sheet_name=0)
            
            # Convert to list of dicts
            return df.to_dict('records')
        
        return []


# Global parser instance
parser = GSTParser()
