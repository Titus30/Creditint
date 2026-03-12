"""
Cash Flow Stability Scoring & Volatility Analysis
"""

import numpy as np
from typing import Dict, List, Optional
from datetime import datetime


class CashFlowAnalyzer:
    """
    Analyze cash flow patterns and calculate stability scores
    """
    
    @staticmethod
    def calculate_volatility(cash_flows: List[float]) -> float:
        """
        Calculate coefficient of variation for cash flows
        Lower is better (more stable)
        
        Args:
            cash_flows: List of periodic cash flows
            
        Returns:
            Coefficient of variation (std/mean)
        """
        if not cash_flows or len(cash_flows) < 2:
            return 0.0
        
        mean = np.mean(cash_flows)
        std = np.std(cash_flows)
        
        if mean == 0:
            return 0.0
        
        return std / abs(mean)
    
    @staticmethod
    def calculate_stability_score(cash_flows: List[float]) -> float:
        """
        Calculate cash flow stability score (0-100)
        Higher is better (more stable)
        
        Args:
            cash_flows: List of periodic cash flows
            
        Returns:
            Stability score between 0 and 100
        """
        if not cash_flows or len(cash_flows) < 2:
            return 50.0  # Neutral score
        
        volatility = CashFlowAnalyzer.calculate_volatility(cash_flows)
        
        # Convert volatility to stability score
        # Low volatility (< 0.3) = high stability (> 80)
        # High volatility (> 1.0) = low stability (< 40)
        if volatility < 0.3:
            score = 100 - (volatility * 50)
        elif volatility < 0.6:
            score = 85 - ((volatility - 0.3) * 75)
        elif volatility < 1.0:
            score = 60 - ((volatility - 0.6) * 50)
        else:
            score = max(20, 40 - (volatility - 1.0) * 20)
        
        return min(100, max(0, score))
    
    @staticmethod
    def calculate_trend(cash_flows: List[float]) -> str:
        """
        Determine cash flow trend direction
        
        Args:
            cash_flows: List of periodic cash flows (chronological order)
            
        Returns:
            Trend direction: 'increasing', 'decreasing', 'stable', 'volatile'
        """
        if not cash_flows or len(cash_flows) < 2:
            return 'unknown'
        
        # Calculate linear regression slope
        x = np.arange(len(cash_flows))
        y = np.array(cash_flows)
        
        try:
            slope = np.polyfit(x, y, 1)[0]
            mean_val = np.mean(np.abs(y))
            
            # Normalize slope by mean value
            normalized_slope = slope / mean_val if mean_val != 0 else 0
            
            volatility = CashFlowAnalyzer.calculate_volatility(cash_flows)
            
            if volatility > 0.8:
                return 'volatile'
            elif normalized_slope > 0.05:
                return 'increasing'
            elif normalized_slope < -0.05:
                return 'decreasing'
            else:
                return 'stable'
        except:
            return 'unknown'
    
    @staticmethod
    def calculate_months_of_cash(cash_balance: float, avg_monthly_burn: float) -> Optional[float]:
        """
        Calculate how many months of operations can be sustained
        
        Args:
            cash_balance: Current cash balance
            avg_monthly_burn: Average monthly cash burn
            
        Returns:
            Number of months
        """
        if avg_monthly_burn <= 0:
            return None
        
        return cash_balance / abs(avg_monthly_burn)
    
    @staticmethod
    def analyze_seasonality(cash_flows: List[float], period: int = 12) -> Dict:
        """
        Analyze seasonal patterns in cash flows
        
        Args:
            cash_flows: List of periodic cash flows
            period: Expected seasonal period (e.g., 12 for monthly data with yearly seasonality)
            
        Returns:
            Dict with seasonality metrics
        """
        if not cash_flows or len(cash_flows) < period * 2:
            return {"has_seasonality": False, "confidence": 0}
        
        # Simple seasonality detection using autocorrelation
        mean = np.mean(cash_flows)
        var = np.var(cash_flows)
        
        if var == 0:
            return {"has_seasonality": False, "confidence": 0}
        
        # Calculate autocorrelation at lag = period
        n = len(cash_flows)
        autocorr = sum((cash_flows[i] - mean) * (cash_flows[i - period] - mean) 
                      for i in range(period, n)) / ((n - period) * var)
        
        has_seasonality = abs(autocorr) > 0.5
        
        return {
            "has_seasonality": has_seasonality,
            "autocorrelation": autocorr,
            "confidence": abs(autocorr),
            "period": period
        }
    
    @classmethod
    def comprehensive_analysis(cls, monthly_cash_flows: List[Dict]) -> Dict:
        """
        Perform comprehensive cash flow analysis
        
        Args:
            monthly_cash_flows: List of dicts with 'date', 'inflow', 'outflow', 'net' keys
            
        Returns:
            Dict with comprehensive analysis results
        """
        if not monthly_cash_flows:
            return {}
        
        # Extract net cash flows
        net_flows = [cf.get('net', 0) for cf in monthly_cash_flows]
        inflows = [cf.get('inflow', 0) for cf in monthly_cash_flows]
        outflows = [cf.get('outflow', 0) for cf in monthly_cash_flows]
        
        # Calculate metrics
        avg_inflow = np.mean(inflows) if inflows else 0
        avg_outflow = np.mean(outflows) if outflows else 0
        avg_net = np.mean(net_flows) if net_flows else 0
        
        return {
            "summary": {
                "average_monthly_inflow": avg_inflow,
                "average_monthly_outflow": avg_outflow,
                "average_net_cashflow": avg_net,
                "total_periods": len(monthly_cash_flows)
            },
            "stability": {
                "inflow_volatility": cls.calculate_volatility(inflows),
                "outflow_volatility": cls.calculate_volatility(outflows),
                "net_volatility": cls.calculate_volatility(net_flows),
                "stability_score": cls.calculate_stability_score(net_flows)
            },
            "trend": {
                "direction": cls.calculate_trend(net_flows),
                "inflow_trend": cls.calculate_trend(inflows),
                "outflow_trend": cls.calculate_trend(outflows)
            },
            "seasonality": cls.analyze_seasonality(net_flows),
            "health_indicators": {
                "positive_months": sum(1 for cf in net_flows if cf > 0),
                "negative_months": sum(1 for cf in net_flows if cf < 0),
                "consistency_ratio": sum(1 for cf in net_flows if cf > 0) / len(net_flows) if net_flows else 0
            }
        }


# Global analyzer instance
analyzer = CashFlowAnalyzer()
