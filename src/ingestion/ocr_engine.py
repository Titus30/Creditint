"""
PaddleOCR for Indian PDFs
"""

from pathlib import Path
from typing import Dict, List, Optional
import numpy as np


class OCREngine:
    """
    PaddleOCR-based text extraction optimized for Indian documents
    Supports English and Hindi text recognition
    """
    
    def __init__(self, lang: str = "en", use_gpu: bool = False):
        """
        Initialize OCR engine
        
        Args:
            lang: Language code ('en' for English, 'hi' for Hindi, 'en+hi' for both)
            use_gpu: Whether to use GPU acceleration
        """
        self.lang = lang
        self.use_gpu = use_gpu
        self._ocr_reader = None
    
    def _initialize_ocr(self):
        """Lazy initialization of PaddleOCR"""
        if self._ocr_reader is None:
            try:
                from paddleocr import PaddleOCR
                self._ocr_reader = PaddleOCR(
                    use_angle_cls=True,
                    lang=self.lang,
                    use_gpu=self.use_gpu,
                    show_log=False
                )
            except ImportError:
                raise ImportError("Please install paddleocr: pip install paddleocr")
    
    def extract_text_from_image(self, image_path: str) -> Dict:
        """
        Extract text from an image file
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dict with extracted text and metadata
        """
        self._initialize_ocr()
        
        result = self._ocr_reader.ocr(image_path, cls=True)
        
        # Parse results
        text_blocks = []
        full_text = ""
        
        if result and result[0]:
            for line in result[0]:
                if line:
                    bbox = line[0]  # Bounding box coordinates
                    text = line[1][0]  # Extracted text
                    confidence = line[1][1]  # Confidence score
                    
                    text_blocks.append({
                        "text": text,
                        "bbox": bbox,
                        "confidence": confidence
                    })
                    full_text += text + "\n"
        
        return {
            "full_text": full_text.strip(),
            "text_blocks": text_blocks,
            "num_blocks": len(text_blocks),
            "image_path": image_path,
            "language": self.lang
        }
    
    def extract_text_from_pdf(self, pdf_path: str, dpi: int = 300) -> Dict:
        """
        Extract text from a PDF by converting pages to images
        
        Args:
            pdf_path: Path to the PDF file
            dpi: Resolution for page conversion
            
        Returns:
            Dict with extracted text per page
        """
        try:
            from pdf2image import convert_from_path
        except ImportError:
            raise ImportError("Please install pdf2image: pip install pdf2image")
        
        self._initialize_ocr()
        
        # Convert PDF to images
        pages = convert_from_path(pdf_path, dpi=dpi)
        
        all_text = ""
        page_results = []
        
        for i, page_image in enumerate(pages):
            # Save temporary image
            temp_path = f"/tmp/pdf_page_{i}.png"
            page_image.save(temp_path, "PNG")
            
            # Extract text from page
            page_result = self.extract_text_from_image(temp_path)
            
            page_results.append({
                "page_number": i + 1,
                "text": page_result["full_text"],
                "num_blocks": page_result["num_blocks"]
            })
            
            all_text += page_result["full_text"] + "\n\n--- Page Break ---\n\n"
            
            # Clean up temp file
            Path(temp_path).unlink(missing_ok=True)
        
        return {
            "full_text": all_text.strip(),
            "pages": page_results,
            "num_pages": len(pages),
            "pdf_path": pdf_path
        }
    
    def extract_text(self, file_path: str) -> Dict:
        """
        Auto-detect file type and extract text
        
        Args:
            file_path: Path to the file (image or PDF)
            
        Returns:
            Dict with extracted text
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in ['.jpg', '.jpeg', '.png', '.tiff', '.bmp']:
            return self.extract_text_from_image(file_path)
        elif file_ext == '.pdf':
            return self.extract_text_from_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def extract_tables_from_image(self, image_path: str) -> List[List[str]]:
        """
        Extract table structures from an image
        Basic implementation - returns text blocks that might be tabular
        
        Args:
            image_path: Path to the image
            
        Returns:
            List of rows (each row is a list of cell texts)
        """
        result = self.extract_text_from_image(image_path)
        
        # Simple heuristic: group text blocks by y-coordinate
        rows = []
        current_row = []
        last_y = None
        
        for block in result["text_blocks"]:
            bbox = block["bbox"]
            y_coord = bbox[0][1]  # Top-left y coordinate
            
            if last_y is None or abs(y_coord - last_y) > 10:
                if current_row:
                    rows.append(current_row)
                current_row = [block["text"]]
                last_y = y_coord
            else:
                current_row.append(block["text"])
        
        if current_row:
            rows.append(current_row)
        
        return rows


# Global OCR instance (lazy loaded)
_ocr_instance = None

def get_ocr_engine(lang: str = "en", use_gpu: bool = False) -> OCREngine:
    """Get or create OCR engine instance"""
    global _ocr_instance
    if _ocr_instance is None:
        _ocr_instance = OCREngine(lang=lang, use_gpu=use_gpu)
    return _ocr_instance
