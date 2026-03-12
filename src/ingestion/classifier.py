"""
VLM-Based Document Classification
"""

from pathlib import Path
from typing import Dict, List
import json


class DocumentClassifier:
    """
    Vision Language Model-based document classifier
    Classifies uploaded documents into categories: GST, Bank Statements, Financial Reports, MCA Filings
    """
    
    def __init__(self):
        # Document type signatures (keywords and patterns)
        self.signatures = {
            "gst": {
                "keywords": ["GST", "GSTR-3B", "GSTR-2A", "GSTR-1", "GSTIN", 
                           "Goods and Services Tax", "Tax Credit", "IGST", "CGST", "SGST"],
                "patterns": ["gstr", "gst_return", "gst_payment"],
                "confidence_threshold": 0.6
            },
            "bank_statement": {
                "keywords": ["Bank Statement", "Account Statement", "Transaction History",
                           "NEFT", "RTGS", "IMPS", "UPI", "IFSC", "Debit", "Credit", "Balance"],
                "patterns": ["statement", "bank", "transaction"],
                "confidence_threshold": 0.6
            },
            "financial_report": {
                "keywords": ["Balance Sheet", "Profit & Loss", "Income Statement", 
                           "Cash Flow", "Annual Report", "Audited", "Revenue", 
                           "Assets", "Liabilities", "Equity"],
                "patterns": ["balance_sheet", "profit_loss", "annual_report"],
                "confidence_threshold": 0.5
            },
            "mca_filing": {
                "keywords": ["MCA", "Ministry of Corporate Affairs", "CIN", 
                           "Annual Return", "Form AOC-4", "Form MGT-7", 
                           "Director", "Registered Office"],
                "patterns": ["mca", "form_aoc", "form_mgt"],
                "confidence_threshold": 0.6
            },
            "invoice": {
                "keywords": ["Invoice", "Bill", "Tax Invoice", "Challan", 
                           "GST Invoice", "Payment Due"],
                "patterns": ["invoice", "bill"],
                "confidence_threshold": 0.7
            }
        }
    
    def classify_by_filename(self, filename: str) -> Dict:
        """
        Classify document based on filename analysis
        
        Args:
            filename: Name of the file
            
        Returns:
            Dict with classification results
        """
        filename_lower = filename.lower()
        scores = {}
        
        for doc_type, config in self.signatures.items():
            score = 0
            total_signals = len(config["keywords"]) + len(config["patterns"])
            
            # Check keywords
            for keyword in config["keywords"]:
                if keyword.lower() in filename_lower:
                    score += 2
            
            # Check patterns
            for pattern in config["patterns"]:
                if pattern in filename_lower:
                    score += 3
            
            # Normalize score
            if total_signals > 0:
                confidence = min(score / (total_signals * 2), 1.0)
            else:
                confidence = 0
            
            scores[doc_type] = confidence
        
        # Get best match
        best_match = max(scores, key=scores.get)
        best_confidence = scores[best_match]
        
        return {
            "predicted_type": best_match,
            "confidence": best_confidence,
            "all_scores": scores,
            "method": "filename_analysis"
        }
    
    def classify_by_content(self, text_content: str) -> Dict:
        """
        Classify document based on extracted text content
        
        Args:
            text_content: OCR-extracted or parsed text
            
        Returns:
            Dict with classification results
        """
        if not text_content:
            return {
                "predicted_type": "unknown",
                "confidence": 0.0,
                "all_scores": {},
                "method": "content_analysis"
            }
        
        text_lower = text_content.lower()
        scores = {}
        
        for doc_type, config in self.signatures.items():
            score = 0
            total_keywords = len(config["keywords"])
            
            # Count keyword matches
            for keyword in config["keywords"]:
                if keyword.lower() in text_lower:
                    score += 1
            
            # Calculate confidence
            if total_keywords > 0:
                confidence = min(score / total_keywords, 1.0)
            else:
                confidence = 0
            
            scores[doc_type] = confidence
        
        # Get best match
        best_match = max(scores, key=scores.get)
        best_confidence = scores[best_match]
        
        # Check if confidence meets threshold
        if best_confidence < self.signatures[best_match]["confidence_threshold"]:
            best_match = "unknown"
            best_confidence = 0.0
        
        return {
            "predicted_type": best_match,
            "confidence": best_confidence,
            "all_scores": scores,
            "method": "content_analysis"
        }
    
    def classify(self, filename: str, text_content: str = None) -> Dict:
        """
        Combined classification using both filename and content
        
        Args:
            filename: Name of the file
            text_content: Optional extracted text content
            
        Returns:
            Dict with final classification
        """
        # Classify by filename
        filename_result = self.classify_by_filename(filename)
        
        # Classify by content if available
        if text_content:
            content_result = self.classify_by_content(text_content)
            
            # Weighted combination (content gets higher weight)
            if content_result["confidence"] > 0:
                # Use content classification if confident
                if content_result["confidence"] >= 0.5:
                    return {
                        **content_result,
                        "filename_result": filename_result,
                        "final_decision": "content_based"
                    }
                else:
                    # Blend both
                    blended_scores = {}
                    for doc_type in self.signatures.keys():
                        fn_score = filename_result["all_scores"].get(doc_type, 0)
                        ct_score = content_result["all_scores"].get(doc_type, 0)
                        blended_scores[doc_type] = 0.4 * fn_score + 0.6 * ct_score
                    
                    best_match = max(blended_scores, key=blended_scores.get)
                    
                    return {
                        "predicted_type": best_match,
                        "confidence": blended_scores[best_match],
                        "all_scores": blended_scores,
                        "filename_result": filename_result,
                        "content_result": content_result,
                        "final_decision": "blended"
                    }
        
        return {
            **filename_result,
            "final_decision": "filename_only"
        }
    
    def get_supported_types(self) -> List[str]:
        """Get list of supported document types"""
        return list(self.signatures.keys())


# Global classifier instance
classifier = DocumentClassifier()
