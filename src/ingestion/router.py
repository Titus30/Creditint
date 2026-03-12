"""
Routes Files to Specific Parsers based on document type
"""

from pathlib import Path
from typing import Dict, Optional
from src.ingestion.classifier import classifier
from src.ingestion.ocr_engine import get_ocr_engine
from src.utils.logger import audit_logger


class DocumentRouter:
    """
    Routes documents to appropriate parsers based on classification
    """
    
    def __init__(self):
        self.classifier = classifier
        self.ocr_engine = get_ocr_engine()
        self.parsers = {}
        
        # Register parsers
        try:
            from src.ingestion.parsers.gst_parser import GSTParser
            self.parsers["gst"] = GSTParser()
        except ImportError:
            pass
        
        try:
            from src.ingestion.parsers.bank_parser import BankParser
            self.parsers["bank_statement"] = BankParser()
        except ImportError:
            pass
        
        try:
            from src.ingestion.parsers.annual_report_parser import AnnualReportParser
            self.parsers["financial_report"] = AnnualReportParser()
        except ImportError:
            pass
        
        try:
            from src.ingestion.parsers.mca_parser import MCAParser
            self.parsers["mca_filing"] = MCAParser()
        except ImportError:
            pass
    
    def route_and_parse(self, file_path: str, doc_type: Optional[str] = None) -> Dict:
        """
        Route document to appropriate parser and extract data
        
        Args:
            file_path: Path to the document
            doc_type: Optional pre-determined document type
            
        Returns:
            Dict with parsed data and metadata
        """
        file_path_obj = Path(file_path)
        filename = file_path_obj.name
        
        # Classify if not provided
        if not doc_type:
            # Try to extract text first for better classification
            try:
                ocr_result = self.ocr_engine.extract_text(file_path)
                text_content = ocr_result.get("full_text", "")
                classification = self.classifier.classify(filename, text_content)
            except Exception as e:
                classification = self.classifier.classify(filename)
                text_content = ""
        else:
            classification = {"predicted_type": doc_type, "confidence": 1.0}
            text_content = ""
        
        predicted_type = classification["predicted_type"]
        
        # Route to appropriate parser
        if predicted_type in self.parsers:
            parser = self.parsers[predicted_type]
            try:
                parse_result = parser.parse(file_path)
                
                audit_logger.log_data_lineage(
                    source=file_path,
                    destination=f"silver/{predicted_type}/",
                    transformation=f"{predicted_type}_parsing"
                )
                
                return {
                    "success": True,
                    "document_type": predicted_type,
                    "classification": classification,
                    "parsed_data": parse_result,
                    "parser_used": predicted_type
                }
            except Exception as e:
                return {
                    "success": False,
                    "document_type": predicted_type,
                    "classification": classification,
                    "error": str(e),
                    "parser_used": predicted_type
                }
        else:
            # No specific parser, return OCR result
            if not text_content:
                try:
                    ocr_result = self.ocr_engine.extract_text(file_path)
                    text_content = ocr_result.get("full_text", "")
                except Exception as e:
                    text_content = ""
            
            return {
                "success": True,
                "document_type": predicted_type,
                "classification": classification,
                "parsed_data": {
                    "raw_text": text_content,
                    "format": "unstructured"
                },
                "parser_used": "generic_ocr"
            }
    
    def get_available_parsers(self) -> list:
        """Get list of available parsers"""
        return list(self.parsers.keys())
    
    def add_parser(self, doc_type: str, parser):
        """Register a new parser"""
        self.parsers[doc_type] = parser


# Global router instance
router = DocumentRouter()
