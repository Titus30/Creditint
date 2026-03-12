"""
Intelli-Credit Engine - Data Ingestion Module
Upload & Smart Classification using Vision AI
"""

import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
import shutil
import tempfile
import os

# Import custom modules
from src.ingestion.uploader import FileUploader
from src.ingestion.classifier import DocumentClassifier
from src.ingestion.ocr_engine import OCREngine
from src.utils.logger import AuditLogger

# Page configuration
st.set_page_config(page_title="Data Ingestion", page_icon="📥", layout="wide")

def main():
    st.title("📥 Data Ingestion & Smart Classification")
    st.markdown("**Upload financial documents with AI-powered classification and OCR**")
    
    # Initialize components
    uploader = FileUploader()
    classifier = DocumentClassifier()
    ocr_engine = OCREngine()
    logger = AuditLogger()
    
    # Define document categories
    doc_categories = {
        "GST Documents": ["GSTR-3B", "GSTR-2A", "GSTR-1", "Annual GST Return"],
        "Bank Statements": ["Current Account", "Cash Credit", "Overdraft"],
        "Financial Statements": ["Balance Sheet", "Profit & Loss", "Cash Flow", "Annual Report"],
        "MCA Filings": ["Form AOC-4", "Form MGT-7", "Form INC-22"],
        "Legal Documents": ["Sanction Letter", "Loan Agreement", "Legal Notice"],
        "Other": ["Board Resolution", "KYC Documents", "ITR"]
    }
    
    # Upload Section
    st.subheader("📤 Upload Documents")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_files = st.file_uploader(
            "Drop files here or click to browse",
            type=['pdf', 'png', 'jpg', 'jpeg', 'xlsx', 'xls', 'csv'],
            accept_multiple_files=True,
            help="Supported formats: PDF, PNG, JPG, XLSX, CSV"
        )
    
    with col2:
        st.markdown("### Document Guidelines")
        st.info("""
        **Accepted Formats:**
        - PDF (scanned or digital)
        - Images (PNG, JPG)
        - Excel (XLSX, XLS)
        - CSV
        
        **Best Practices:**
        - Ensure PDFs are clear and readable
        - Maximum file size: 50 MB
        - Password-protected PDFs must be unlocked first
        """)
    
    if uploaded_files:
        st.markdown("---")
        st.subheader(f"📋 Processing {len(uploaded_files)} File(s)")
        
        # Create session state for tracking
        if 'processed_files' not in st.session_state:
            st.session_state.processed_files = []
        
        # Process each file
        processing_results = []
        
        for idx, uploaded_file in enumerate(uploaded_files):
            with st.expander(f"📄 {uploaded_file.name}", expanded=False):
                col1, col2, col3 = st.columns([3, 2, 2])
                
                with col1:
                    st.write(f"**File:** {uploaded_file.name}")
                    st.write(f"**Size:** {uploaded_file.size / 1024:.2f} KB")
                    st.write(f"**Type:** {uploaded_file.type}")
                
                # Save to bronze layer
                bronze_path = Path("data/bronze/documents")
                bronze_path.mkdir(parents=True, exist_ok=True)
                
                # Create unique filename
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_name = f"{timestamp}_{uploaded_file.name.replace(' ', '_')}"
                file_path = bronze_path / safe_name
                
                # Save file
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                with col2:
                    st.success(f"✅ Saved to Bronze Layer")
                    st.code(f"data/bronze/documents/{safe_name}", language="text")
                
                # Auto-classify using Vision AI
                with col3:
                    with st.spinner("🤖 Classifying..."):
                        try:
                            # Run OCR if image or scanned PDF
                            if uploaded_file.type in ['image/png', 'image/jpeg', 'image/jpg']:
                                ocr_result = ocr_engine.extract_text(file_path)
                                st.caption(f"OCR: {len(ocr_result)} chars extracted")
                            
                            # Classify document
                            classification = classifier.classify_document(file_path)
                            
                            doc_type = classification.get('document_type', 'Unknown')
                            confidence = classification.get('confidence', 0)
                            
                            # Display classification
                            if confidence > 0.7:
                                st.success(f"✅ {doc_type}")
                                st.caption(f"Confidence: {confidence:.1%}")
                            else:
                                st.warning(f"⚠️ {doc_type}")
                                st.caption(f"Low confidence: {confidence:.1%}")
                            
                            # Manual override option
                            manual_category = st.selectbox(
                                "Override Category:",
                                list(doc_categories.keys()),
                                key=f"category_{idx}"
                            )
                            
                            if st.button("Confirm", key=f"confirm_{idx}"):
                                final_category = manual_category if manual_category else classification.get('category', 'Other')
                                
                                # Move to appropriate silver folder
                                category_map = {
                                    "GST Documents": "gst_data",
                                    "Bank Statements": "bank_data",
                                    "Financial Statements": "parsed_documents",
                                    "MCA Filings": "mca_data",
                                    "Legal Documents": "parsed_documents",
                                    "Other": "parsed_documents"
                                }
                                
                                silver_folder = category_map.get(final_category, "parsed_documents")
                                silver_path = Path(f"data/silver/{silver_folder}")
                                silver_path.mkdir(parents=True, exist_ok=True)
                                
                                # Copy to silver layer
                                shutil.copy(file_path, silver_path / safe_name)
                                
                                st.session_state.processed_files.append({
                                    'filename': uploaded_file.name,
                                    'saved_as': safe_name,
                                    'category': final_category,
                                    'classification': doc_type,
                                    'confidence': confidence,
                                    'timestamp': timestamp
                                })
                                
                                logger.log_ingestion(
                                    filename=uploaded_file.name,
                                    category=final_category,
                                    classification=doc_type,
                                    confidence=confidence
                                )
                                
                                st.success("✅ Moved to Silver Layer!")
                        
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
                            logger.log_error(f"Classification failed for {uploaded_file.name}: {str(e)}")
        
        # Summary
        if st.session_state.processed_files:
            st.markdown("---")
            st.subheader("📊 Processing Summary")
            
            summary_df = pd.DataFrame(st.session_state.processed_files)
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                total_files = len(summary_df)
                st.metric("Total Files", total_files)
            
            with col2:
                avg_confidence = summary_df['confidence'].mean()
                st.metric("Avg Confidence", f"{avg_confidence:.1%}")
            
            with col3:
                categories_count = summary_df['category'].value_counts().to_dict()
                st.metric("Categories", len(categories_count))
            
            # Show detailed table
            st.dataframe(
                summary_df[['filename', 'category', 'classification', 'confidence', 'timestamp']],
                use_container_width=True,
                hide_index=True
            )
            
            # Export summary
            csv = summary_df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Summary",
                data=csv,
                file_name=f"ingestion_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    # Recent Uploads History
    st.markdown("---")
    st.subheader("📜 Recent Uploads")
    
    bronze_docs = list(Path("data/bronze/documents").glob("*")) if Path("data/bronze/documents").exists() else []
    
    if bronze_docs:
        recent_uploads = []
        for doc in sorted(bronze_docs, reverse=True)[:10]:
            stat = doc.stat()
            recent_uploads.append({
                'Filename': doc.name,
                'Size (KB)': f"{stat.st_size / 1024:.2f}",
                'Uploaded': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M')
            })
        
        st.dataframe(
            pd.DataFrame(recent_uploads),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No uploads yet. Start by uploading documents above.")
    
    # Footer
    st.markdown("""
    ---
    **Next Steps:**
    1. Uploaded documents are automatically classified using Vision AI
    2. OCR is performed on scanned documents and images
    3. Files are routed to appropriate Silver layer folders
    4. Navigate to specific analysis modules (GST, Bank, Financial) to process parsed data
    
    **Data Pipeline:** Bronze (Raw) → Silver (Cleansed) → Gold (ML-Ready)
    """)

if __name__ == "__main__":
    main()
