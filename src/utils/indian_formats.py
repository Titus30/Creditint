"""
Currency & Number Formatting (Indian Crores/Lakhs)
"""


class IndianNumberFormat:
    """Utilities for Indian number formatting"""
    
    @staticmethod
    def format_currency(amount: float, currency_symbol: str = "₹") -> str:
        """
        Format amount in Indian currency format (Crores, Lakhs)
        Example: 1000000 -> ₹10.00 Lakhs
        """
        if amount >= 1_00_00_000:  # 1 Crore
            return f"{currency_symbol}{amount / 1_00_00_000:.2f} Cr"
        elif amount >= 1_00_000:  # 1 Lakh
            return f"{currency_symbol}{amount / 1_00_000:.2f} Lakhs"
        elif amount >= 1000:
            return f"{currency_symbol}{amount / 1000:.2f} K"
        else:
            return f"{currency_symbol}{amount:.2f}"
    
    @staticmethod
    def format_number_indian(num: int) -> str:
        """
        Format number with Indian comma separation
        Example: 1000000 -> 10,00,000
        """
        if num < 0:
            return "-" + IndianNumberFormat.format_number_indian(abs(num))
        
        num_str = str(num)
        
        # First group of 3 digits from right
        if len(num_str) <= 3:
            return num_str
        
        last_three = num_str[-3:]
        remaining = num_str[:-3]
        
        # Group remaining digits in pairs
        groups = []
        while remaining:
            groups.append(remaining[-2:])
            remaining = remaining[:-2]
        
        groups.reverse()
        return ",".join(groups) + "," + last_three
    
    @staticmethod
    def parse_indian_number(text: str) -> float:
        """
        Parse Indian formatted number to float
        Handles: Cr, Crores, Lac, Lakhs, K
        """
        text = text.strip().upper()
        
        multipliers = {
            'CR': 1_00_00_000,
            'CRORE': 1_00_00_000,
            'CRORES': 1_00_00_000,
            'LAC': 1_00_000,
            'LAKH': 1_00_000,
            'LAKHS': 1_00_000,
            'K': 1000,
            'THOUSAND': 1000
        }
        
        # Remove currency symbols and commas
        clean_text = text.replace('₹', '').replace('Rs', '').replace(',', '').strip()
        
        for suffix, multiplier in multipliers.items():
            if suffix in clean_text:
                number_part = clean_text.replace(suffix, '').strip()
                try:
                    return float(number_part) * multiplier
                except ValueError:
                    pass
        
        # Try parsing as regular number
        try:
            return float(clean_text)
        except ValueError:
            return 0.0
    
    @staticmethod
    def format_percentage(value: float, decimals: int = 2) -> str:
        """Format value as percentage"""
        return f"{value * 100:.{decimals}f}%"
    
    @staticmethod
    def format_ratio(numerator: float, denominator: float, decimals: int = 2) -> str:
        """Format ratio with proper handling of division by zero"""
        if denominator == 0:
            return "N/A" if numerator == 0 else "∞"
        return f"{numerator / denominator:.{decimals}f}x"


# Convenience functions
format_currency = IndianNumberFormat.format_currency
format_number_indian = IndianNumberFormat.format_number_indian
parse_indian_number = IndianNumberFormat.parse_indian_number
format_percentage = IndianNumberFormat.format_percentage
format_ratio = IndianNumberFormat.format_ratio
