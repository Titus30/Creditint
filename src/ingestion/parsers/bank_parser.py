"""
Bank Statement Parsing
"""

import re
from pathlib import Path
from typing import Dict, List, Optional
import pandas as pd
from datetime import datetime


class BankParser:
    """
    Parser for Bank Statements
    Extracts transactions, balances, and account details
    """
    
    def __init__(self):
        self.transaction_patterns = {
            'debit': ['dr', 'debit', 'withdrawal', 'payment', 'outward'],
            'credit': ['cr', 'credit', 'deposit', 'inward', 'received'],
            'neft': ['neft', 'national electronic funds transfer'],
            'rtgs': ['rtgs', 'real time gross settlement'],
            'imps': ['imps', 'immediate payment service'],
            'upi': ['upi', 'unified payments interface']
        }
    
    def parse(self, file_path: str) -> Dict:
        """
        Parse bank statement document
        
        Args:
            file_path: Path to bank statement file (PDF, Excel, or CSV)
            
        Returns:
            Dict with extracted bank data
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in ['.csv']:
            return self._parse_csv(file_path)
        elif file_ext in ['.xlsx', '.xls']:
            return self._parse_excel(file_path)
        else:
            return self._parse_generic(file_path)
    
    def _parse_csv(self, file_path: str) -> Dict:
        """Parse bank statement CSV"""
        df = pd.read_csv(file_path)
        
        # Identify transaction columns
        date_col = self._find_column(df, ['date', 'txn_date', 'transaction_date', 'value_date'])
        desc_col = self._find_column(df, ['description', 'particulars', 'narration', 'details'])
        debit_col = self._find_column(df, ['debit', 'withdrawal', 'dr', 'amount_dr'])
        credit_col = self._find_column(df, ['credit', 'deposit', 'cr', 'amount_cr'])
        balance_col = self._find_column(df, ['balance', 'running_balance', 'closing_balance'])
        
        # Normalize data
        transactions = []
        for idx, row in df.iterrows():
            txn = {
                'date': str(row.get(date_col, '')) if date_col else None,
                'description': str(row.get(desc_col, '')) if desc_col else None,
                'debit': self._parse_amount(row.get(debit_col, 0)) if debit_col else 0,
                'credit': self._parse_amount(row.get(credit_col, 0)) if credit_col else 0,
                'balance': self._parse_amount(row.get(balance_col, 0)) if balance_col else None,
                'category': self._categorize_transaction(str(row.get(desc_col, ''))) if desc_col else None
            }
            transactions.append(txn)
        
        # Calculate summary metrics
        total_debits = sum(t['debit'] for t in transactions if t['debit'])
        total_credits = sum(t['credit'] for t in transactions if t['credit'])
        
        return {
            "format": "csv",
            "transactions": transactions,
            "transaction_count": len(transactions),
            "total_debits": total_debits,
            "total_credits": total_credits,
            "net_cashflow": total_credits - total_debits,
            "avg_transaction_size": (total_debits + total_credits) / len(transactions) if transactions else 0,
            "columns_found": {
                "date": date_col,
                "description": desc_col,
                "debit": debit_col,
                "credit": credit_col,
                "balance": balance_col
            }
        }
    
    def _parse_excel(self, file_path: str) -> Dict:
        """Parse bank statement Excel"""
        try:
            df = pd.read_excel(file_path, sheet_name=0)
        except Exception:
            xls = pd.ExcelFile(file_path)
            df = pd.read_excel(xls, sheet_name=xls.sheet_names[0])
        
        # Use same logic as CSV
        return self._parse_dataframe(df)
    
    def _parse_dataframe(self, df: pd.DataFrame) -> Dict:
        """Parse DataFrame with bank transactions"""
        date_col = self._find_column(df, ['date', 'txn_date', 'transaction_date', 'value_date'])
        desc_col = self._find_column(df, ['description', 'particulars', 'narration', 'details'])
        debit_col = self._find_column(df, ['debit', 'withdrawal', 'dr', 'amount_dr'])
        credit_col = self._find_column(df, ['credit', 'deposit', 'cr', 'amount_cr'])
        balance_col = self._find_column(df, ['balance', 'running_balance', 'closing_balance'])
        
        transactions = []
        for idx, row in df.iterrows():
            txn = {
                'date': str(row.get(date_col, '')) if date_col else None,
                'description': str(row.get(desc_col, '')) if desc_col else None,
                'debit': self._parse_amount(row.get(debit_col, 0)) if debit_col else 0,
                'credit': self._parse_amount(row.get(credit_col, 0)) if credit_col else 0,
                'balance': self._parse_amount(row.get(balance_col, 0)) if balance_col else None,
                'category': self._categorize_transaction(str(row.get(desc_col, ''))) if desc_col else None
            }
            transactions.append(txn)
        
        total_debits = sum(t['debit'] for t in transactions if t['debit'])
        total_credits = sum(t['credit'] for t in transactions if t['credit'])
        
        return {
            "format": "excel",
            "transactions": transactions,
            "transaction_count": len(transactions),
            "total_debits": total_debits,
            "total_credits": total_credits,
            "net_cashflow": total_credits - total_debits
        }
    
    def _parse_generic(self, file_path: str) -> Dict:
        """Generic parser for PDF bank statements"""
        return {
            "format": "unstructured",
            "transactions": [],
            "note": "Requires OCR extraction first"
        }
    
    def _find_column(self, df: pd.DataFrame, possible_names: List[str]) -> Optional[str]:
        """Find column by possible names (case-insensitive)"""
        for col in df.columns:
            col_lower = col.lower().strip()
            for name in possible_names:
                if name in col_lower:
                    return col
        return None
    
    def _parse_amount(self, value) -> float:
        """Parse amount from various formats"""
        if isinstance(value, (int, float)):
            return abs(float(value))
        if isinstance(value, str):
            try:
                cleaned = value.replace(',', '').replace('₹', '').replace('Rs', '').strip()
                # Handle negative indicators
                if cleaned.startswith('-') or cleaned.endswith('DR'):
                    return abs(float(cleaned.replace('-', '').replace('DR', '').strip()))
                return float(cleaned)
            except ValueError:
                return 0.0
        return 0.0
    
    def _categorize_transaction(self, description: str) -> str:
        """Categorize transaction based on description"""
        if not description:
            return "unknown"
        
        desc_lower = description.lower()
        
        # Check for transaction type
        for category, keywords in self.transaction_patterns.items():
            for keyword in keywords:
                if keyword in desc_lower:
                    return category
        
        # Check for common categories
        if any(word in desc_lower for word in ['salary', 'payroll']):
            return 'salary'
        elif any(word in desc_lower for word in ['loan', 'emi', 'interest']):
            return 'loan_payment'
        elif any(word in desc_lower for word in ['gst', 'tax', 'duties']):
            return 'tax_payment'
        elif any(word in desc_lower for word in ['vendor', 'supplier', 'purchase']):
            return 'business_payment'
        elif any(word in desc_lower for word in ['customer', 'client', 'receipt']):
            return 'business_receipt'
        
        return "other"
    
    def analyze_cash_flow(self, transactions: List[Dict]) -> Dict:
        """Analyze cash flow patterns from transactions"""
        if not transactions:
            return {}
        
        monthly_data = {}
        
        for txn in transactions:
            if not txn.get('date'):
                continue
            
            # Extract month
            try:
                date_obj = datetime.strptime(str(txn['date']), '%Y-%m-%d')
                month_key = date_obj.strftime('%Y-%m')
                
                if month_key not in monthly_data:
                    monthly_data[month_key] = {'inflow': 0, 'outflow': 0}
                
                monthly_data[month_key]['inflow'] += txn.get('credit', 0)
                monthly_data[month_key]['outflow'] += txn.get('debit', 0)
            except ValueError:
                continue
        
        return {
            "monthly_cashflow": monthly_data,
            "average_monthly_inflow": sum(d['inflow'] for d in monthly_data.values()) / len(monthly_data) if monthly_data else 0,
            "average_monthly_outflow": sum(d['outflow'] for d in monthly_data.values()) / len(monthly_data) if monthly_data else 0
        }


# Global parser instance
parser = BankParser()
