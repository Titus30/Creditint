"""
File Upload & Bronze Storage
"""

import shutil
from pathlib import Path
from datetime import datetime
from typing import Optional
import uuid

from src.utils.logger import audit_logger
from src.utils.db_connector import db


class DocumentUploader:
    """Handle file uploads and bronze layer storage"""
    
    def __init__(self, bronze_base_path: str = "data/bronze"):
        self.bronze_base = Path(bronze_base_path)
        self.bronze_base.mkdir(parents=True, exist_ok=True)
        
        # Subdirectories
        self.documents_dir = self.bronze_base / "documents"
        self.financials_dir = self.bronze_base / "financials"
        self.images_dir = self.bronze_base / "images"
        
        for dir_path in [self.documents_dir, self.financials_dir, self.images_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def upload_file(self, uploaded_file, doc_type: str = "general") -> dict:
        """
        Upload a file to the bronze layer
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            doc_type: Type of document (gst, bank, financial, mca, general)
        
        Returns:
            dict with upload details
        """
        # Generate unique filename
        original_name = uploaded_file.name
        file_ext = Path(original_name).suffix.lower()
        unique_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{timestamp}_{unique_id}_{original_name}"
        
        # Determine destination directory
        if doc_type in ["gst", "mca"]:
            dest_dir = self.documents_dir
        elif doc_type in ["bank", "financial"]:
            dest_dir = self.financials_dir
        elif file_ext in ['.jpg', '.jpeg', '.png', '.tiff']:
            dest_dir = self.images_dir
        else:
            dest_dir = self.documents_dir
        
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / safe_filename
        
        # Save file
        with open(dest_path, 'wb') as f:
            f.write(uploaded_file.getvalue())
        
        # Log upload
        audit_logger.log_document_upload(
            filename=original_name,
            doc_type=doc_type,
            size_bytes=len(uploaded_file.getvalue())
        )
        
        # Store in database
        bronze_path = str(dest_path.relative_to(Path.cwd()))
        doc_id = db.insert_document(
            filename=original_name,
            doc_type=doc_type,
            file_path=str(dest_path),
            bronze_path=bronze_path,
            metadata={
                "original_name": original_name,
                "upload_timestamp": timestamp,
                "file_size": len(uploaded_file.getvalue()),
                "extension": file_ext
            }
        )
        
        return {
            "document_id": doc_id,
            "filename": original_name,
            "bronze_path": bronze_path,
            "dest_path": str(dest_path),
            "doc_type": doc_type,
            "file_size": len(uploaded_file.getvalue()),
            "status": "uploaded"
        }
    
    def get_bronze_files(self, doc_type: Optional[str] = None) -> list:
        """List all files in bronze layer"""
        files = []
        
        if doc_type:
            directories = {
                "gst": [self.documents_dir],
                "bank": [self.financials_dir],
                "financial": [self.financials_dir],
                "mca": [self.documents_dir],
                "general": [self.documents_dir]
            }
            search_dirs = directories.get(doc_type, [self.documents_dir])
        else:
            search_dirs = [self.documents_dir, self.financials_dir, self.images_dir]
        
        for search_dir in search_dirs:
            if search_dir.exists():
                for file_path in search_dir.glob("*"):
                    if file_path.is_file():
                        files.append({
                            "filename": file_path.name,
                            "path": str(file_path),
                            "size": file_path.stat().st_size,
                            "modified": datetime.fromtimestamp(file_path.stat().st_mtime).isoformat()
                        })
        
        return files
    
    def delete_file(self, document_id: int) -> bool:
        """Delete a file from bronze layer"""
        try:
            # Get document info from database
            docs = db.execute_query("SELECT * FROM documents WHERE id = ?", (document_id,))
            
            if not docs:
                return False
            
            doc = docs[0]
            file_path = Path(doc['file_path'])
            
            if file_path.exists():
                file_path.unlink()
            
            # TODO: Remove from database (add delete method to db_connector)
            return True
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False


# Global uploader instance
uploader = DocumentUploader()
