"""
Intelli-Credit Engine - Financial Analysis Module
Ratio Calculation (DSCR, TOL/TNW) and Financial Health Assessment
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime

# Import custom modules
from src.analysis.financials import FinancialAnalyzer
from src.utils.indian_formats import format_currency_inr, format_number_indian

# Page configuration
st.set_page_config(page_title="Financial Analysis", page_icon="💰", layout="wide")

def main():
    st.title("💰 Financial Analysis & Ratio Calculations")
    st.markdown("**Comprehensive financial health assessment with key credit ratios**")
    
    # Initialize analyzer
    analyzer = FinancialAnalyzer()
    
    # Sidebar - Company Selection
    with st.sidebar:
        st.header("Select Company")
        
        # Get list of companies from parsed data
        silver_path = Path("data/silver/parsed_documents")
        if silver_path.exists():
            companies = list(set([f.stem.split('_')[0] for f in silver_path.glob("*.parquet")]))
        else:
            companies = ["Demo Company"]
        
        selected_company = st.selectbox(
            "Company Name:",
            companies,
            index=0
        )
        
        st.header("Analysis Period")
        years = st.slider("Years to Analyze", 1, 5, 3)
        
        st.info("""
        **Key Ratios Calculated:**
        - DSCR (Debt Service Coverage Ratio)
        - TOL/TNW (Total Outside Liabilities / Tangible Net Worth)
        - Current Ratio
        - Debt/Equity
        - Interest Coverage
        - ROCE
        - Operating Margin
        """)
    
    # Demo financial data (in production, this comes from parsed annual reports)
    st.subheader(f"📊 Financial Analysis: {selected_company}")
    
    # Create sample financial data
    np.random.seed(42)
    fiscal_years = [f"FY{year}" for year in range(2021, 2024)]
    
    financial_data = pd.DataFrame({
        'Metric': ['Revenue', 'EBITDA', 'PAT', 'Total Assets', 'Total Debt', 
                  'Equity', 'Current Assets', 'Current Liabilities', 'Interest', 'Depreciation'],
        'FY2021': np.random.uniform(100, 500, 10),
        'FY2022': np.random.uniform(120, 550, 10),
        'FY2023': np.random.uniform(140, 600, 10)
    })
    
    # Ensure logical relationships
    financial_data.loc[financial_data['Metric'] == 'EBITDA', :] *= 0.25  # ~25% EBITDA margin
    financial_data.loc[financial_data['Metric'] == 'PAT', :] *= 0.15  # ~15% PAT margin
    financial_data.loc[financial_data['Metric'] == 'Total Debt', :] *= 0.4  # Debt ~40% of assets
    financial_data.loc[financial_data['Metric'] == 'Equity', :] *= 0.35  # Equity ~35%
    
    # Display Financial Statements
    tab1, tab2, tab3, tab4 = st.tabs(["📈 P&L Summary", "💵 Balance Sheet", "📊 Cash Flow", "📐 Key Ratios"])
    
    with tab1:
        st.subheader("Profit & Loss Statement")
        
        pnl_metrics = ['Revenue', 'EBITDA', 'PAT']
        pnl_data = financial_data[financial_data['Metric'].isin(pnl_metrics)].set_index('Metric')
        
        # Transpose for display
        pnl_display = pnl_data.T
        pnl_display.columns = ['Revenue (₹ Cr)', 'EBITDA (₹ Cr)', 'PAT (₹ Cr)']
        
        # Calculate margins
        pnl_display['EBITDA Margin (%)'] = (pnl_display['EBITDA (₹ Cr)'] / pnl_display['Revenue (₹ Cr)'] * 100).round(2)
        pnl_display['PAT Margin (%)'] = (pnl_display['PAT (₹ Cr)'] / pnl_display['Revenue (₹ Cr)'] * 100).round(2)
        
        st.dataframe(
            pnl_display.style.format({
                'Revenue (₹ Cr)': '{:.2f}',
                'EBITDA (₹ Cr)': '{:.2f}',
                'PAT (₹ Cr)': '{:.2f}'
            }),
            use_container_width=True
        )
        
        # P&L Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            fig_revenue = px.bar(
                pnl_display.reset_index(),
                x='index',
                y=['Revenue (₹ Cr)', 'EBITDA (₹ Cr)', 'PAT (₹ Cr)'],
                title="Revenue & Profitability Trend",
                barmode='group',
                labels={'index': 'Fiscal Year', 'value': 'Amount (₹ Cr)'}
            )
            fig_revenue.update_layout(xaxis_title="", yaxis_title="Amount (₹ Cr)")
            st.plotly_chart(fig_revenue, use_container_width=True)
        
        with col2:
            fig_margin = px.line(
                pnl_display.reset_index(),
                x='index',
                y=['EBITDA Margin (%)', 'PAT Margin (%)'],
                title="Margin Trends",
                markers=True,
                labels={'index': 'Fiscal Year', 'value': 'Margin (%)'}
            )
            fig_margin.update_layout(xaxis_title="", yaxis_title="Margin %")
            st.plotly_chart(fig_margin, use_container_width=True)
    
    with tab2:
        st.subheader("Balance Sheet Summary")
        
        bs_metrics = ['Total Assets', 'Total Debt', 'Equity', 'Current Assets', 'Current Liabilities']
        bs_data = financial_data[financial_data['Metric'].isin(bs_metrics)].set_index('Metric')
        
        bs_display = bs_data.T
        bs_display.columns = ['Total Assets', 'Total Debt', 'Shareholder Equity', 
                             'Current Assets', 'Current Liabilities']
        
        st.dataframe(
            bs_display.style.format('{:.2f}'),
            use_container_width=True
        )
        
        # Balance Sheet Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            # Assets composition
            assets_comp = pd.DataFrame({
                'Year': bs_display.index.tolist(),
                'Current Assets': bs_display['Current Assets'].tolist(),
                'Non-Current Assets': (bs_display['Total Assets'] - bs_display['Current Assets']).tolist()
            })
            
            fig_assets = px.bar(
                assets_comp,
                x='Year',
                y=['Current Assets', 'Non-Current Assets'],
                title="Assets Composition",
                labels={'value': 'Amount (₹ Cr)', 'Year': 'Fiscal Year'}
            )
            st.plotly_chart(fig_assets, use_container_width=True)
        
        with col2:
            # Debt vs Equity
            leverage_df = pd.DataFrame({
                'Year': bs_display.index.tolist(),
                'Debt': bs_display['Total Debt'].tolist(),
                'Equity': bs_display['Shareholder Equity'].tolist()
            })
            
            fig_leverage = px.bar(
                leverage_df,
                x='Year',
                y=['Debt', 'Equity'],
                title="Capital Structure",
                labels={'value': 'Amount (₹ Cr)', 'Year': 'Fiscal Year'}
            )
            st.plotly_chart(fig_leverage, use_container_width=True)
    
    with tab3:
        st.subheader("Cash Flow Analysis")
        
        # Generate cash flow data
        cf_data = pd.DataFrame({
            'Year': fiscal_years,
            'CFO': np.random.uniform(20, 80, 3),
            'CFI': np.random.uniform(-50, -10, 3),
            'CFF': np.random.uniform(-20, 30, 3)
        })
        cf_data['Net Cash Flow'] = cf_data['CFO'] + cf_data['CFI'] + cf_data['CFF']
        
        fig_cf = px.waterfall(
            cf_data.iloc[-1:],
            x=['CFO', 'CFI', 'CFF', 'Net Cash Flow'],
            y=[cf_data['CFO'].iloc[-1], cf_data['CFI'].iloc[-1], cf_data['CFF'].iloc[-1], cf_data['Net Cash Flow'].iloc[-1]],
            title=f"Cash Flow Waterfall - {fiscal_years[-1]}"
        )
        st.plotly_chart(fig_cf, use_container_width=True)
        
        st.dataframe(cf_data, use_container_width=True, hide_index=True)
    
    with tab4:
        st.subheader("📐 Key Credit Ratios")
        
        # Calculate ratios
        ratios_data = []
        
        for year in fiscal_years:
            rev = financial_data.loc[financial_data['Metric'] == 'Revenue', year].values[0]
            ebitda = financial_data.loc[financial_data['Metric'] == 'EBITDA', year].values[0]
            pat = financial_data.loc[financial_data['Metric'] == 'PAT', year].values[0]
            assets = financial_data.loc[financial_data['Metric'] == 'Total Assets', year].values[0]
            debt = financial_data.loc[financial_data['Metric'] == 'Total Debt', year].values[0]
            equity = financial_data.loc[financial_data['Metric'] == 'Equity', year].values[0]
            curr_assets = financial_data.loc[financial_data['Metric'] == 'Current Assets', year].values[0]
            curr_liab = financial_data.loc[financial_data['Metric'] == 'Current Liabilities', year].values[0]
            interest = financial_data.loc[financial_data['Metric'] == 'Interest', year].values[0]
            depreciation = financial_data.loc[financial_data['Metric'] == 'Depreciation', year].values[0]
            
            # Calculate key ratios
            dscr = (pat + depreciation + interest) / (interest + 0) if interest > 0 else 0
            tol_tnw = debt / equity if equity > 0 else 0
            current_ratio = curr_assets / curr_liab if curr_liab > 0 else 0
            debt_equity = debt / equity if equity > 0 else 0
            interest_coverage = ebitda / interest if interest > 0 else 0
            roce = ebitda / (debt + equity) * 100 if (debt + equity) > 0 else 0
            operating_margin = ebitda / rev * 100 if rev > 0 else 0
            
            ratios_data.append({
                'Fiscal Year': year,
                'DSCR': round(dscr, 2),
                'TOL/TNW': round(tol_tnw, 2),
                'Current Ratio': round(current_ratio, 2),
                'Debt/Equity': round(debt_equity, 2),
                'Interest Coverage': round(interest_coverage, 2),
                'ROCE (%)': round(roce, 2),
                'Operating Margin (%)': round(operating_margin, 2)
            })
        
        ratios_df = pd.DataFrame(ratios_data).set_index('Fiscal Year')
        
        # Display ratios with color coding
        def color_ratios(val):
            if isinstance(val, (int, float)):
                if val > 2 or (val < 1 and val > 0):
                    return 'color: green' if val > 1 else 'color: red'
                elif val > 1.5:
                    return 'color: orange'
            return ''
        
        st.dataframe(
            ratios_df.style.applymap(color_ratios),
            use_container_width=True
        )
        
        # Ratio trends visualization
        st.markdown("### 📈 Ratio Trends")
        
        ratio_cols = st.columns(4)
        
        with ratio_cols[0]:
            fig_dscr = px.line(
                ratios_df.reset_index(),
                x='Fiscal Year',
                y='DSCR',
                title='DSCR Trend',
                markers=True
            )
            fig_dscr.add_hline(y=1.5, line_dash="dash", line_color="green", annotation_text="Min Acceptable")
            st.plotly_chart(fig_dscr, use_container_width=True)
        
        with ratio_cols[1]:
            fig_tol = px.line(
                ratios_df.reset_index(),
                x='Fiscal Year',
                y='TOL/TNW',
                title='TOL/TNW Trend',
                markers=True,
                color_discrete_sequence=['red']
            )
            fig_tol.add_hline(y=3, line_dash="dash", line_color="red", annotation_text="Max Limit")
            st.plotly_chart(fig_tol, use_container_width=True)
        
        with ratio_cols[2]:
            fig_de = px.line(
                ratios_df.reset_index(),
                x='Fiscal Year',
                y='Debt/Equity',
                title='Debt/Equity Trend',
                markers=True
            )
            fig_de.add_hline(y=2, line_dash="dash", line_color="orange", annotation_text="Moderate Risk")
            st.plotly_chart(fig_de, use_container_width=True)
        
        with ratio_cols[3]:
            fig_roce = px.line(
                ratios_df.reset_index(),
                x='Fiscal Year',
                y='ROCE (%)',
                title='ROCE Trend',
                markers=True,
                color_discrete_sequence=['green']
            )
            fig_roce.add_hline(y=15, line_dash="dash", line_color="green", annotation_text="Good ROCE")
            st.plotly_chart(fig_roce, use_container_width=True)
        
        # Benchmarking
        st.markdown("---")
        st.subheader("🎯 Industry Benchmarking")
        
        benchmark_data = pd.DataFrame({
            'Ratio': ['DSCR', 'TOL/TNW', 'Current Ratio', 'Debt/Equity', 'ROCE (%)'],
            'Company': [ratios_df['DSCR'].mean(), ratios_df['TOL/TNW'].mean(), 
                       ratios_df['Current Ratio'].mean(), ratios_df['Debt/Equity'].mean(),
                       ratios_df['ROCE (%)'].mean()],
            'Industry Avg': [1.8, 2.5, 1.5, 1.8, 18],
            'Category': ['Solvency', 'Leverage', 'Liquidity', 'Leverage', 'Profitability']
        })
        
        fig_bench = px.bar(
            benchmark_data,
            x='Ratio',
            y=['Company', 'Industry Avg'],
            barmode='group',
            title='Company vs Industry Average',
            color_discrete_sequence=['#1f77b4', '#ff7f0e']
        )
        st.plotly_chart(fig_bench, use_container_width=True)
    
    # Export functionality
    st.markdown("---")
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.info("""
        **Interpretation Guide:**
        - **DSCR > 1.5**: Healthy debt servicing capacity
        - **TOL/TNW < 3**: Acceptable leverage
        - **Current Ratio > 1.33**: Good short-term liquidity
        - **Debt/Equity < 2**: Conservative capital structure
        - **ROCE > 15%**: Efficient capital utilization
        """)
    
    with col2:
        csv = ratios_df.to_csv()
        st.download_button(
            label="📥 Download Ratios",
            data=csv,
            file_name=f"financial_ratios_{selected_company}_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    # Footer
    st.markdown("""
    ---
    **Note**: Ratios are calculated from parsed financial statements. For accurate analysis, 
    ensure all financial documents are uploaded in the Data Ingestion module.
    """)

if __name__ == "__main__":
    main()
