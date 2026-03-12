"""
Intelli-Credit Engine - GST Analysis Module
GSTR-3B vs 2A Reconciliation and GST Compliance Assessment
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime, timedelta

# Import custom modules
from src.analysis.reconciliation import GSTReconciler
from src.utils.indian_formats import format_currency_inr, format_number_indian
from src.utils.validators import validate_gstin

# Page configuration
st.set_page_config(page_title="GST Analysis", page_icon="🧾", layout="wide")

def main():
    st.title("🧾 GST Analysis & Reconciliation")
    st.markdown("**GSTR-3B vs GSTR-2A reconciliation and compliance assessment**")
    
    # Initialize reconciler
    reconciler = GSTReconciler()
    
    # Sidebar - Company Selection
    with st.sidebar:
        st.header("Company Details")
        
        gstin = st.text_input(
            "Enter GSTIN:",
            placeholder="27ABCDE1234F1Z5",
            help="Format: 2 digits state code + 10 digit PAN + 1 digit entity + Z + 1 digit checksum"
        )
        
        if gstin:
            if validate_gstin(gstin):
                st.success("✅ Valid GSTIN format")
            else:
                st.error("❌ Invalid GSTIN format")
        
        selected_period = st.selectbox(
            "Financial Year",
            ["FY 2023-24", "FY 2022-23", "FY 2021-22"]
        )
        
        months = st.multiselect(
            "Select Months",
            ["Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb", "Mar"],
            default=["Apr", "May", "Jun"]
        )
        
        st.info("""
        **Reconciliation Checks:**
        - Output GST (Sales) mismatch
        - Input Tax Credit (ITC) variance
        - Inverted duty structure
        - E-way bill consistency
        - Supplier compliance rating
        """)
    
    # Demo GST data (in production, this comes from parsed GSTR filings)
    st.subheader("📊 GST Compliance Dashboard")
    
    # Generate sample monthly GST data
    np.random.seed(42)
    month_names = months if months else ["Apr", "May", "Jun"]
    n_months = len(month_names)
    
    # Create GSTR-3B data (filed by taxpayer)
    gstr3b_data = pd.DataFrame({
        'Month': month_names,
        'Outward_Supplies': np.random.uniform(50, 150, n_months),  # Sales in Lakhs
        'IGST_Paid': np.random.uniform(5, 15, n_months),
        'CGST_Paid': np.random.uniform(3, 10, n_months),
        'SGST_Paid': np.random.uniform(3, 10, n_months),
        'ITC_Availed': np.random.uniform(8, 20, n_months),
        'Tax_Payable': np.random.uniform(2, 8, n_months)
    })
    
    # Create GSTR-2A data (auto-populated from suppliers)
    gstr2a_data = pd.DataFrame({
        'Month': month_names,
        'ITC_Available': gstr3b_data['ITC_Availed'] * np.random.uniform(0.85, 1.05, n_months),
        'Mismatch_Amount': np.random.uniform(-2, 2, n_months),
        'Supplier_Count': np.random.randint(15, 40, n_months),
        'Compliant_Suppliers': np.random.randint(12, 38, n_months)
    })
    
    # Tabs for different analyses
    tab1, tab2, tab3, tab4 = st.tabs(["📋 GSTR-3B Summary", "🔍 2A Reconciliation", "⚠️ Mismatch Analysis", "📈 Trends"])
    
    with tab1:
        st.subheader("GSTR-3B Filing Summary")
        
        display_3b = gstr3b_data.copy()
        display_3b.columns = ['Month', 'Outward Supplies (₹ L)', 'IGST Paid (₹ L)', 
                             'CGST Paid (₹ L)', 'SGST Paid (₹ L)', 'ITC Availed (₹ L)', 
                             'Tax Payable (₹ L)']
        
        # Add totals
        display_3b.loc[len(display_3b)] = ['TOTAL'] + display_3b.iloc[:, 1:].sum().tolist()
        
        st.dataframe(
            display_3b.style.format('{:.2f}'),
            use_container_width=True,
            hide_index=True
        )
        
        # Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            fig_sales = px.bar(
                gstr3b_data,
                x='Month',
                y='Outward_Supplies',
                title='Monthly Outward Supplies (Sales)',
                color_discrete_sequence=['#1f77b4']
            )
            fig_sales.update_layout(yaxis_title="Amount (₹ Lakhs)")
            st.plotly_chart(fig_sales, use_container_width=True)
        
        with col2:
            # Stack GST components
            gst_components = gstr3b_data[['Month', 'IGST_Paid', 'CGST_Paid', 'SGST_Paid']]
            fig_gst = px.bar(
                gst_components.melt(id_vars=['Month'], value_name='Amount', var_name='GST Type'),
                x='Month',
                y='Amount',
                color='GST Type',
                title='GST Payment Breakdown',
                barmode='stack'
            )
            fig_gst.update_layout(yaxis_title="Amount (₹ Lakhs)")
            st.plotly_chart(fig_gst, use_container_width=True)
    
    with tab2:
        st.subheader("GSTR-2A Reconciliation")
        
        # Merge 3B and 2A data
        recon_data = pd.merge(gstr3b_data, gstr2a_data, on='Month')
        recon_data['ITC_Mismatch'] = recon_data['ITC_Availed'] - recon_data['ITC_Available']
        recon_data['Mismatch_Percent'] = (recon_data['ITC_Mismatch'] / recon_data['ITC_Available'] * 100).round(2)
        recon_data['Compliance_Rate'] = (recon_data['Compliant_Suppliers'] / recon_data['Supplier_Count'] * 100).round(2)
        
        st.markdown("### ITC Availability vs Availed")
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_itc = go.Figure()
            
            fig_itc.add_trace(go.Bar(
                name='ITC Available (2A)',
                x=recon_data['Month'],
                y=recon_data['ITC_Available'],
                marker_color='#2ecc71'
            ))
            
            fig_itc.add_trace(go.Bar(
                name='ITC Availed (3B)',
                x=recon_data['Month'],
                y=recon_data['ITC_Availed'],
                marker_color='#3498db'
            ))
            
            fig_itc.update_layout(
                title='ITC: Available vs Availed',
                barmode='group',
                yaxis_title='Amount (₹ Lakhs)'
            )
            st.plotly_chart(fig_itc, use_container_width=True)
        
        with col2:
            fig_compliance = px.line(
                recon_data,
                x='Month',
                y='Compliance_Rate',
                title='Supplier Compliance Rate',
                markers=True,
                color_discrete_sequence=['#e74c3c']
            )
            fig_compliance.add_hline(y=90, line_dash="dash", line_color="green", annotation_text="Good (>90%)")
            fig_compliance.add_hline(y=75, line_dash="dash", line_color="orange", annotation_text="Moderate")
            fig_compliance.update_layout(yaxis_title="Compliance %")
            st.plotly_chart(fig_compliance, use_container_width=True)
        
        # Detailed reconciliation table
        st.markdown("### Detailed Reconciliation")
        
        recon_display = recon_data[['Month', 'ITC_Available', 'ITC_Availed', 'ITC_Mismatch', 
                                   'Mismatch_Percent', 'Supplier_Count', 'Compliant_Suppliers', 
                                   'Compliance_Rate']].copy()
        recon_display.columns = ['Month', 'ITC Available', 'ITC Availed', 'Mismatch', 
                                'Mismatch %', 'Total Suppliers', 'Compliant', 'Compliance %']
        
        def color_mismatch(val):
            if isinstance(val, (int, float)):
                if abs(val) > 10:
                    return 'color: red; font-weight: bold'
                elif abs(val) > 5:
                    return 'color: orange'
                else:
                    return 'color: green'
            return ''
        
        st.dataframe(
            recon_display.style.applymap(color_mismatch, subset=['Mismatch', 'Mismatch %']),
            use_container_width=True,
            hide_index=True
        )
    
    with tab3:
        st.subheader("⚠️ Mismatch Analysis & Risk Flags")
        
        # Calculate risk metrics
        total_mismatch = recon_data['ITC_Mismatch'].abs().sum()
        avg_mismatch_pct = recon_data['Mismatch_Percent'].abs().mean()
        low_compliance_months = len(recon_data[recon_data['Compliance_Rate'] < 80])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Total ITC Mismatch",
                f"₹ {total_mismatch:.2f} Lakhs",
                delta="High Risk" if total_mismatch > 10 else "Acceptable"
            )
        
        with col2:
            st.metric(
                "Avg Mismatch %",
                f"{avg_mismatch_pct:.2f}%",
                delta="Warning" if avg_mismatch_pct > 5 else "Good"
            )
        
        with col3:
            st.metric(
                "Low Compliance Months",
                low_compliance_months,
                delta=f"{low_compliance_months} months < 80%"
            )
        
        # Risk flags
        st.markdown("### 🚩 Risk Flags Detected")
        
        risk_flags = []
        
        if total_mismatch > 15:
            risk_flags.append({
                'Risk': 'High ITC Mismatch',
                'Severity': 'Critical',
                'Description': f'Total mismatch of ₹ {total_mismatch:.2f} Lakhs exceeds threshold',
                'Action': 'Review all ITC claims and verify supplier filings'
            })
        
        if avg_mismatch_pct > 8:
            risk_flags.append({
                'Risk': 'Consistent Mismatch Pattern',
                'Severity': 'High',
                'Description': f'Average mismatch of {avg_mismatch_pct:.2f}% indicates systemic issues',
                'Action': 'Conduct detailed supplier-wise analysis'
            })
        
        if low_compliance_months > 2:
            risk_flags.append({
                'Risk': 'Supplier Non-Compliance',
                'Severity': 'Medium',
                'Description': f'{low_compliance_months} months with <80% supplier compliance',
                'Action': 'Engage with non-compliant suppliers or find alternatives'
            })
        
        # Check for inverted duty
        if (gstr3b_data['ITC_Availed'].mean() > gstr3b_data['Tax_Payable'].mean() * 2):
            risk_flags.append({
                'Risk': 'Inverted Duty Structure',
                'Severity': 'Medium',
                'Description': 'ITC consistently higher than output tax liability',
                'Action': 'Verify refund claims and business model'
            })
        
        if risk_flags:
            risk_df = pd.DataFrame(risk_flags)
            
            severity_colors = {
                'Critical': 'background-color: #ffcccc',
                'High': 'background-color: #ffe6cc',
                'Medium': 'background-color: #fff2cc',
                'Low': 'background-color: #e6ffe6'
            }
            
            st.dataframe(
                risk_df.style.applymap(lambda x: severity_colors.get(x, ''), subset=['Severity']),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.success("✅ No significant risk flags detected!")
    
    with tab4:
        st.subheader("📈 GST Trend Analysis")
        
        # Multi-month trends
        trend_data = recon_data.copy()
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_trend = go.Figure()
            
            fig_trend.add_trace(go.Scatter(
                x=trend_data['Month'],
                y=trend_data['Outward_Supplies'],
                mode='lines+markers',
                name='Sales',
                line=dict(color='#1f77b4', width=3)
            ))
            
            fig_trend.add_trace(go.Scatter(
                x=trend_data['Month'],
                y=trend_data['ITC_Availed'],
                mode='lines+markers',
                name='ITC Availed',
                line=dict(color='#2ecc71', width=3)
            ))
            
            fig_trend.update_layout(
                title='Sales vs ITC Trend',
                yaxis_title='Amount (₹ Lakhs)',
                hovermode='x unified'
            )
            st.plotly_chart(fig_trend, use_container_width=True)
        
        with col2:
            fig_tax_ratio = px.line(
                trend_data,
                x='Month',
                y='Mismatch_Percent',
                title='ITC Mismatch Percentage Trend',
                markers=True,
                color_discrete_sequence=['#e74c3c']
            )
            fig_tax_ratio.add_hline(y=0, line_dash="dash", line_color="gray")
            fig_tax_ratio.add_hline(y=5, line_dash="dash", line_color="orange", annotation_text="Warning")
            fig_tax_ratio.add_hline(y=-5, line_dash="dash", line_color="orange")
            fig_tax_ratio.update_layout(yaxis_title="Mismatch %")
            st.plotly_chart(fig_tax_ratio, use_container_width=True)
        
        # GSTIN-wise supplier analysis
        st.markdown("---")
        st.subheader("Top Suppliers by ITC")
        
        supplier_data = pd.DataFrame({
            'Supplier Name': [f'Supplier {i}' for i in range(1, 11)],
            'GSTIN': [f'27AA{chr(65+i)}CS{i}001Z5' for i in range(10)],
            'ITC Amount (₹ L)': np.random.uniform(5, 25, 10),
            'Compliance Status': np.random.choice(['Compliant', 'Non-Compliant', 'Partial'], 10, p=[0.6, 0.2, 0.2]),
            'Return Filed': np.random.choice(['Yes', 'No', 'Delayed'], 10, p=[0.7, 0.1, 0.2])
        })
        
        def color_status(val):
            if val == 'Compliant' or val == 'Yes':
                return 'color: green; font-weight: bold'
            elif val == 'Non-Compliant' or val == 'No':
                return 'color: red; font-weight: bold'
            else:
                return 'color: orange'
        
        st.dataframe(
            supplier_data.style.applymap(color_status, subset=['Compliance Status', 'Return Filed']),
            use_container_width=True,
            hide_index=True
        )
    
    # Export functionality
    st.markdown("---")
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        st.info("""
        **Key Insights:**
        - GSTR-2A reconciliation helps identify ITC mismatches
        - Low supplier compliance can delay your ITC claims
        - Consistent mismatches may trigger GST department notices
        - Maintain >90% supplier compliance for smooth operations
        """)
    
    with col2:
        csv_recon = recon_data.to_csv(index=False)
        st.download_button(
            label="📥 Download Reconciliation Report",
            data=csv_recon,
            file_name=f"gst_reconciliation_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    with col3:
        if st.button("🔄 Refresh Data"):
            st.rerun()
    
    # Footer
    st.markdown("""
    ---
    **Note**: This analysis is based on uploaded GSTR filings. For complete accuracy, 
    ensure both GSTR-3B and GSTR-2A/2B data are uploaded in the Data Ingestion module.
    
    **Regulatory Compliance**: As per GST Act, taxpayers should reconcile GSTR-3B with GSTR-2A 
    before filing to avoid ITC disallowance and penalties.
    """)

if __name__ == "__main__":
    main()
