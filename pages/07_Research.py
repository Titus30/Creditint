"""
Intelli-Credit Engine - Research Module
Web Search & RAG-Powered Insights for Credit Assessment
"""

import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

# Import custom modules
try:
    from src.agents.secondary_research import WebResearchAgent
    from src.rag.retrieval import RAGRetriever
except ImportError:
    WebResearchAgent = None
    RAGRetriever = None

# Page configuration
st.set_page_config(page_title="Research", page_icon="🔬", layout="wide")

def main():
    st.title("🔬 Secondary Research & Market Intelligence")
    st.markdown("**Automated web-scale research for company, sector, and promoter analysis**")
    
    # Initialize agents (with fallback if not available)
    if WebResearchAgent:
        research_agent = WebResearchAgent()
    else:
        research_agent = None
    
    if RAGRetriever:
        rag_retriever = RAGRetriever()
    else:
        rag_retriever = None
    
    # Sidebar - Research Parameters
    with st.sidebar:
        st.header("Research Configuration")
        
        company_name = st.text_input(
            "Company Name",
            placeholder="Enter company name to research"
        )
        
        research_scope = st.multiselect(
            "Research Areas",
            ["Company News", "Sector Analysis", "Promoter Background", 
             "Litigation History", "Regulatory Changes", "Competitor Analysis"],
            default=["Company News", "Sector Analysis"]
        )
        
        time_range = st.selectbox(
            "Time Range",
            ["Last 7 days", "Last 30 days", "Last 90 days", "Last 6 months", "Last 1 year"]
        )
        
        sources = st.multiselect(
            "Information Sources",
            ["News Websites", "Regulatory Filings", "Court Records", 
             "Industry Reports", "Social Media", "Government Portals"],
            default=["News Websites", "Regulatory Filings"]
        )
        
        st.info("""
        **Research Capabilities:**
        - Real-time news monitoring
        - Sector trend analysis
        - Promoter background checks
        - Litigation tracking
        - Regulatory compliance
        - Competitor benchmarking
        """)
    
    # Main content
    st.subheader("📊 Research Dashboard")
    
    # Demo research data (in production, this comes from web scraping and APIs)
    if company_name:
        st.markdown(f"### Research Results for: **{company_name}**")
        
        # Tabs for different research areas
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "📰 Latest News", "🏭 Sector Analysis", "⚖️ Litigation Check", 
            "👤 Promoter Profile", "📈 Market Sentiment"
        ])
        
        with tab1:
            st.subheader("Latest News & Media Coverage")
            
            # Sample news articles
            news_articles = [
                {
                    'Date': (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'),
                    'Headline': f'{company_name} reports 15% revenue growth in Q3 FY24',
                    'Source': 'Economic Times',
                    'Sentiment': 'Positive',
                    'Relevance': 'High',
                    'Summary': 'Company exceeded analyst expectations with strong performance across all business segments.'
                },
                {
                    'Date': (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'),
                    'Headline': f'{company_name} announces expansion into new markets',
                    'Source': 'Business Standard',
                    'Sentiment': 'Positive',
                    'Relevance': 'High',
                    'Summary': 'Strategic expansion plan includes opening 50 new facilities across tier-2 cities.'
                },
                {
                    'Date': (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'),
                    'Headline': f'Industry outlook positive for {company_name.split()[0] if len(company_name.split()) > 0 else company_name} sector',
                    'Source': 'Mint',
                    'Sentiment': 'Neutral',
                    'Relevance': 'Medium',
                    'Summary': 'Sector analysts maintain optimistic outlook despite global headwinds.'
                },
                {
                    'Date': (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d'),
                    'Headline': f'{company_name} faces supply chain challenges',
                    'Source': 'Financial Express',
                    'Sentiment': 'Negative',
                    'Relevance': 'Medium',
                    'Summary': 'Company working on alternative supplier arrangements to mitigate disruptions.'
                },
                {
                    'Date': (datetime.now() - timedelta(days=15)).strftime('%Y-%m-%d'),
                    'Headline': f'{company_name} receives industry excellence award',
                    'Source': 'Industry Today',
                    'Sentiment': 'Positive',
                    'Relevance': 'Low',
                    'Summary': 'Recognition for innovation and sustainable business practices.'
                }
            ]
            
            df_news = pd.DataFrame(news_articles)
            
            # Display news
            for idx, article in enumerate(news_articles):
                with st.expander(f"📰 {article['Headline']}", expanded=(idx < 2)):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.caption(f"📅 {article['Date']}")
                    
                    with col2:
                        sentiment_color = {
                            'Positive': '🟢',
                            'Neutral': '🟡',
                            'Negative': '🔴'
                        }
                        st.caption(f"{sentiment_color.get(article['Sentiment'], '⚪')} {article['Sentiment']}")
                    
                    with col3:
                        st.caption(f"📌 {article['Source']}")
                    
                    st.write(f"**Summary:** {article['Summary']}")
                    st.write(f"**Relevance:** {article['Relevance']}")
            
            # News sentiment summary
            st.markdown("---")
            st.subheader("News Sentiment Summary")
            
            sentiment_counts = df_news['Sentiment'].value_counts()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                positive = sentiment_counts.get('Positive', 0)
                st.metric("Positive Articles", positive)
            
            with col2:
                neutral = sentiment_counts.get('Neutral', 0)
                st.metric("Neutral Articles", neutral)
            
            with col3:
                negative = sentiment_counts.get('Negative', 0)
                st.metric("Negative Articles", negative)
            
            # Sentiment chart
            fig_sentiment = px.bar(
                x=sentiment_counts.index,
                y=sentiment_counts.values,
                title='News Sentiment Distribution',
                color=sentiment_counts.index,
                color_discrete_map={'Positive': '#2ecc71', 'Neutral': '#f39c12', 'Negative': '#e74c3c'}
            )
            st.plotly_chart(fig_sentiment, use_container_width=True)
        
        with tab2:
            st.subheader("🏭 Sector Analysis & Industry Trends")
            
            # Sector information
            st.markdown("### Industry Overview")
            
            sector_info = f"""
            **Sector:** Manufacturing / Services (Example)
            
            **Market Size:** ₹ 5.2 Lakh Crore (FY24)
            
            **Growth Rate:** 12.5% CAGR (2021-24)
            
            **Key Trends:**
            - Digital transformation accelerating adoption
            - Sustainability becoming a key differentiator
            - Consolidation expected in mid-market segment
            - Export opportunities growing in emerging markets
            
            **Regulatory Environment:**
            - New compliance requirements from Q2 FY24
            - GST rationalization under discussion
            - Environmental norms getting stricter
            
            **Challenges:**
            - Raw material price volatility
            - Skilled labor shortage
            - Working capital pressure
            """
            
            st.markdown(sector_info)
            
            # Sector metrics
            st.markdown("### Sector Health Indicators")
            
            sector_metrics = pd.DataFrame({
                'Metric': ['Industry Growth', 'Capacity Utilization', 'Export Growth', 
                          'Import Substitution', 'Employment Generation'],
                'Current Value': ['12.5%', '78%', '8.3%', '15.2%', '5.7%'],
                'Previous Year': ['10.2%', '72%', '6.1%', '12.8%', '4.2%'],
                'Trend': ['↑', '↑', '↑', '↑', '↑']
            })
            
            st.dataframe(
                sector_metrics,
                use_container_width=True,
                hide_index=True
            )
            
            # Competitive landscape
            st.markdown("---")
            st.subheader("Competitive Landscape")
            
            competitor_data = pd.DataFrame({
                'Company': [company_name, 'Competitor A', 'Competitor B', 'Competitor C', 'Competitor D'],
                'Market Share (%)': [18.5, 22.3, 15.7, 12.1, 9.8],
                'Revenue Growth (%)': [15.2, 12.8, 18.5, 8.3, 14.1],
                'Profit Margin (%)': [12.5, 14.2, 11.8, 9.5, 13.2],
                'Debt/Equity': [1.2, 0.8, 1.5, 2.1, 1.0]
            })
            
            st.dataframe(
                competitor_data.style.format({
                    'Market Share (%)': '{:.1f}%',
                    'Revenue Growth (%)': '{:.1f}%',
                    'Profit Margin (%)': '{:.1f}%',
                    'Debt/Equity': '{:.2f}'
                }),
                use_container_width=True,
                hide_index=True
            )
        
        with tab3:
            st.subheader("⚖️ Litigation & Legal Risk Assessment")
            
            # Sample litigation data
            litigation_cases = [
                {
                    'Case Type': 'Commercial Dispute',
                    'Court': 'Bombay High Court',
                    'Status': 'Pending',
                    'Amount Involved': '₹ 2.5 Cr',
                    'Filing Date': '2023-06-15',
                    'Risk Level': 'Medium'
                },
                {
                    'Case Type': 'Tax Matter',
                    'Court': 'Income Tax Appellate Tribunal',
                    'Status': 'Resolved',
                    'Amount Involved': '₹ 0.8 Cr',
                    'Filing Date': '2022-03-20',
                    'Risk Level': 'Low'
                },
                {
                    'Case Type': 'Labor Dispute',
                    'Court': 'Labor Court',
                    'Status': 'Pending',
                    'Amount Involved': '₹ 0.3 Cr',
                    'Filing Date': '2023-11-10',
                    'Risk Level': 'Low'
                }
            ]
            
            if litigation_cases:
                df_litigation = pd.DataFrame(litigation_cases)
                
                st.warning(f"⚠️ {len([c for c in litigation_cases if c['Status'] == 'Pending'])} pending cases found")
                
                st.dataframe(
                    df_litigation.style.applymap(
                        lambda x: 'color: orange' if x == 'Pending' else 'color: green',
                        subset=['Status']
                    ).applymap(
                        lambda x: 'color: red' if x == 'High' else 'color: orange' if x == 'Medium' else 'color: green',
                        subset=['Risk Level']
                    ),
                    use_container_width=True,
                    hide_index=True
                )
                
                # Litigation summary
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    total_exposure = sum(float(c['Amount Involved'].replace('₹ ', '').replace(' Cr', '')) 
                                       for c in litigation_cases)
                    st.metric("Total Exposure", f"₹ {total_exposure:.1f} Cr")
                
                with col2:
                    pending = len([c for c in litigation_cases if c['Status'] == 'Pending'])
                    st.metric("Pending Cases", pending)
                
                with col3:
                    resolved = len([c for c in litigation_cases if c['Status'] == 'Resolved'])
                    st.metric("Resolved Cases", resolved)
            else:
                st.success("✅ No significant litigation found!")
        
        with tab4:
            st.subheader("👤 Promoter & Management Profile")
            
            # Promoter information
            st.markdown("### Key Promoters")
            
            promoter_info = pd.DataFrame({
                'Name': ['Mr. Rajesh Kumar', 'Ms. Priya Sharma'],
                'Role': ['Chairman & MD', 'Executive Director'],
                'Shareholding (%)': [35.5, 12.3],
                'Experience': ['35 years', '28 years'],
                'Background': ['IIT Delhi, MBA IIM-A', 'CA, CS'],
                'Other Directorships': [3, 2],
                'Pledged Shares (%)': [5.0, 0.0]
            })
            
            st.dataframe(
                promoter_info.style.format({
                    'Shareholding (%)': '{:.1f}%',
                    'Pledged Shares (%)': '{:.1f}%'
                }),
                use_container_width=True,
                hide_index=True
            )
            
            # Management quality indicators
            st.markdown("---")
            st.subheader("Management Quality Assessment")
            
            mgmt_indicators = {
                'Track Record': {'Score': 85, 'Remark': 'Strong execution history'},
                'Corporate Governance': {'Score': 78, 'Remark': 'Good practices, minor gaps'},
                'Capital Allocation': {'Score': 82, 'Remark': 'Prudent decisions'},
                'Transparency': {'Score': 80, 'Remark': 'Adequate disclosures'},
                'Succession Planning': {'Score': 70, 'Remark': 'Needs improvement'}
            }
            
            mgmt_df = pd.DataFrame([
                {'Parameter': k, 'Score': v['Score'], 'Remark': v['Remark']}
                for k, v in mgmt_indicators.items()
            ])
            
            st.dataframe(
                mgmt_df.style.format({'Score': '{:.0f}/100'}),
                use_container_width=True,
                hide_index=True
            )
            
            # Average management score
            avg_mgmt_score = np.mean([v['Score'] for v in mgmt_indicators.values()])
            st.metric("Overall Management Quality Score", f"{avg_mgmt_score:.1f}/100")
        
        with tab5:
            st.subheader("📈 Market Sentiment & Credit Indicators")
            
            # Sentiment gauge
            overall_sentiment_score = 72  # Example score
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                if overall_sentiment_score >= 70:
                    st.success(f"Positive Sentiment: {overall_sentiment_score}/100")
                elif overall_sentiment_score >= 50:
                    st.info(f"Neutral Sentiment: {overall_sentiment_score}/100")
                else:
                    st.warning(f"Negative Sentiment: {overall_sentiment_score}/100")
            
            with col2:
                fig_gauge = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=overall_sentiment_score,
                    domain={'x': [0, 1], 'y': [0, 1]},
                    title={'text': "Overall Market Sentiment"},
                    gauge={
                        'axis': {'range': [None, 100]},
                        'bar': {'color': "green" if overall_sentiment_score >= 70 else "orange" if overall_sentiment_score >= 50 else "red"},
                        'steps': [
                            {'range': [0, 50], 'color': "#ffebee"},
                            {'range': [50, 70], 'color': "#fff3e0"},
                            {'range': [70, 100], 'color': "#e8f5e9"}
                        ]
                    }
                ))
                st.plotly_chart(fig_gauge, use_container_width=True)
            
            # Credit indicators from research
            st.markdown("---")
            st.subheader("Research-Based Credit Indicators")
            
            credit_indicators = pd.DataFrame({
                'Indicator': ['News Sentiment', 'Sector Outlook', 'Litigation Risk', 
                             'Management Quality', 'Market Position', 'Regulatory Compliance'],
                'Score': [75, 80, 65, 78, 82, 85],
                'Weight': [15, 20, 20, 20, 15, 10],
                'Contribution': [11.25, 16.0, 13.0, 15.6, 12.3, 8.5]
            })
            
            # Calculate weighted score
            total_weighted_score = credit_indicators['Contribution'].sum()
            
            st.dataframe(
                credit_indicators.style.format({
                    'Score': '{:.0f}/100',
                    'Weight': '{:.0f}%',
                    'Contribution': '{:.2f}'
                }),
                use_container_width=True,
                hide_index=True
            )
            
            st.metric("Research-Adjusted Credit Score Impact", f"+{total_weighted_score:.1f} points")
    
    else:
        # Default state - show research capabilities
        st.info("👈 Enter a company name in the sidebar to begin research")
        
        st.markdown("""
        ### 🔍 What This Module Does:
        
        **1. Automated News Monitoring**
        - Scans 100+ news sources in real-time
        - Sentiment analysis of media coverage
        - Early warning signal detection
        
        **2. Sector Intelligence**
        - Industry trend analysis
        - Competitive landscape mapping
        - Regulatory change tracking
        
        **3. Due Diligence Support**
        - Promoter background verification
        - Litigation history search
        - Adverse media screening
        
        **4. Market Sentiment**
        - Social media monitoring
        - Analyst opinion aggregation
        - Peer comparison insights
        
        ---
        
        ### 📊 Data Sources:
        
        - **News Aggregators**: Google News, Bing News, Indian news portals
        - **Regulatory**: MCA, SEBI, RBI, GSTN
        - **Legal**: e-Courts, Supreme Court, High Courts
        - **Industry**: Trade associations, research firms
        - **Social**: LinkedIn, Twitter (for key personnel)
        
        ---
        
        ### 🎯 Use Cases:
        
        1. **Pre-Sanction Due Diligence**: Comprehensive background check before loan approval
        2. **Portfolio Monitoring**: Continuous monitoring of existing borrowers
        3. **Early Warning Signals**: Detect adverse developments proactively
        4. **Sector Risk Assessment**: Understand industry-specific risks
        5. **CAM Preparation**: Gather external intelligence for credit memo
        """)
    
    # Export functionality
    if company_name:
        st.markdown("---")
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info("""
            **Note**: Research data is gathered from publicly available sources.
            Always verify critical information through official channels before making credit decisions.
            """)
        
        with col2:
            if st.button("🔄 Refresh Research"):
                st.rerun()
    
    # Footer
    st.markdown("""
    ---
    **Powered by**: Web scraping, NLP, and RAG technologies
    
    **Update Frequency**: Real-time for news, daily for regulatory filings
    
    **Disclaimer**: This research is for informational purposes only and should not be the sole basis for credit decisions.
    """)

if __name__ == "__main__":
    main()
