"""
Data Validation - GSTIN, PAN, CIN Validators
"""

import re


class IndianValidators:
    """Validation utilities for Indian financial identifiers"""
    
    @staticmethod
    def validate_gstin(gstin: str) -> bool:
        """
        Validate GSTIN (Goods and Services Tax Identification Number)
        Format: 2 digits state code + 10 chars PAN + 1 digit entity + 1 char Z + 1 check digit
        """
        if not gstin or len(gstin) != 15:
            return False
        
        # Regex pattern for GSTIN
        pattern = r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$"
        return bool(re.match(pattern, gstin.upper()))
    
    @staticmethod
    def validate_pan(pan: str) -> bool:
        """
        Validate PAN (Permanent Account Number)
        Format: 5 letters + 4 digits + 1 letter
        """
        if not pan or len(pan) != 10:
            return False
        
        pattern = r"^[A-Z]{5}[0-9]{4}[A-Z]{1}$"
        return bool(re.match(pattern, pan.upper()))
    
    @staticmethod
    def validate_cin(cin: str) -> bool:
        """
        Validate CIN (Corporate Identification Number)
        Format: U/L + 5 digits industry code + 2 digits state code + 4 digits year + 
                PL/PT/etc + 6 digits registration number
        """
        if not cin or len(cin) != 21:
            return False
        
        pattern = r"^(U|L)[0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$"
        return bool(re.match(pattern, cin.upper()))
    
    @staticmethod
    def validate_ifsc(ifsc: str) -> bool:
        """
        Validate IFSC (Indian Financial System Code)
        Format: 4 letters bank code + 0 + 6 alphanumeric branch code
        """
        if not ifsc or len(ifsc) != 11:
            return False
        
        pattern = r"^[A-Z]{4}0[A-Z0-9]{6}$"
        return bool(re.match(pattern, ifsc.upper()))
    
    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        """Validate bank account number (basic length check)"""
        if not account_number:
            return False
        
        # Most Indian bank account numbers are 9-18 digits
        pattern = r"^[0-9]{9,18}$"
        return bool(re.match(pattern, account_number))
    
    @staticmethod
    def extract_state_from_gstin(gstin: str) -> str:
        """Extract state code from GSTIN"""
        if len(gstin) >= 2:
            state_codes = {
                "01": "Jammu and Kashmir",
                "02": "Himachal Pradesh",
                "03": "Punjab",
                "04": "Chandigarh",
                "05": "Uttarakhand",
                "06": "Haryana",
                "07": "Delhi",
                "08": "Rajasthan",
                "09": "Uttar Pradesh",
                "10": "Bihar",
                "11": "Sikkim",
                "12": "Arunachal Pradesh",
                "13": "Nagaland",
                "14": "Manipur",
                "15": "Mizoram",
                "16": "Tripura",
                "17": "Meghalaya",
                "18": "Assam",
                "19": "West Bengal",
                "20": "Jharkhand",
                "21": "Odisha",
                "22": "Chhattisgarh",
                "23": "Madhya Pradesh",
                "24": "Gujarat",
                "25": "Daman and Diu / Dadra and Nagar Haveli",
                "26": "Maharashtra",
                "27": "Andhra Pradesh (Old)",
                "28": "Karnataka",
                "29": "Kerala",
                "30": "Goa",
                "31": "Lakshadweep",
                "32": "Tamil Nadu",
                "33": "Puducherry",
                "34": "Telangana",
                "35": "Andhra Pradesh (New)",
                "36": "Andaman and Nicobar Islands",
                "37": "Andhra Pradesh",
                "38": "Others"
            }
            return state_codes.get(gstin[:2], "Unknown")
        return "Unknown"


# Convenience functions
validate_gstin = IndianValidators.validate_gstin
validate_pan = IndianValidators.validate_pan
validate_cin = IndianValidators.validate_cin
validate_ifsc = IndianValidators.validate_ifsc
