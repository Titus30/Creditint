"""
Financial Ratio Calculations (DSCR, TOL/TNW, etc.)
"""

from typing import Dict, Optional


class FinancialAnalyzer:
    """
    Calculate key financial ratios for credit assessment
    """
    
    @staticmethod
    def calculate_dscr(operating_income: float, total_debt_service: float) -> Optional[float]:
        """
        Debt Service Coverage Ratio
        DSCR = Net Operating Income / Total Debt Service
        > 1.0 indicates sufficient cash flow to cover debt
        """
        if total_debt_service == 0:
            return None
        return operating_income / total_debt_service
    
    @staticmethod
    def calculate_tol_tnw(total_outside_liabilities: float, tangible_net_worth: float) -> Optional[float]:
        """
        Total Outside Liabilities to Tangible Net Worth
        TOL/TNW = Total Outside Liabilities / Tangible Net Worth
        Lower is better (typically < 3 is acceptable)
        """
        if tangible_net_worth == 0:
            return None
        return total_outside_liabilities / tangible_net_worth
    
    @staticmethod
    def calculate_current_ratio(current_assets: float, current_liabilities: float) -> Optional[float]:
        """
        Current Ratio
        Current Ratio = Current Assets / Current Liabilities
        > 1.0 indicates ability to meet short-term obligations
        """
        if current_liabilities == 0:
            return None
        return current_assets / current_liabilities
    
    @staticmethod
    def calculate_quick_ratio(current_assets: float, inventory: float, current_liabilities: float) -> Optional[float]:
        """
        Quick Ratio (Acid Test)
        Quick Ratio = (Current Assets - Inventory) / Current Liabilities
        More conservative than current ratio
        """
        if current_liabilities == 0:
            return None
        return (current_assets - inventory) / current_liabilities
    
    @staticmethod
    def calculate_debt_to_equity(total_debt: float, shareholders_equity: float) -> Optional[float]:
        """
        Debt to Equity Ratio
        D/E = Total Debt / Shareholders' Equity
        Measures financial leverage
        """
        if shareholders_equity == 0:
            return None
        return total_debt / shareholders_equity
    
    @staticmethod
    def calculate_interest_coverage(ebit: float, interest_expense: float) -> Optional[float]:
        """
        Interest Coverage Ratio
        ICR = EBIT / Interest Expense
        Ability to pay interest on outstanding debt
        """
        if interest_expense == 0:
            return None
        return ebit / interest_expense
    
    @staticmethod
    def calculate_roa(net_income: float, total_assets: float) -> Optional[float]:
        """
        Return on Assets
        ROA = Net Income / Total Assets
        Profitability relative to total assets
        """
        if total_assets == 0:
            return None
        return net_income / total_assets
    
    @staticmethod
    def calculate_roe(net_income: float, shareholders_equity: float) -> Optional[float]:
        """
        Return on Equity
        ROE = Net Income / Shareholders' Equity
        Profitability relative to equity
        """
        if shareholders_equity == 0:
            return None
        return net_income / shareholders_equity
    
    @staticmethod
    def calculate_gross_profit_margin(revenue: float, cost_of_goods_sold: float) -> Optional[float]:
        """
        Gross Profit Margin
        GPM = (Revenue - COGS) / Revenue
        Percentage of revenue retained after direct costs
        """
        if revenue == 0:
            return None
        return (revenue - cost_of_goods_sold) / revenue
    
    @staticmethod
    def calculate_net_profit_margin(revenue: float, net_income: float) -> Optional[float]:
        """
        Net Profit Margin
        NPM = Net Income / Revenue
        Overall profitability percentage
        """
        if revenue == 0:
            return None
        return net_income / revenue
    
    @staticmethod
    def calculate_working_capital(current_assets: float, current_liabilities: float) -> float:
        """
        Working Capital
        WC = Current Assets - Current Liabilities
        """
        return current_assets - current_liabilities
    
    @staticmethod
    def calculate_cash_ratio(cash_and_equivalents: float, current_liabilities: float) -> Optional[float]:
        """
        Cash Ratio
        Most conservative liquidity measure
        """
        if current_liabilities == 0:
            return None
        return cash_and_equivalents / current_liabilities
    
    @classmethod
    def calculate_all_ratios(cls, financial_data: Dict) -> Dict:
        """
        Calculate all ratios from financial data dictionary
        
        Args:
            financial_data: Dict containing balance sheet and P&L items
            
        Returns:
            Dict with all calculated ratios
        """
        ratios = {}
        
        # Liquidity Ratios
        ratios['current_ratio'] = cls.calculate_current_ratio(
            financial_data.get('current_assets', 0),
            financial_data.get('current_liabilities', 0)
        )
        
        ratios['quick_ratio'] = cls.calculate_quick_ratio(
            financial_data.get('current_assets', 0),
            financial_data.get('inventory', 0),
            financial_data.get('current_liabilities', 0)
        )
        
        ratios['cash_ratio'] = cls.calculate_cash_ratio(
            financial_data.get('cash_and_equivalents', 0),
            financial_data.get('current_liabilities', 0)
        )
        
        # Leverage Ratios
        total_debt = (financial_data.get('long_term_debt', 0) + 
                     financial_data.get('short_term_debt', 0))
        
        ratios['debt_to_equity'] = cls.calculate_debt_to_equity(
            total_debt,
            financial_data.get('shareholders_equity', 0)
        )
        
        ratios['tol_tnw'] = cls.calculate_tol_tnw(
            financial_data.get('total_liabilities', 0),
            financial_data.get('tangible_net_worth', 0)
        )
        
        # Coverage Ratios
        ratios['dscr'] = cls.calculate_dscr(
            financial_data.get('operating_income', 0),
            financial_data.get('total_debt_service', 0)
        )
        
        ratios['interest_coverage'] = cls.calculate_interest_coverage(
            financial_data.get('ebit', 0),
            financial_data.get('interest_expense', 0)
        )
        
        # Profitability Ratios
        ratios['roa'] = cls.calculate_roa(
            financial_data.get('net_income', 0),
            financial_data.get('total_assets', 0)
        )
        
        ratios['roe'] = cls.calculate_roe(
            financial_data.get('net_income', 0),
            financial_data.get('shareholders_equity', 0)
        )
        
        ratios['gross_profit_margin'] = cls.calculate_gross_profit_margin(
            financial_data.get('revenue', 0),
            financial_data.get('cost_of_goods_sold', 0)
        )
        
        ratios['net_profit_margin'] = cls.calculate_net_profit_margin(
            financial_data.get('revenue', 0),
            financial_data.get('net_income', 0)
        )
        
        # Working Capital
        ratios['working_capital'] = cls.calculate_working_capital(
            financial_data.get('current_assets', 0),
            financial_data.get('current_liabilities', 0)
        )
        
        return ratios
    
    @staticmethod
    def interpret_ratio(ratio_name: str, value: float) -> Dict:
        """
        Provide interpretation for a ratio value
        
        Args:
            ratio_name: Name of the ratio
            value: Calculated value
            
        Returns:
            Dict with interpretation and status
        """
        interpretations = {
            'current_ratio': {
                'excellent': (2.0, float('inf')),
                'good': (1.5, 2.0),
                'acceptable': (1.0, 1.5),
                'poor': (0, 1.0)
            },
            'debt_to_equity': {
                'excellent': (0, 0.5),
                'good': (0.5, 1.0),
                'acceptable': (1.0, 2.0),
                'poor': (2.0, float('inf'))
            },
            'dscr': {
                'excellent': (1.5, float('inf')),
                'good': (1.25, 1.5),
                'acceptable': (1.0, 1.25),
                'poor': (0, 1.0)
            }
        }
        
        if ratio_name not in interpretations:
            return {'status': 'unknown', 'interpretation': 'No benchmark available'}
        
        benchmarks = interpretations[ratio_name]
        
        for status, (low, high) in benchmarks.items():
            if low <= value < high:
                return {
                    'status': status,
                    'value': value,
                    'interpretation': f"{ratio_name.replace('_', ' ').title()}: {status.title()}"
                }
        
        return {'status': 'unknown', 'value': value}


# Global analyzer instance
analyzer = FinancialAnalyzer()
