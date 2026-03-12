"""
MCA Filing Extraction Parser
"""

import re
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd


class MCAParser:
    """
    Parser for MCA (Ministry of Corporate Affairs) Filings
    Extracts company information from forms like AOC-4, MGT-7
    """
    
    def __init__(self):
        self.cin_pattern = r'(U|L)\d{5}[A-Z]{2}\d{4}[A-Z]{3}\d{6}'
        self.pan_pattern = r'[A-Z]{5}\d{4}[A-Z]{1}'
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse MCA filing document
        
        Args:
            file_path: Path to MCA filing file
            
        Returns:
            Dict with extracted MCA data
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in ['.csv']:
            return self._parse_csv(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            return self._parse_excel(file_path)
        else:
            return self._parse_generic(file_path)
    
    def _parse_csv(self, file_path: str) -> Dict:
        """Parse MCA CSV"""
        df = pd.read_csv(file_path)
        
        company_info = self._extract_company_info(df)
        filings = self._extract_filings(df)
        
        return {
            "format": "csv",
            "company_info": company_info,
            "filings": filings,
            "row_count": len(df)
        }
    
    def _parse_excel(self, file_path: str) -> Dict:
        """Parse MCA Excel"""
        try:
            df = pd.read_excel(file_path, sheet_name=0)
        except Exception:
            xls = pd.ExcelFile(file_path)
            df = pd.read_excel(xls, sheet_name=xls.sheet_names[0])
        
        company_info = self._extract_company_info(df)
        filings = self._extract_filings(df)
        
        return {
            "format": "excel",
            "company_info": company_info,
            "filings": filings
        }
    
    def _parse_generic(self, file_path: str) -> Dict:
        """Generic parser for PDF MCA filings"""
        return {
            "format": "unstructured",
            "note": "Requires OCR extraction first"
        }
    
    def _extract_company_info(self, df: pd.DataFrame) -> Dict:
        """Extract company information from DataFrame"""
        info = {
            "cin": None,
            "pan": None,
            "company_name": None,
            "registration_date": None,
            "registered_office": None,
            "authorized_capital": None,
            "paid_up_capital": None
        }
        
        # Search all cells for CIN
        for col in df.columns:
            for val in df[col].astype(str).unique():
                # Find CIN
                if not info["cin"]:
                    cin_match = re.search(self.cin_pattern, val)
                    if cin_match:
                        info["cin"] = cin_match.group()
                
                # Find PAN
                if not info["pan"]:
                    pan_match = re.search(self.pan_pattern, val)
                    if pan_match and len(pan_match.group()) == 10:
                        info["pan"] = pan_match.group()
                
                # Find company name indicators
                if not info["company_name"]:
                    if any(indicator in val.lower() for indicator in ['private limited', 'public limited', 'ltd', 'pvt ltd']):
                        info["company_name"] = val.strip()
        
        return info
    
    def _extract_filings(self, df: pd.DataFrame) -> List[Dict]:
        """Extract filing history from DataFrame"""
        filings = []
        
        # Identify relevant columns
        date_col = self._find_column(df, ['date', 'filing_date', 'date_of_filing'])
        form_col = self._find_column(df, ['form', 'form_name', 'form_type'])
        description_col = self._find_column(df, ['description', 'particulars'])
        
        for idx, row in df.iterrows():
            filing = {
                "filing_date": str(row.get(date_col, '')) if date_col else None,
                "form_type": str(row.get(form_col, '')) if form_col else None,
                "description": str(row.get(description_col, '')) if description_col else None
            }
            
            # Only add if has meaningful data
            if any(filing.values()):
                filings.append(filing)
        
        return filings
    
    def _find_column(self, df: pd.DataFrame, possible_names: List[str]) -> Optional[str]:
        """Find column by possible names"""
        for col in df.columns:
            col_lower = str(col).lower().strip()
            for name in possible_names:
                if name in col_lower:
                    return col
        return None
    
    def extract_form_details(self, file_path: str, form_type: str = None) -> Dict:
        """
        Extract specific form details (AOC-4, MGT-7, etc.)
        
        Args:
            file_path: Path to the filing
            form_type: Specific form type to extract
            
        Returns:
            Dict with form-specific data
        """
        result = {
            "form_type": form_type,
            "data": {}
        }
        
        if form_type:
            form_type_upper = form_type.upper()
            
            if 'AOC-4' in form_type_upper:
                # Balance Sheet filing
                result['data'] = {
                    "form_name": "AOC-4",
                    "description": "Annual Financial Statement",
                    "contains": ["balance_sheet", "profit_loss", "cash_flow", "auditor_report"]
                }
            elif 'MGT-7' in form_type_upper:
                # Annual Return filing
                result['data'] = {
                    "form_name": "MGT-7",
                    "description": "Annual Return",
                    "contains": ["shareholding_pattern", "directors", "management", "members"]
                }
        
        return result
    
    def validate_cin(self, cin: str) -> bool:
        """Validate CIN format"""
        if not cin or len(cin) != 21:
            return False
        return bool(re.match(self.cin_pattern, cin.upper()))
    
    def get_cin_details(self, cin: str) -> Dict:
        """
        Extract details from CIN
        
        CIN Structure: U/L + 5 digit industry code + 2 digit state code + 
                      4 digit year + 3 char ownership + 6 digit registration number
        """
        if not self.validate_cin(cin):
            return {"error": "Invalid CIN"}
        
        cin = cin.upper()
        
        return {
            "listing_status": "Listed" if cin[0] == 'L' else "Unlisted",
            "industry_code": cin[1:6],
            "state_code": cin[6:8],
            "incorporation_year": cin[8:12],
            "ownership_type": cin[12:15],
            "registration_number": cin[15:21]
        }


# Global parser instance
parser = MCAParser()
