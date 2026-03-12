"""
SQLite Database Connector for Metadata (Unity Catalog Substitute)
"""

import sqlite3
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any


class DatabaseConnector:
    """SQLite database connector for metadata storage"""
    
    def __init__(self, db_path: str = "data/metadata.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_tables()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection with row factory"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _initialize_tables(self):
        """Create necessary tables if they don't exist"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # Documents table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    filename TEXT NOT NULL,
                    doc_type TEXT,
                    upload_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    file_path TEXT,
                    bronze_path TEXT,
                    silver_path TEXT,
                    status TEXT DEFAULT 'uploaded',
                    metadata JSON
                )
            """)
            
            # Financial data table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS financial_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER,
                    company_name TEXT,
                    period_start DATE,
                    period_end DATE,
                    revenue REAL,
                    profit REAL,
                    assets REAL,
                    liabilities REAL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents(id)
                )
            """)
            
            # GST data table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS gst_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER,
                    gstin TEXT,
                    period TEXT,
                    gstr3b_sales REAL,
                    gstr2a_purchases REAL,
                    tax_payable REAL,
                    tax_paid REAL,
                    reconciliation_status TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents(id)
                )
            """)
            
            # Bank transactions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bank_transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id INTEGER,
                    transaction_date DATE,
                    description TEXT,
                    debit REAL,
                    credit REAL,
                    balance REAL,
                    category TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents(id)
                )
            """)
            
            # Credit scores table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS credit_scores (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_name TEXT,
                    score REAL,
                    grade TEXT,
                    pd REAL,
                    lgd REAL,
                    rwa REAL,
                    model_version TEXT,
                    scored_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    shap_values JSON
                )
            """)
            
            # Fraud detection results table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS fraud_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    analysis_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    entity_id TEXT,
                    fraud_score REAL,
                    risk_level TEXT,
                    detected_patterns JSON,
                    graph_metrics JSON
                )
            """)
            
            conn.commit()
    
    def insert_document(self, filename: str, doc_type: str, file_path: str, 
                       bronze_path: str = None, silver_path: str = None,
                       metadata: Dict = None) -> int:
        """Insert a new document record"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO documents (filename, doc_type, file_path, bronze_path, silver_path, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (filename, doc_type, file_path, bronze_path, silver_path, 
                  str(metadata) if metadata else None))
            conn.commit()
            return cursor.lastrowid
    
    def get_documents_by_type(self, doc_type: str) -> List[Dict]:
        """Get all documents of a specific type"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents WHERE doc_type = ?", (doc_type,))
            return [dict(row) for row in cursor.fetchall()]
    
    def get_all_documents(self) -> List[Dict]:
        """Get all documents"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM documents ORDER BY upload_timestamp DESC")
            return [dict(row) for row in cursor.fetchall()]
    
    def update_document_status(self, document_id: int, status: str, silver_path: str = None):
        """Update document processing status"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            if silver_path:
                cursor.execute("""
                    UPDATE documents SET status = ?, silver_path = ? WHERE id = ?
                """, (status, silver_path, document_id))
            else:
                cursor.execute("""
                    UPDATE documents SET status = ? WHERE id = ?
                """, (status, document_id))
            conn.commit()
    
    def insert_financial_data(self, document_id: int, **kwargs):
        """Insert financial data"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            columns = ['document_id'] + list(kwargs.keys())
            placeholders = ['?'] * len(columns)
            values = [document_id] + list(kwargs.values())
            
            cursor.execute(f"""
                INSERT INTO financial_data ({','.join(columns)})
                VALUES ({','.join(placeholders)})
            """, values)
            conn.commit()
    
    def insert_credit_score(self, company_name: str, score: float, grade: str,
                           pd: float = None, lgd: float = None, rwa: float = None,
                           model_version: str = None, shap_values: Dict = None):
        """Insert credit score record"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO credit_scores (company_name, score, grade, pd, lgd, rwa, model_version, shap_values)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (company_name, score, grade, pd, lgd, rwa, model_version, 
                  str(shap_values) if shap_values else None))
            conn.commit()
    
    def get_latest_credit_score(self, company_name: str) -> Optional[Dict]:
        """Get latest credit score for a company"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM credit_scores 
                WHERE company_name = ? 
                ORDER BY scored_at DESC LIMIT 1
            """, (company_name,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def execute_query(self, query: str, params: tuple = ()) -> List[Dict]:
        """Execute custom query"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]


# Global database instance
db = DatabaseConnector()
