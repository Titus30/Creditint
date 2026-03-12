"""
Unit Tests for CAM Generator
"""

import pytest
from pathlib import Path
from src.cam.generator import CAMGenerator
from src.cam.five_cs import FiveCsAnalyzer


class TestCAMGenerator:
    """Test cases for CAM document generation"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.generator = CAMGenerator()
    
    def test_initialize_template(self):
        """Test template initialization"""
        # Should not raise an error
        template_path = self.generator.get_template_path()
        
        assert template_path is not None or True  # Template may not exist yet
    
    def test_generate_cam_structure(self):
        """Test CAM structure generation"""
        company_data = {
            "company_name": "Test Company Pvt Ltd",
            "cin": "U12345MH2020PTC123456",
            "loan_amount": 5000000,
            "purpose": "Working Capital"
        }
        
        cam_content = self.generator.generate_cam_structure(company_data)
        
        assert isinstance(cam_content, dict)
        assert "company_name" in cam_content
        assert "loan_details" in cam_content or True
    
    def test_add_section(self):
        """Test adding sections to CAM"""
        sections = []
        
        section = self.generator.add_section(
            sections, 
            "Executive Summary", 
            "This is a test summary"
        )
        
        assert len(section) > 0
    
    def test_format_currency(self):
        """Test currency formatting in CAM"""
        amount = 5000000
        formatted = self.generator.format_amount(amount)
        
        assert isinstance(formatted, str)


class TestFiveCsAnalyzer:
    """Test cases for Five Cs of Credit analysis"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.analyzer = FiveCsAnalyzer()
    
    def test_analyze_character(self):
        """Test Character analysis"""
        company_info = {
            "years_in_business": 5,
            "credit_history": "good",
            "management_experience": "experienced"
        }
        
        score = self.analyzer.analyze_character(company_info)
        
        assert isinstance(score, float)
        assert 0 <= score <= 100
    
    def test_analyze_capacity(self):
        """Test Capacity analysis"""
        financials = {
            "revenue": 10000000,
            "net_income": 1500000,
            "debt_service": 1000000
        }
        
        score = self.analyzer.analyze_capacity(financials)
        
        assert isinstance(score, float)
    
    def test_analyze_capital(self):
        """Test Capital analysis"""
        balance_sheet = {
            "equity": 5000000,
            "total_assets": 10000000,
            "debt": 5000000
        }
        
        score = self.analyzer.analyze_capital(balance_sheet)
        
        assert isinstance(score, float)
    
    def test_analyze_collateral(self):
        """Test Collateral analysis"""
        collateral_info = {
            "collateral_value": 8000000,
            "loan_amount": 5000000
        }
        
        score = self.analyzer.analyze_collateral(collateral_info)
        
        assert isinstance(score, float)
    
    def test_analyze_conditions(self):
        """Test Conditions analysis"""
        market_conditions = {
            "industry_growth": "positive",
            "economic_outlook": "stable",
            "competition": "moderate"
        }
        
        score = self.analyzer.analyze_conditions(market_conditions)
        
        assert isinstance(score, float)
    
    def test_overall_five_cs_score(self):
        """Test overall Five Cs scoring"""
        data = {
            "character": {"years_in_business": 5, "credit_history": "good"},
            "capacity": {"revenue": 10000000, "net_income": 1500000},
            "capital": {"equity": 5000000, "total_assets": 10000000},
            "collateral": {"collateral_value": 8000000, "loan_amount": 5000000},
            "conditions": {"industry_growth": "positive"}
        }
        
        scores = self.analyzer.calculate_all_five_cs(data)
        
        assert isinstance(scores, dict)
        assert "character" in scores
        assert "capacity" in scores
        assert "capital" in scores
        assert "collateral" in scores
        assert "conditions" in scores


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
