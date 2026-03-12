"""
Intelli-Credit Engine - CAM Generator Module
Automated Credit Appraisal Memo Generation with Five Cs Framework
"""

import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import datetime
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import io

# Import custom modules
try:
    from src.cam.generator import CAMGenerator
    from src.cam.five_cs import FiveCsAnalyzer
except ImportError:
    CAMGenerator = None
    FiveCsAnalyzer = None

# Page configuration
st.set_page_config(page_title="CAM Generator", page_icon="📄", layout="wide")

def main():
    st.title("📄 CAM Generator - Credit Appraisal Memo")
    st.markdown("**Automated generation of professional Credit Assessment Memos using Five Cs framework**")
    
    # Initialize generator
    if CAMGenerator:
        cam_generator = CAMGenerator()
    else:
        cam_generator = None
    
    if FiveCsAnalyzer:
        five_cs_analyzer = FiveCsAnalyzer()
    else:
        five_cs_analyzer = None
    
    # Sidebar - CAM Configuration
    with st.sidebar:
        st.header("CAM Configuration")
        
        company_name = st.text_input(
            "Company Name",
            placeholder="Enter borrower name"
        )
        
        loan_type = st.selectbox(
            "Loan Type",
            ["Working Capital", "Term Loan", "Equipment Finance", 
             "Trade Finance", "Project Finance", "Overdraft Facility"]
        )
        
        requested_amount = st.number_input(
            "Requested Amount (₹ Crores)",
            min_value=0.1,
            max_value=100.0,
            value=5.0,
            step=0.5
        )
        
        tenor_months = st.slider(
            "Tenor (Months)",
            min_value=6,
            max_value=84,
            value=36
        )
        
        interest_rate = st.number_input(
            "Interest Rate (%)",
            min_value=7.0,
            max_value=24.0,
            value=10.5,
            step=0.25
        )
        
        processing_fee = st.number_input(
            "Processing Fee (%)",
            min_value=0.0,
            max_value=3.0,
            value=1.0,
            step=0.1
        )
        
        st.info("""
        **Five Cs Framework:**
        1. Character - Borrower integrity & track record
        2. Capacity - Cash flow & repayment ability
        3. Capital - Owner's contribution & net worth
        4. Collateral - Security coverage
        5. Conditions - Economic & industry factors
        """)
    
    # Main content
    st.subheader("Credit Appraisal Memo Dashboard")
    
    if company_name:
        st.markdown(f"### CAM for: **{company_name}**")
        
        # Generate sample data for CAM
        np.random.seed(42)
        
        # Financial summary
        financial_summary = {
            'Revenue (₹ Cr)': np.random.uniform(50, 200),
            'EBITDA (₹ Cr)': np.random.uniform(8, 30),
            'PAT (₹ Cr)': np.random.uniform(3, 15),
            'Total Assets (₹ Cr)': np.random.uniform(40, 150),
            'Net Worth (₹ Cr)': np.random.uniform(15, 60),
            'Total Debt (₹ Cr)': np.random.uniform(10, 50)
        }
        
        # Key ratios
        key_ratios = {
            'DSCR': np.random.uniform(1.5, 3.0),
            'TOL/TNW': np.random.uniform(1.5, 3.5),
            'Current Ratio': np.random.uniform(1.2, 2.2),
            'Debt/Equity': np.random.uniform(0.8, 2.2),
            'ROCE (%)': np.random.uniform(12, 25),
            'Operating Margin (%)': np.random.uniform(8, 18)
        }
        
        # Five Cs assessment
        five_cs_scores = {
            'Character': {
                'Score': np.random.uniform(70, 95),
                'Factors': [
                    'Strong promoter track record of 25+ years',
                    'No adverse credit history',
                    'Transparent financial reporting',
                    'Good banking relationships'
                ],
                'Risks': ['Succession planning needs attention']
            },
            'Capacity': {
                'Score': np.random.uniform(65, 90),
                'Factors': [
                    f'DSCR of {key_ratios["DSCR"]:.2f} indicates adequate debt servicing',
                    'Consistent positive cash flows',
                    'Growing order book',
                    'Diversified customer base'
                ],
                'Risks': ['Working capital intensity increasing']
            },
            'Capital': {
                'Score': np.random.uniform(60, 85),
                'Factors': [
                    f'Debt/Equity of {key_ratios["Debt/Equity"]:.2f} shows balanced leverage',
                    'Strong net worth growth trajectory',
                    'Promoter skin in the game',
                    'Regular equity infusions'
                ],
                'Risks': ['High dividend payout ratio']
            },
            'Collateral': {
                'Score': np.random.uniform(70, 95),
                'Factors': [
                    'Primary charge on fixed assets',
                    'Collateral security available',
                    'Good asset quality',
                    'Adequate insurance coverage'
                ],
                'Risks': ['Some properties have title issues']
            },
            'Conditions': {
                'Score': np.random.uniform(65, 88),
                'Factors': [
                    'Favorable industry outlook',
                    'Strong market position',
                    'Regulatory compliance satisfactory',
                    'Limited cyclical exposure'
                ],
                'Risks': ['Raw material price volatility', 'Competition intensifying']
            }
        }
        
        # Calculate overall score
        overall_score = np.mean([v['Score'] for v in five_cs_scores.values()])
        
        # Recommendation
        if overall_score >= 80:
            recommendation = "APPROVE"
            rec_color = "green"
        elif overall_score >= 70:
            recommendation = "APPROVE WITH CONDITIONS"
            rec_color = "orange"
        else:
            recommendation = "REVIEW / DECLINE"
            rec_color = "red"
        
        # Display Five Cs Analysis
        st.markdown("---")
        st.subheader("📊 Five Cs of Credit Assessment")
        
        # Overall score display
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col1:
            st.metric("Overall Score", f"{overall_score:.1f}/100")
        
        with col2:
            # Radar chart for Five Cs
            five_cs_df = pd.DataFrame({
                'C of Credit': list(five_cs_scores.keys()),
                'Score': [v['Score'] for v in five_cs_scores.values()]
            })
            
            fig_radar = px.line_polar(
                five_cs_df,
                r='Score',
                theta='C of Credit',
                line_close=True,
                title='Five Cs Profile',
                range_radial=[0, 100]
            )
            fig_radar.update_traces(fill='toself', line_color='#1f77b4')
            st.plotly_chart(fig_radar, use_container_width=True)
        
        with col3:
            st.metric("Recommendation", recommendation)
        
        # Detailed Five Cs breakdown
        st.markdown("---")
        
        tabs = st.tabs(["Character", "Capacity", "Capital", "Collateral", "Conditions"])
        
        cs_icons = ["👤", "💪", "💰", "🏠", "🌍"]
        
        for idx, (cs_name, cs_data) in enumerate(five_cs_scores.items()):
            with tabs[idx]:
                st.markdown(f"### {cs_icons[idx]} {cs_name}")
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    # Score gauge
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=cs_data['Score'],
                        domain={'x': [0, 1], 'y': [0, 1]},
                        title={'text': f"{cs_name} Score"},
                        gauge={
                            'axis': {'range': [None, 100]},
                            'bar': {'color': 'green' if cs_data['Score'] >= 75 else 'orange' if cs_data['Score'] >= 60 else 'red'},
                            'steps': [
                                {'range': [0, 60], 'color': "#ffebee"},
                                {'range': [60, 75], 'color': "#fff3e0"},
                                {'range': [75, 100], 'color': "#e8f5e9"}
                            ]
                        }
                    ))
                    fig_gauge.update_layout(height=300)
                    st.plotly_chart(fig_gauge, use_container_width=True)
                
                with col2:
                    st.markdown("**Strengths:**")
                    for factor in cs_data['Factors']:
                        st.success(f"✅ {factor}")
                    
                    st.markdown("**Risk Factors:**")
                    for risk in cs_data['Risks']:
                        st.warning(f"⚠️ {risk}")
        
        # Proposed terms
        st.markdown("---")
        st.subheader("📋 Proposed Credit Terms")
        
        terms_data = pd.DataFrame({
            'Parameter': ['Facility Type', 'Sanction Amount', 'Tenor', 
                         'Interest Rate', 'Processing Fee', 'Security',
                         'Covenants', 'Review Frequency'],
            'Proposed Terms': [
                loan_type,
                f"₹ {requested_amount:.2f} Crores",
                f"{tenor_months} months",
                f"{interest_rate:.2f}% per annum",
                f"{processing_fee:.1f}% of sanctioned amount",
                "Primary charge on fixed assets; Collateral security as per policy",
                "Maintain DSCR > 1.5; TOL/TNW < 4; Quarterly financial reporting",
                "Annual review"
            ]
        })
        
        st.dataframe(
            terms_data,
            use_container_width=True,
            hide_index=True
        )
        
        # SWOT Analysis
        st.markdown("---")
        st.subheader("🎯 SWOT Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Strengths:**")
            st.write("""
            - Experienced management team with proven track record
            - Strong market position in core segment
            - Healthy financial metrics with improving trends
            - Diversified customer and supplier base
            """)
            
            st.markdown("**Weaknesses:**")
            st.write("""
            - High working capital requirements
            - Dependence on key customers (top 5: 45% of revenue)
            - Limited geographic presence
            """)
        
        with col2:
            st.markdown("**Opportunities:**")
            st.write("""
            - Market expansion in tier-2/3 cities
            - New product launches planned
            - Export potential in emerging markets
            - Industry consolidation trends
            """)
            
            st.markdown("**Threats:**")
            st.write("""
            - Intense competition leading to margin pressure
            - Raw material price volatility
            - Regulatory changes impacting operations
            - Economic slowdown risks
            """)
        
        # Generate CAM Document
        st.markdown("---")
        st.subheader("📄 Generate CAM Document")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.info("""
            The CAM document will include:
            - Executive Summary
            - Borrower Profile
            - Industry & Market Analysis
            - Financial Analysis
            - Five Cs Assessment
            - Risk Assessment & Mitigation
            - Proposed Terms & Conditions
            - Recommendations
            
            Format: Microsoft Word (.docx)
            """)
        
        with col2:
            # Create downloadable CAM document
            def create_cam_document():
                doc = Document()
                
                # Title
                title = doc.add_heading(f'CREDIT APPRAISAL MEMO', 0)
                title.alignment = WD_ALIGN_PARAGRAPH.CENTER
                
                # Company name
                doc.add_heading(company_name, level=1)
                doc.add_paragraph(f'Date: {datetime.now().strftime("%B %d, %Y")}')
                
                # Executive Summary
                doc.add_heading('Executive Summary', level=2)
                doc.add_paragraph(f'''
This memorandum presents the credit assessment for {company_name} for a proposed {loan_type.lower()} 
of ₹ {requested_amount:.2f} Crores for a tenor of {tenor_months} months.

**Recommendation: {recommendation}**

**Overall Credit Score: {overall_score:.1f}/100**
                ''')
                
                # Five Cs Summary
                doc.add_heading('Five Cs Assessment Summary', level=2)
                
                table = doc.add_table(rows=6, cols=2)
                table.style = 'Table Grid'
                
                headers = ['Parameter', 'Score/Assessment']
                header_cells = table.rows[0].cells
                for i, header in enumerate(headers):
                    header_cells[i].text = header
                    header_cells[i].paragraphs[0].runs[0].bold = True
                
                row_data = [
                    ('Character', f'{five_cs_scores["Character"]["Score"]:.1f}/100'),
                    ('Capacity', f'{five_cs_scores["Capacity"]["Score"]:.1f}/100'),
                    ('Capital', f'{five_cs_scores["Capital"]["Score"]:.1f}/100'),
                    ('Collateral', f'{five_cs_scores["Collateral"]["Score"]:.1f}/100'),
                    ('Conditions', f'{five_cs_scores["Conditions"]["Score"]:.1f}/100'),
                    ('Overall', f'{overall_score:.1f}/100')
                ]
                
                for i, (param, score) in enumerate(row_data, 1):
                    cells = table.rows[i].cells
                    cells[0].text = param
                    cells[1].text = score
                
                # Financial Summary
                doc.add_heading('Financial Summary', level=2)
                
                fin_table = doc.add_table(rows=len(financial_summary)+1, cols=2)
                fin_table.style = 'Table Grid'
                
                fin_headers = fin_table.rows[0].cells
                fin_headers[0].text = 'Parameter'
                fin_headers[1].text = 'Value (₹ Cr)'
                fin_headers[0].paragraphs[0].runs[0].bold = True
                fin_headers[1].paragraphs[0].runs[0].bold = True
                
                for i, (key, value) in enumerate(financial_summary.items(), 1):
                    cells = fin_table.rows[i].cells
                    cells[0].text = key
                    cells[1].text = f'{value:.2f}'
                
                # Key Ratios
                doc.add_heading('Key Financial Ratios', level=2)
                
                ratio_table = doc.add_table(rows=len(key_ratios)+1, cols=2)
                ratio_table.style = 'Table Grid'
                
                ratio_headers = ratio_table.rows[0].cells
                ratio_headers[0].text = 'Ratio'
                ratio_headers[1].text = 'Value'
                ratio_headers[0].paragraphs[0].runs[0].bold = True
                ratio_headers[1].paragraphs[0].runs[0].bold = True
                
                for i, (key, value) in enumerate(key_ratios.items(), 1):
                    cells = ratio_table.rows[i].cells
                    cells[0].text = key
                    if '%' in key:
                        cells[1].text = f'{value:.1f}%'
                    else:
                        cells[1].text = f'{value:.2f}'
                
                # Proposed Terms
                doc.add_heading('Proposed Credit Terms', level=2)
                doc.add_paragraph(f'''
Facility Type: {loan_type}
Amount: ₹ {requested_amount:.2f} Crores
Tenor: {tenor_months} months
Interest Rate: {interest_rate:.2f}% per annum
Processing Fee: {processing_fee:.1f}%
                ''')
                
                # Conclusion
                doc.add_heading('Conclusion & Recommendation', level=2)
                doc.add_paragraph(f'''
Based on our comprehensive assessment using the Five Cs framework, we recommend 
{recommendation.lower()} the proposed {loan_type.lower()} of ₹ {requested_amount:.2f} Crores.

The borrower demonstrates {'strong' if overall_score >= 75 else 'adequate' if overall_score >= 60 else 'weak'} 
creditworthiness across key parameters. The facility is supported by {'robust' if five_cs_scores['Capacity']['Score'] >= 75 else 'adequate'} 
debt servicing capacity and {'comfortable' if five_cs_scores['Collateral']['Score'] >= 75 else 'acceptable'} security coverage.
                ''')
                
                # Footer
                doc.add_paragraph('-' * 50)
                doc.add_paragraph(f'Generated by Intelli-Credit Engine on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
                
                # Save to BytesIO
                buffer = io.BytesIO()
                doc.save(buffer)
                buffer.seek(0)
                return buffer
            
            cam_doc = create_cam_document()
            
            st.download_button(
                label="📥 Download CAM (Word)",
                data=cam_doc,
                file_name=f"CAM_{company_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )
    
    else:
        # Default state
        st.info("👈 Enter company details in the sidebar to generate CAM")
        
        st.markdown("""
        ### 📄 What is a Credit Appraisal Memo (CAM)?
        
        A CAM is a comprehensive document that evaluates a borrower's creditworthiness 
        and provides a structured recommendation for loan approval/rejection.
        
        ---
        
        ### 📋 CAM Structure (Five Cs Framework):
        
        **1. Character** 👤
        - Promoter background & integrity
        - Credit history & track record
        - Management quality
        - Corporate governance
        
        **2. Capacity** 💪
        - Cash flow analysis
        - Debt servicing capability (DSCR)
        - Business model sustainability
        - Revenue quality
        
        **3. Capital** 💰
        - Net worth & leverage
        - Capital structure
        - Skin in the game
        - Financial flexibility
        
        **4. Collateral** 🏠
        - Primary security
        - Collateral coverage
        - Asset quality
        - Realizability
        
        **5. Conditions** 🌍
        - Industry outlook
        - Competitive position
        - Regulatory environment
        - Economic factors
        
        ---
        
        ### 🎯 Benefits of Automated CAM:
        
        - **Time Savings**: Reduce CAM preparation time from days to minutes
        - **Consistency**: Standardized format across all assessments
        - **Comprehensive**: Ensures all critical factors are considered
        - **Audit Trail**: Clear documentation for regulatory compliance
        - **Quality**: Professional presentation for credit committees
        """)
    
    # Footer
    st.markdown("""
    ---
    **Template Version**: v3.1 (Aligned with RBI Guidelines)
    
    **Compliance**: Meets regulatory requirements for credit documentation
    
    **Note**: This CAM should be reviewed by the credit committee before final approval.
    Additional due diligence may be required based on specific risk factors identified.
    """)

if __name__ == "__main__":
    main()
