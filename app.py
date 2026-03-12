"""
Intelli-Credit Engine - Main Entry Point
Sidebar Navigation & Routing for 11 Streamlit Modules
"""

import streamlit as st
from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Page Configuration
st.set_page_config(
    page_title="Intelli-Credit Engine",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for branding
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .feature-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

def main():
    """Main application entry point"""
    
    # Sidebar Navigation
    with st.sidebar:
        st.image("assets/logo.png" if Path("assets/logo.png").exists() else "🏦", width=80)
        st.title("Intelli-Credit Engine")
        st.markdown("---")
        
        # Navigation Menu
        menu_options = [
            "📊 Dashboard",
            "📥 Data Ingestion",
            "💰 Financial Analysis",
            "🧾 GST Analysis",
            "🏦 Bank Analysis",
            "🔍 Fraud Detection",
            "🔬 Research",
            "🎯 Credit Scoring",
            "📄 CAM Generator",
            "🤖 Agent Orchestrator",
            "💬 AI Chat"
        ]
        
        selected_module = st.radio(
            "Navigate to Module:",
            menu_options,
            index=0,
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        
        # Quick Stats
        st.subheader("System Status")
        st.info("✅ All systems operational")
        
        # Environment info
        if os.getenv("ENABLE_RAG") == "true":
            st.success("RAG Pipeline: Active")
        if os.getenv("ENABLE_FRAUD_DETECTION") == "true":
            st.success("Fraud Detection: Active")
        if os.getenv("ENABLE_AGENT_ORCHESTRATOR") == "true":
            st.success("Agent Orchestrator: Active")
    
    # Main Content Area
    st.markdown('<p class="main-header">Welcome to Intelli-Credit Engine</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-Powered Credit Assessment & Financial Analysis Platform</p>', unsafe_allow_html=True)
    
    # Feature Overview
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 📁 Data Pipeline
        - Bronze: Raw uploads
        - Silver: Cleansed data
        - Gold: ML-ready features
        """)
    
    with col2:
        st.markdown("""
        ### 🤖 AI Capabilities
        - Document OCR
        - Smart classification
        - RAG-powered insights
        """)
    
    with col3:
        st.markdown("""
        ### 📈 Analytics
        - Financial ratios
        - Fraud detection
        - Credit scoring
        """)
    
    st.markdown("---")
    
    # Module Selection Info
    st.subheader("🚀 Select a module from the sidebar to get started")
    
    st.markdown("""
    **Available Modules:**
    
    1. **Dashboard** - Overview with Precisa Score, KPIs, and Heat Maps
    2. **Data Ingestion** - Upload documents with Vision AI classification
    3. **Financial Analysis** - Calculate DSCR, TOL/TNW, and other ratios
    4. **GST Analysis** - GSTR-3B vs 2A reconciliation
    5. **Bank Analysis** - Cash flow and transaction pattern analysis
    6. **Fraud Detection** - Network graph visualization for fraud patterns
    7. **Research** - Web search and RAG-powered insights
    8. **Credit Scoring** - ML-based scoring with SHAP explainability
    9. **CAM Generator** - Automated Credit Assessment Memo generation
    10. **Agent Orchestrator** - Monitor LangGraph agent status
    11. **AI Chat** - Conversational interface powered by RAG
    
    ---
    
    ### 📋 Quick Start Guide
    
    1. **Upload Documents**: Go to Data Ingestion to upload financial statements, bank records, and GST filings
    2. **Analyze Data**: Use Financial Analysis, GST Analysis, and Bank Analysis modules
    3. **Detect Fraud**: Run fraud detection algorithms on transaction networks
    4. **Generate Score**: Get ML-based credit scores with explanations
    5. **Create CAM**: Automatically generate Credit Assessment Memos
    6. **Chat with Data**: Ask questions about uploaded documents using AI Chat
    
    ---
    
    ### 🔧 System Information
    
    - **Version**: 1.0.0
    - **Data Directory**: `data/`
    - **Vector Store**: `data/vectorstore/`
    - **CAM Output**: `cam_output/`
    """)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            <p>Built with ❤️ using Streamlit | Powered by AI & Machine Learning</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
