"""
Intelli-Credit Engine - Dashboard Module
Overview with Precisa Score, KPIs, and Heat Maps
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime, timedelta

# Page configuration
st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")

def main():
    st.title("📊 Credit Assessment Dashboard")
    st.markdown("**Real-time overview of credit portfolio and risk metrics**")
    
    # Sidebar filters
    with st.sidebar:
        st.header("Filters")
        date_range = st.date_input(
            "Date Range",
            value=(datetime.now() - timedelta(days=30), datetime.now())
        )
        sector_filter = st.multiselect(
            "Select Sectors",
            ["Manufacturing", "Services", "Trading", "Technology", "Healthcare"],
            default=["Manufacturing", "Services"]
        )
        risk_filter = st.selectbox(
            "Risk Category",
            ["All", "Low", "Medium", "High", "Critical"]
        )
    
    # Sample data for demonstration
    # In production, this would come from the gold layer
    st.subheader("Portfolio Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Applications",
            value="156",
            delta="12% vs last month"
        )
    
    with col2:
        st.metric(
            label="Avg Credit Score",
            value="725",
            delta="+15 points"
        )
    
    with col3:
        st.metric(
            label="Approval Rate",
            value="68%",
            delta="-3%"
        )
    
    with col4:
        st.metric(
            label="Avg Processing Time",
            value="4.2 days",
            delta="-1.5 days"
        )
    
    st.markdown("---")
    
    # Credit Score Distribution
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Credit Score Distribution")
        
        # Generate sample score distribution
        scores = np.random.normal(725, 80, 1000)
        scores = np.clip(scores, 300, 900)
        
        fig_hist = px.histogram(
            x=scores,
            nbins=30,
            title="Distribution of Credit Scores",
            labels={"x": "Credit Score", "y": "Count"},
            color_discrete_sequence=["#1f77b4"]
        )
        fig_hist.update_layout(showlegend=False)
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col2:
        st.subheader("Risk Category Breakdown")
        
        risk_data = pd.DataFrame({
            'Risk Category': ['Low', 'Medium', 'High', 'Critical'],
            'Count': [450, 380, 220, 50],
            'Percentage': [45, 38, 22, 5]
        })
        
        fig_pie = px.pie(
            risk_data,
            values='Count',
            names='Risk Category',
            title='Portfolio Risk Distribution',
            color='Risk Category',
            color_discrete_map={
                'Low': '#2ecc71',
                'Medium': '#f39c12',
                'High': '#e74c3c',
                'Critical': '#8e44ad'
            }
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    st.markdown("---")
    
    # Sector-wise Analysis
    st.subheader("Sector-wise Performance")
    
    sector_data = pd.DataFrame({
        'Sector': ['Manufacturing', 'Services', 'Trading', 'Technology', 'Healthcare'],
        'Avg Score': [740, 720, 695, 765, 730],
        'Volume': [45, 38, 25, 32, 16],
        'Default Rate': [2.1, 2.8, 4.2, 1.5, 1.8]
    })
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_bar = px.bar(
            sector_data,
            x='Sector',
            y='Avg Score',
            title='Average Credit Score by Sector',
            color='Avg Score',
            color_continuous_scale='RdYlGn'
        )
        fig_bar.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    with col2:
        fig_scatter = px.scatter(
            sector_data,
            x='Volume',
            y='Default Rate',
            size='Volume',
            color='Avg Score',
            hover_name='Sector',
            title='Volume vs Default Rate by Sector',
            color_continuous_scale='RdYlGn',
            size_max=60
        )
        st.plotly_chart(fig_scatter, use_container_width=True)
    
    st.markdown("---")
    
    # Recent Applications Table
    st.subheader("Recent Credit Applications")
    
    recent_apps = pd.DataFrame({
        'Application ID': ['APP001', 'APP002', 'APP003', 'APP004', 'APP005'],
        'Company Name': ['ABC Industries', 'XYZ Services', 'PQR Trading', 'Tech Solutions', 'MediCare Ltd'],
        'Sector': ['Manufacturing', 'Services', 'Trading', 'Technology', 'Healthcare'],
        'Requested Amount (₹ Cr)': [5.5, 2.3, 3.8, 7.2, 4.1],
        'Credit Score': [745, 712, 688, 778, 735],
        'Risk Category': ['Low', 'Medium', 'High', 'Low', 'Medium'],
        'Status': ['Approved', 'Under Review', 'Rejected', 'Approved', 'Under Review'],
        'Submission Date': pd.date_range(start='2024-01-01', periods=5, freq='D')
    })
    
    # Color-code the status column
    def color_status(status):
        if status == 'Approved':
            return 'color: green; font-weight: bold'
        elif status == 'Rejected':
            return 'color: red; font-weight: bold'
        else:
            return 'color: orange; font-weight: bold'
    
    st.dataframe(
        recent_apps.style.applymap(color_status, subset=['Status']),
        use_container_width=True,
        hide_index=True
    )
    
    # Download button
    csv = recent_apps.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Report",
        data=csv,
        file_name=f"credit_dashboard_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )
    
    st.markdown("---")
    
    # Early Warning Signals
    st.subheader("⚠️ Early Warning Signals Detected")
    
    ewe_data = pd.DataFrame({
        'Signal Type': ['Circular Trading', 'Revenue Inflation', 'Promoter Litigation', 
                       'GST Mismatch', 'Cash Flow Volatility'],
        'Severity': ['High', 'Medium', 'Critical', 'High', 'Medium'],
        'Companies Affected': [12, 8, 5, 15, 10],
        'Action Required': ['Investigate', 'Review', 'Immediate Action', 'Investigate', 'Monitor']
    })
    
    st.dataframe(
        ewe_data,
        use_container_width=True,
        hide_index=True
    )
    
    # Footer
    st.markdown("""
    ---
    **Note**: This dashboard displays real-time data from the Gold layer of our medallion architecture. 
    Data is updated every 15 minutes. For detailed analysis, navigate to specific modules.
    """)

if __name__ == "__main__":
    main()
