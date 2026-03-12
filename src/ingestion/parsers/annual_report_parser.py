"""
Balance Sheet/P&L Extraction from Annual Reports
"""

import re
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd


class AnnualReportParser:
    """
    Parser for Annual Reports (Balance Sheet, P&L, Cash Flow)
    Extracts financial statement data
    """
    
    def __init__(self):
        # Common financial line items
        self.balance_sheet_items = {
            'assets': [
                'total_assets', 'non_current_assets', 'current_assets',
                'fixed_assets', 'tangible_assets', 'intangible_assets',
                'investments', 'inventory', 'receivables', 'cash_and_equivalents'
            ],
            'liabilities': [
                'total_liabilities', 'non_current_liabilities', 'current_liabilities',
                'long_term_debt', 'short_term_debt', 'trade_payables',
                'provisions', 'other_liabilities'
            ],
            'equity': [
                'shareholders_equity', 'share_capital', 'reserves_and_surplus',
                'retained_earnings', 'other_equity'
            ]
        }
        
        self.pl_items = {
            'income': ['total_income', 'revenue_from_operations', 'other_income', 'total_revenue'],
            'expenses': ['total_expenses', 'cost_of_materials', 'employee_benefits', 'finance_costs'],
            'profits': ['ebitda', 'operating_profit', 'profit_before_tax', 'profit_after_tax', 'net_profit']
        }
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse annual report document
        
        Args:
            file_path: Path to annual report file
            
        Returns:
            Dict with extracted financial data
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in ['.csv']:
            return self._parse_csv(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            return self._parse_excel(file_path)
        else:
            return self._parse_generic(file_path)
    
    def _parse_csv(self, file_path: str) -> Dict:
        """Parse financial CSV"""
        df = pd.read_csv(file_path)
        
        balance_sheet = self._extract_financial_data(df, 'balance_sheet')
        profit_loss = self._extract_financial_data(df, 'profit_loss')
        
        return {
            "format": "csv",
            "balance_sheet": balance_sheet,
            "profit_loss": profit_loss,
            "years_covered": self._detect_years(df)
        }
    
    def _parse_excel(self, file_path: str) -> Dict:
        """Parse financial Excel"""
        xls = pd.ExcelFile(file_path)
        sheet_names = xls.sheet_names
        
        result = {
            "format": "excel",
            "sheets": sheet_names,
            "balance_sheet": {},
            "profit_loss": {},
            "cash_flow": {}
        }
        
        # Try to identify sheets by name
        for sheet in sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet)
            sheet_lower = sheet.lower()
            
            if 'balance' in sheet_lower or 'bs' in sheet_lower:
                result['balance_sheet'] = self._extract_financial_data(df, 'balance_sheet')
            elif 'profit' in sheet_lower or 'loss' in sheet_lower or 'pl' in sheet_lower:
                result['profit_loss'] = self._extract_financial_data(df, 'profit_loss')
            elif 'cash' in sheet_lower or 'cf' in sheet_lower:
                result['cash_flow'] = self._extract_financial_data(df, 'cash_flow')
        
        return result
    
    def _parse_generic(self, file_path: str) -> Dict:
        """Generic parser for PDF annual reports"""
        return {
            "format": "unstructured",
            "note": "Requires OCR extraction first"
        }
    
    def _extract_financial_data(self, df: pd.DataFrame, statement_type: str) -> Dict:
        """Extract financial data based on statement type"""
        result = {}
        
        # Get column names (assuming years are columns)
        columns = df.columns.tolist()
        
        # Identify year columns (4-digit numbers)
        year_cols = [col for col in columns if str(col).isdigit() and len(str(col)) == 4]
        
        if not year_cols:
            # Use last few columns as periods
            year_cols = columns[-3:] if len(columns) > 3 else columns
        
        # Map rows to financial items
        for idx, row in df.iterrows():
            item_name = str(row.iloc[0]).lower().strip() if len(row) > 0 else ''
            
            # Try to match with known items
            matched_item = self._match_financial_item(item_name, statement_type)
            
            if matched_item:
                values = []
                for year in year_cols:
                    try:
                        # Find the value for this year
                        if year in columns:
                            val = row[year]
                            values.append(self._parse_amount(val))
                    except (KeyError, ValueError):
                        values.append(None)
                
                result[matched_item] = {
                    'values': values,
                    'years': year_cols,
                    'original_name': item_name
                }
        
        return result
    
    def _match_financial_item(self, item_name: str, statement_type: str) -> Optional[str]:
        """Match item name to standard financial terminology"""
        item_lower = item_name.lower()
        
        if statement_type == 'balance_sheet':
            all_items = (
                self.balance_sheet_items['assets'] +
                self.balance_sheet_items['liabilities'] +
                self.balance_sheet_items['equity']
            )
        elif statement_type == 'profit_loss':
            all_items = (
                self.pl_items['income'] +
                self.pl_items['expenses'] +
                self.pl_items['profits']
            )
        else:
            return None
        
        for standard_item in all_items:
            if standard_item.replace('_', ' ') in item_lower or standard_item in item_lower:
                return standard_item
        
        return None
    
    def _parse_amount(self, value) -> Optional[float]:
        """Parse financial amount"""
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            try:
                cleaned = value.replace(',', '').replace('₹', '').replace('Rs', '').strip()
                # Handle crore/lakh notation
                multiplier = 1
                if 'cr' in cleaned.lower():
                    multiplier = 10_000_000
                    cleaned = cleaned.lower().replace('cr', '')
                elif 'lac' in cleaned.lower() or 'lakh' in cleaned.lower():
                    multiplier = 100_000
                    cleaned = cleaned.lower().replace('lac', '').replace('lakh', '')
                
                return float(cleaned) * multiplier
            except ValueError:
                return None
        return None
    
    def _detect_years(self, df: pd.DataFrame) -> List[str]:
        """Detect year columns in DataFrame"""
        columns = df.columns.tolist()
        years = []
        
        for col in columns:
            col_str = str(col)
            if col_str.isdigit() and len(col_str) == 4:
                years.append(col_str)
        
        return years if years else [str(c) for c in columns[-3:]]
    
    def calculate_ratios(self, balance_sheet: Dict, profit_loss: Dict) -> Dict:
        """Calculate key financial ratios"""
        ratios = {}
        
        # Get latest year values
        def get_latest(item_dict):
            if item_dict and 'values' in item_dict and item_dict['values']:
                return item_dict['values'][-1]
            return None
        
        # Liquidity Ratios
        current_assets = get_latest(balance_sheet.get('current_assets'))
        current_liabilities = get_latest(balance_sheet.get('current_liabilities'))
        if current_assets and current_liabilities and current_liabilities > 0:
            ratios['current_ratio'] = current_assets / current_liabilities
        
        # Leverage Ratios
        total_debt = (get_latest(balance_sheet.get('long_term_debt')) or 0) + \
                     (get_latest(balance_sheet.get('short_term_debt')) or 0)
        equity = get_latest(balance_sheet.get('shareholders_equity'))
        if equity and equity > 0:
            ratios['debt_to_equity'] = total_debt / equity
        
        # Profitability Ratios
        net_profit = get_latest(profit_loss.get('net_profit'))
        revenue = get_latest(profit_loss.get('total_revenue'))
        if revenue and revenue > 0:
            ratios['net_profit_margin'] = net_profit / revenue
        
        return ratios


# Global parser instance
parser = AnnualReportParser()
