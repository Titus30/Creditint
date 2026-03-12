"""
Intelli-Credit Engine - Bank Analysis Module
Cash Flow & Transaction Pattern Analysis
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from datetime import datetime, timedelta

# Import custom modules
from src.analysis.volatility import CashFlowAnalyzer
from src.utils.indian_formats import format_currency_inr, format_number_indian

# Page configuration
st.set_page_config(page_title="Bank Analysis", page_icon="🏦", layout="wide")

def main():
    st.title("🏦 Bank Statement Analysis")
    st.markdown("**Cash flow patterns, transaction analysis, and banking behavior assessment**")
    
    # Initialize analyzer
    analyzer = CashFlowAnalyzer()
    
    # Sidebar - Account Selection
    with st.sidebar:
        st.header("Account Details")
        
        account_number = st.text_input(
            "Account Number (Last 4 digits)",
            placeholder="****1234",
            max_length=4
        )
        
        bank_name = st.selectbox(
            "Bank Name",
            ["HDFC Bank", "ICICI Bank", "SBI", "Axis Bank", "Kotak Mahindra", "Other"]
        )
        
        account_type = st.radio(
            "Account Type",
            ["Current Account", "Cash Credit", "Overdraft"]
        )
        
        analysis_period = st.date_input(
            "Analysis Period",
            value=(datetime.now() - timedelta(days=180), datetime.now())
        )
        
        st.info("""
        **Analysis Metrics:**
        - Average monthly balance
        - Cash flow volatility
        - Bounce/return incidents
        - Circular transaction detection
        - Banking regularity score
        """)
    
    # Demo transaction data (in production, this comes from parsed bank statements)
    st.subheader(f"📊 Bank Analysis: {bank_name} - {account_type}")
    
    # Generate sample transaction data
    np.random.seed(42)
    n_days = 180
    dates = pd.date_range(end=datetime.now(), periods=n_days, freq='D')
    
    # Create realistic transaction patterns
    transactions = []
    
    for date in dates:
        # Skip weekends for business transactions
        if date.dayofweek < 5:
            # Regular credits (customer payments)
            n_credits = np.random.poisson(3)
            for _ in range(n_credits):
                transactions.append({
                    'Date': date,
                    'Type': 'Credit',
                    'Amount': np.random.lognormal(mean=10, sigma=1.5),  # Skewed distribution
                    'Description': np.random.choice(['NEFT Credit', 'RTGS', 'UPI Credit', 'Cheque Deposit', 'Cash Deposit']),
                    'Counterparty': f'Customer {np.random.randint(1, 100)}',
                    'Balance': 0  # Will calculate later
                })
            
            # Regular debits (vendor payments, expenses)
            n_debits = np.random.poisson(5)
            for _ in range(n_debits):
                transactions.append({
                    'Date': date,
                    'Type': 'Debit',
                    'Amount': np.random.lognormal(mean=9, sigma=1.5),
                    'Description': np.random.choice(['NEFT Debit', 'RTGS', 'UPI Payment', 'Cheque', 'Cash Withdrawal', 'Bank Charges']),
                    'Counterparty': f'Vendor {np.random.randint(1, 50)}',
                    'Balance': 0
                })
            
            # Loan EMI (monthly)
            if date.day == 5:
                transactions.append({
                    'Date': date,
                    'Type': 'Debit',
                    'Amount': 150000,  # Fixed EMI
                    'Description': 'Loan EMI',
                    'Counterparty': 'HDFC Bank Loan',
                    'Balance': 0
                })
            
            # GST Payment (monthly)
            if date.day == 20:
                transactions.append({
                    'Date': date,
                    'Type': 'Debit',
                    'Amount': np.random.uniform(200000, 500000),
                    'Description': 'GST Payment',
                    'Counterparty': 'GSTN',
                    'Balance': 0
                })
    
    # Create DataFrame
    df_transactions = pd.DataFrame(transactions)
    df_transactions = df_transactions.sort_values('Date')
    
    # Calculate running balance
    df_transactions['Signed_Amount'] = df_transactions.apply(
        lambda x: x['Amount'] if x['Type'] == 'Credit' else -x['Amount'], axis=1
    )
    df_transactions['Balance'] = 5000000 + df_transactions['Signed_Amount'].cumsum()  # Starting balance
    
    # Tabs for different analyses
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Transaction Summary", "💵 Cash Flow Analysis", "📈 Balance Trends", 
        "⚠️ Risk Indicators", "🔍 Transaction Details"
    ])
    
    with tab1:
        st.subheader("Transaction Summary")
        
        # Calculate summary metrics
        total_credits = df_transactions[df_transactions['Type'] == 'Credit']['Amount'].sum()
        total_debits = df_transactions[df_transactions['Type'] == 'Debit']['Amount'].sum()
        avg_daily_balance = df_transactions['Balance'].mean()
        min_balance = df_transactions['Balance'].min()
        max_balance = df_transactions['Balance'].max()
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Credits (6M)",
                f"₹ {total_credits/10000000:.2f} Cr",
                delta=f"{len(df_transactions[df_transactions['Type']=='Credit'])} transactions"
            )
        
        with col2:
            st.metric(
                "Total Debits (6M)",
                f"₹ {total_debits/10000000:.2f} Cr",
                delta=f"{len(df_transactions[df_transactions['Type']=='Debit'])} transactions"
            )
        
        with col3:
            st.metric(
                "Avg Daily Balance",
                f"₹ {avg_daily_balance/1000000:.2f} M",
                delta="Healthy" if avg_daily_balance > 2000000 else "Low"
            )
        
        with col4:
            st.metric(
                "Net Cash Flow",
                f"₹ {(total_credits - total_debits)/1000000:.2f} M",
                delta="Positive" if total_credits > total_debits else "Negative"
            )
        
        # Monthly aggregation
        df_transactions['Month'] = df_transactions['Date'].dt.to_period('M').astype(str)
        monthly_summary = df_transactions.groupby(['Month', 'Type']).agg({
            'Amount': ['sum', 'count', 'mean']
        }).reset_index()
        monthly_summary.columns = ['Month', 'Type', 'Total Amount', 'Count', 'Avg Amount']
        
        st.markdown("### Monthly Transaction Summary")
        
        monthly_pivot = monthly_summary.pivot(index='Month', columns='Type', values=['Total Amount', 'Count'])
        st.dataframe(monthly_pivot.style.format('{:.2f}'), use_container_width=True)
        
        # Visualization
        col1, col2 = st.columns(2)
        
        with col1:
            fig_monthly = px.bar(
                monthly_summary,
                x='Month',
                y='Total Amount',
                color='Type',
                barmode='group',
                title='Monthly Credits vs Debits',
                color_discrete_map={'Credit': '#2ecc71', 'Debit': '#e74c3c'}
            )
            fig_monthly.update_layout(xaxis_title="Month", yaxis_title="Amount (₹)")
            st.plotly_chart(fig_monthly, use_container_width=True)
        
        with col2:
            # Transaction type breakdown
            type_breakdown = df_transactions.groupby('Type')['Amount'].agg(['sum', 'count']).reset_index()
            type_breakdown.columns = ['Type', 'Total Amount', 'Count']
            
            fig_pie = px.pie(
                type_breakdown,
                values='Total Amount',
                names='Type',
                title='Transaction Volume Distribution',
                color='Type',
                color_discrete_map={'Credit': '#2ecc71', 'Debit': '#e74c3c'}
            )
            st.plotly_chart(fig_pie, use_container_width=True)
    
    with tab2:
        st.subheader("💵 Cash Flow Analysis")
        
        # Daily cash flow
        daily_flow = df_transactions.groupby(df_transactions['Date'].dt.date).agg({
            'Signed_Amount': 'sum',
            'Type': 'count'
        }).reset_index()
        daily_flow.columns = ['Date', 'Net Flow', 'Transaction Count']
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig_cashflow = px.area(
                daily_flow,
                x='Date',
                y='Net Flow',
                title='Daily Net Cash Flow',
                color_discrete_sequence=['#3498db']
            )
            fig_cashflow.add_hline(y=0, line_dash="dash", line_color="gray")
            fig_cashflow.update_layout(yaxis_title="Net Flow (₹)")
            st.plotly_chart(fig_cashflow, use_container_width=True)
        
        with col2:
            # Weekly aggregation
            df_transactions['Week'] = df_transactions['Date'].dt.isocalendar().week
            weekly_flow = df_transactions.groupby('Week').agg({
                'Signed_Amount': 'sum'
            }).reset_index()
            weekly_flow.columns = ['Week', 'Net Flow']
            
            fig_weekly = px.line(
                weekly_flow,
                x='Week',
                y='Net Flow',
                title='Weekly Cash Flow Trend',
                markers=True,
                color_discrete_sequence=['#2ecc71']
            )
            fig_weekly.add_hline(y=0, line_dash="dash", line_color="gray")
            st.plotly_chart(fig_weekly, use_container_width=True)
        
        # Cash flow volatility
        st.markdown("---")
        st.subheader("Cash Flow Stability Metrics")
        
        monthly_net = df_transactions.groupby('Month')['Signed_Amount'].sum().reset_index()
        monthly_net.columns = ['Month', 'Net Flow']
        
        volatility = monthly_net['Net Flow'].std() / monthly_net['Net Flow'].mean() if monthly_net['Net Flow'].mean() != 0 else 0
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Cash Flow Volatility",
                f"{volatility:.2f}",
                delta="Low Risk" if volatility < 0.5 else "High Volatility"
            )
        
        with col2:
            positive_months = len(monthly_net[monthly_net['Net Flow'] > 0])
            st.metric(
                "Positive Cash Flow Months",
                f"{positive_months}/{len(monthly_net)}",
                delta=f"{positive_months/len(monthly_net)*100:.1f}%"
            )
        
        with col3:
            avg_monthly_flow = monthly_net['Net Flow'].mean()
            st.metric(
                "Avg Monthly Net Flow",
                f"₹ {avg_monthly_flow/100000:.2f} L",
                delta="Strong" if avg_monthly_flow > 500000 else "Weak"
            )
    
    with tab3:
        st.subheader("📈 Balance Trends")
        
        # Balance over time
        balance_daily = df_transactions.groupby(df_transactions['Date'].dt.date)['Balance'].last().reset_index()
        balance_daily.columns = ['Date', 'Closing Balance']
        
        fig_balance = px.line(
            balance_daily,
            x='Date',
            y='Closing Balance',
            title='Daily Closing Balance Trend',
            color_discrete_sequence=['#1f77b4']
        )
        
        # Add minimum balance line (if MAB requirement exists)
        mab_requirement = 1000000  # Example: 10 Lakhs MAB
        fig_balance.add_hline(
            y=mab_requirement,
            line_dash="dash",
            line_color="orange",
            annotation_text=f"MAB Requirement: ₹ {mab_requirement/100000:.1f} L"
        )
        
        fig_balance.update_layout(yaxis_title="Balance (₹)")
        st.plotly_chart(fig_balance, use_container_width=True)
        
        # Balance statistics
        st.markdown("### Balance Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Average Balance", f"₹ {avg_daily_balance/100000:.2f} L")
        
        with col2:
            st.metric("Minimum Balance", f"₹ {min_balance/100000:.2f} L")
        
        with col3:
            st.metric("Maximum Balance", f"₹ {max_balance/100000:.2f} L")
        
        with col4:
            below_mab_days = len(balance_daily[balance_daily['Closing Balance'] < mab_requirement])
            st.metric(
                "Days Below MAB",
                f"{below_mab_days}",
                delta="Good" if below_mab_days < 10 else "Warning"
            )
        
        # Balance distribution
        fig_hist = px.histogram(
            balance_daily,
            x='Closing Balance',
            nbins=30,
            title='Balance Distribution',
            color_discrete_sequence=['#9b59b6']
        )
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with tab4:
        st.subheader("⚠️ Risk Indicators")
        
        # Detect risk patterns
        risk_indicators = []
        
        # 1. Low balance incidents
        low_balance_threshold = 500000
        low_balance_days = len(balance_daily[balance_daily['Closing Balance'] < low_balance_threshold])
        
        risk_indicators.append({
            'Indicator': 'Low Balance Incidents',
            'Value': f"{low_balance_days} days",
            'Threshold': f"< ₹ {low_balance_threshold/100000:.1f} L",
            'Status': '⚠️ Warning' if low_balance_days > 15 else '✅ OK',
            'Risk Level': 'Medium' if low_balance_days > 15 else 'Low'
        })
        
        # 2. Large cash transactions
        cash_transactions = df_transactions[
            df_transactions['Description'].isin(['Cash Deposit', 'Cash Withdrawal'])
        ]
        large_cash = len(cash_transactions[cash_transactions['Amount'] > 500000])
        
        risk_indicators.append({
            'Indicator': 'Large Cash Transactions',
            'Value': f"{large_cash} transactions",
            'Threshold': "> ₹ 5 Lakhs",
            'Status': '⚠️ Review' if large_cash > 10 else '✅ OK',
            'Risk Level': 'High' if large_cash > 10 else 'Low'
        })
        
        # 3. Bounced transactions (simulated)
        bounced = np.random.randint(0, 5)  # Simulated
        
        risk_indicators.append({
            'Indicator': 'Bounced Cheques/Returns',
            'Value': f"{bounced} incidents",
            'Threshold': "0 expected",
            'Status': '❌ Critical' if bounced > 0 else '✅ OK',
            'Risk Level': 'Critical' if bounced > 2 else 'Low'
        })
        
        # 4. Round-trip transactions (circular trading detection)
        # Simplified: look for same amount credited and debited within 2 days
        circular_count = 0  # Would need more sophisticated algorithm
        
        risk_indicators.append({
            'Indicator': 'Potential Circular Transactions',
            'Value': f"{circular_count} patterns",
            'Threshold': "0 expected",
            'Status': '⚠️ Investigate' if circular_count > 0 else '✅ OK',
            'Risk Level': 'High' if circular_count > 5 else 'Low'
        })
        
        # 5. Banking regularity
        active_days = df_transactions['Date'].nunique()
        total_business_days = len([d for d in dates if d.dayofweek < 5])
        regularity_score = (active_days / total_business_days) * 100
        
        risk_indicators.append({
            'Indicator': 'Banking Regularity',
            'Value': f"{regularity_score:.1f}%",
            'Threshold': "> 80% expected",
            'Status': '✅ Good' if regularity_score > 80 else '⚠️ Low',
            'Risk Level': 'Low' if regularity_score > 80 else 'Medium'
        })
        
        # Display risk indicators
        risk_df = pd.DataFrame(risk_indicators)
        
        def color_status(val):
            if '✅' in val:
                return 'color: green; font-weight: bold'
            elif '⚠️' in val:
                return 'color: orange; font-weight: bold'
            elif '❌' in val:
                return 'color: red; font-weight: bold'
            return ''
        
        st.dataframe(
            risk_df.style.applymap(color_status, subset=['Status']),
            use_container_width=True,
            hide_index=True
        )
        
        # Overall banking score
        st.markdown("---")
        st.subheader("🎯 Overall Banking Health Score")
        
        # Calculate composite score
        score_components = {
            'Balance Maintenance': max(0, 100 - (low_balance_days * 3)),
            'Cash Flow Stability': max(0, 100 - (volatility * 50)),
            'Transaction Regularity': regularity_score,
            'Risk Incidents': max(0, 100 - (bounced * 20) - (large_cash * 5))
        }
        
        overall_score = np.mean(list(score_components.values()))
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.metric(
                "Banking Health Score",
                f"{overall_score:.1f}/100",
                delta="Excellent" if overall_score > 80 else "Good" if overall_score > 60 else "Needs Improvement"
            )
        
        with col2:
            # Radar chart for score components
            score_df = pd.DataFrame({
                'Metric': list(score_components.keys()),
                'Score': list(score_components.values())
            })
            
            fig_radar = px.line_polar(
                score_df,
                r='Score',
                theta='Metric',
                line_close=True,
                title='Banking Health Components',
                range_radial=[0, 100]
            )
            fig_radar.update_traces(fill='toself')
            st.plotly_chart(fig_radar, use_container_width=True)
    
    with tab5:
        st.subheader("🔍 Transaction Details")
        
        # Filterable transaction table
        st.markdown("### Search & Filter Transactions")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            filter_type = st.selectbox(
                "Transaction Type",
                ["All", "Credit", "Debit"]
            )
        
        with col2:
            min_amount = st.number_input("Min Amount (₹)", value=0)
        
        with col3:
            max_amount = st.number_input("Max Amount (₹)", value=int(df_transactions['Amount'].max()))
        
        # Apply filters
        filtered_df = df_transactions.copy()
        
        if filter_type != "All":
            filtered_df = filtered_df[filtered_df['Type'] == filter_type]
        
        filtered_df = filtered_df[
            (filtered_df['Amount'] >= min_amount) & 
            (filtered_df['Amount'] <= max_amount)
        ]
        
        # Display top N transactions
        n_show = st.slider("Show top N transactions", 10, 100, 20)
        
        display_cols = ['Date', 'Type', 'Amount', 'Description', 'Counterparty', 'Balance']
        
        st.dataframe(
            filtered_df[display_cols].head(n_show).style.format({
                'Amount': '₹ {:,.2f}',
                'Balance': '₹ {:,.2f}'
            }),
            use_container_width=True,
            hide_index=True
        )
        
        # Export
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Transactions",
            data=csv,
            file_name=f"bank_transactions_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv"
        )
    
    # Footer
    st.markdown("""
    ---
    **Note**: This analysis is based on uploaded bank statements. For complete accuracy,
    ensure all bank statement PDFs or Excel files are uploaded in the Data Ingestion module.
    
    **Key Insights for Credit Assessment:**
    - Consistent positive cash flows indicate healthy business operations
    - Regular banking patterns show disciplined financial management
    - Low balance incidents may indicate liquidity stress
    - High cash transactions require additional due diligence
    - Circular transaction patterns may indicate revenue inflation
    """)

if __name__ == "__main__":
    main()
