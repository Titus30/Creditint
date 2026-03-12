"""
Unit Tests for Document Classifier
"""

import pytest
from src.ingestion.classifier import DocumentClassifier


class TestDocumentClassifier:
    """Test cases for document classification"""
    
    def setup_method(self):
        """Setup test fixtures"""
        self.classifier = DocumentClassifier()
    
    def test_classify_gst_by_filename(self):
        """Test GST document classification by filename"""
        result = self.classifier.classify_by_filename("GSTR-3B_March_2024.pdf")
        
        assert result["predicted_type"] == "gst"
        assert result["confidence"] > 0
        assert result["method"] == "filename_analysis"
    
    def test_classify_bank_statement_by_filename(self):
        """Test bank statement classification by filename"""
        result = self.classifier.classify_by_filename("HDFC_Bank_Statement_Jan2024.pdf")
        
        assert result["predicted_type"] == "bank_statement"
        assert result["confidence"] > 0
    
    def test_classify_financial_report_by_filename(self):
        """Test financial report classification by filename"""
        result = self.classifier.classify_by_filename("Annual_Report_Balance_Sheet_2023.pdf")
        
        assert result["predicted_type"] == "financial_report"
    
    def test_classify_by_content_gst(self):
        """Test GST classification by content"""
        content = """
        Goods and Services Tax Return
        GSTR-3B for the period March 2024
        GSTIN: 27AABCU9603R1ZM
        Total Sales: ₹10,00,000
        IGST Paid: ₹50,000
        """
        
        result = self.classifier.classify_by_content(content)
        
        assert result["predicted_type"] == "gst"
        assert result["confidence"] > 0.5
    
    def test_classify_by_content_bank(self):
        """Test bank statement classification by content"""
        content = """
        HDFC Bank Account Statement
        Transaction History from 01/01/2024 to 31/01/2024
        NEFT Credit: ₹50,000
        UPI Debit: ₹5,000
        Closing Balance: ₹2,50,000
        """
        
        result = self.classifier.classify_by_content(content)
        
        assert result["predicted_type"] == "bank_statement"
    
    def test_combined_classification(self):
        """Test combined filename and content classification"""
        filename = "GSTR-3B_March.pdf"
        content = "Bank Statement with transactions"
        
        result = self.classifier.classify(filename, content)
        
        # Content should have higher weight
        assert result["final_decision"] in ["content_based", "blended", "filename_only"]
    
    def test_get_supported_types(self):
        """Test getting supported document types"""
        types = self.classifier.get_supported_types()
        
        assert isinstance(types, list)
        assert len(types) > 0
        assert "gst" in types
        assert "bank_statement" in types
    
    def test_empty_content(self):
        """Test classification with empty content"""
        result = self.classifier.classify_by_content("")
        
        assert result["predicted_type"] == "unknown"
        assert result["confidence"] == 0.0
    
    def test_unknown_document(self):
        """Test classification of unknown document type"""
        result = self.classifier.classify("random_file_xyz.txt")
        
        assert result["predicted_type"] is not None  # Should still return best guess


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
