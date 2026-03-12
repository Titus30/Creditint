"""
Audit Logging & Lineage Tracking
"""

import logging
from pathlib import Path
from datetime import datetime
import json


class AuditLogger:
    """Centralized audit logging for compliance and lineage tracking"""
    
    def __init__(self, log_path: str = "logs/audit.log"):
        self.log_path = Path(log_path)
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Configure logger
        self.logger = logging.getLogger("IntelliCreditAudit")
        self.logger.setLevel(logging.INFO)
        
        # File handler
        if not self.logger.handlers:
            file_handler = logging.FileHandler(self.log_path)
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def log_event(self, event_type: str, details: dict, user_id: str = "system"):
        """Log an audit event"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "user_id": user_id,
            "details": details
        }
        self.logger.info(json.dumps(log_entry))
    
    def log_data_lineage(self, source: str, destination: str, transformation: str):
        """Track data lineage through the pipeline"""
        self.log_event("DATA_LINEAGE", {
            "source": source,
            "destination": destination,
            "transformation": transformation
        })
    
    def log_model_prediction(self, model_name: str, input_features: dict, output: dict):
        """Log model predictions for explainability"""
        self.log_event("MODEL_PREDICTION", {
            "model_name": model_name,
            "input_features": input_features,
            "output": output
        })
    
    def log_document_upload(self, filename: str, doc_type: str, size_bytes: int):
        """Log document uploads"""
        self.log_event("DOCUMENT_UPLOAD", {
            "filename": filename,
            "document_type": doc_type,
            "size_bytes": size_bytes
        })


# Global logger instance
audit_logger = AuditLogger()
