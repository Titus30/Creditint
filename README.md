# Intelli-Credit Engine 🎯

## Next-Gen Corporate Credit Appraisal: Bridging the Intelligence Gap

An AI-powered Credit Decisioning Engine that automates the end-to-end preparation of Comprehensive Credit Appraisal Memos (CAM) for Indian corporate lending.

---

## 📋 Problem Statement

In the Indian corporate lending landscape, credit managers are overwhelmed by a "Data Paradox"—there is more information than ever, yet it takes weeks to process a single loan application. This solution addresses:

- **Structured Data**: GST filings, ITRs, Bank Statements
- **Unstructured Data**: Annual Reports, Financial Statements, Board meeting minutes
- **External Intelligence**: News reports, MCA filings, Legal disputes
- **Primary Insights**: Factory site visits, Management interviews

---

## 🏗️ Solution Architecture

### Three Pillars

1. **The Data Ingestor** - Multi-format support with high-latency pipelines
2. **The Research Agent** - Digital Credit Manager for web-scale research
3. **The Recommendation Engine** - CAM Generator with Five Cs framework

---

## 🚀 Features

### 1. Dashboard (`01_Dashboard.py`)
- Real-time portfolio overview
- Credit score distribution
- Risk category breakdown
- Sector-wise performance
- Early warning signals

### 2. Data Ingestion (`02_Data_Ingestion.py`)
- Multi-format document upload (PDF, Images, Excel)
- AI-powered document classification
- OCR for scanned documents
- Bronze → Silver → Gold data pipeline
- Audit logging

### 3. Financial Analysis (`03_Financial_Analysis.py`)
- P&L, Balance Sheet, Cash Flow analysis
- Key ratio calculations:
  - DSCR (Debt Service Coverage Ratio)
  - TOL/TNW (Leverage)
  - Current Ratio (Liquidity)
  - ROCE, Operating Margins
- Industry benchmarking

### 4. GST Analysis (`04_GST_Analysis.py`)
- GSTR-3B vs GSTR-2A reconciliation
- ITC mismatch detection
- Supplier compliance monitoring
- Risk flag identification
- Inverted duty structure detection

### 5. Bank Analysis (`05_Bank_Analysis.py`)
- Transaction pattern analysis
- Cash flow volatility assessment
- Banking behavior scoring
- Circular transaction detection
- Bounce/return incident tracking

### 6. Fraud Detection (`06_Fraud_Detection.py`)
- Network graph visualization (NetworkX)
- Circular trading pattern detection
- Related party transaction analysis
- Shell company identification
- Fraud risk scoring

### 7. Research Module (`07_Research.py`)
- Automated news monitoring
- Sector trend analysis
- Promoter background checks
- Litigation history search
- Market sentiment analysis

### 8. Credit Scoring (`08_Credit_Scoring.py`)
- ML-based credit scoring (300-900 scale)
- SHAP explainability
- Feature impact analysis
- Recommended terms & pricing
- Transparent decision rationale

### 9. CAM Generator (`09_CAM_Generator.py`)
- Automated Credit Appraisal Memo
- Five Cs framework:
  - Character 👤
  - Capacity 💪
  - Capital 💰
  - Collateral 🏠
  - Conditions 🌍
- Word document export
- SWOT analysis
- Proposed credit terms

---

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, NetworkX
- **ML/AI**: Scikit-learn, SHAP (for explainability)
- **Document Processing**: python-docx, PyPDF2
- **OCR**: pytesseract (for scanned documents)
- **Database**: Databricks (for production)

---

## 📁 Project Structure

```
/workspace
├── pages/
│   ├── 01_Dashboard.py
│   ├── 02_Data_Ingestion.py
│   ├── 03_Financial_Analysis.py
│   ├── 04_GST_Analysis.py
│   ├── 05_Bank_Analysis.py
│   ├── 06_Fraud_Detection.py
│   ├── 07_Research.py
│   ├── 08_Credit_Scoring.py
│   └── 09_CAM_Generator.py
├── src/
│   ├── ingestion/      # Document parsing & classification
│   ├── analysis/       # Financial & fraud analysis
│   ├── models/         # ML scoring models
│   ├── agents/         # Research agents
│   ├── rag/            # RAG retrieval
│   ├── cam/            # CAM generation
│   └── utils/          # Utilities & helpers
├── data/
│   ├── bronze/         # Raw uploaded data
│   ├── silver/         # Cleansed data
│   └── gold/           # ML-ready features
└── requirements.txt
```

---

## 🔑 Key Differentiators

### Indian Context Sensitivity
- ✅ GSTR-2A vs 3B reconciliation
- ✅ CIBIL Commercial report integration
- ✅ MCA filing analysis
- ✅ e-Courts litigation tracking
- ✅ RBI regulatory compliance

### Explainability
- ✅ SHAP values for every credit decision
- ✅ Transparent scoring methodology
- ✅ Clear rationale for approvals/rejections
- ✅ Audit trail for regulatory compliance

### Automation
- ✅ End-to-end CAM generation in minutes
- ✅ Automated document classification
- ✅ Web-scale secondary research
- ✅ Real-time early warning signals

---

## 📊 Evaluation Criteria Addressed

| Criteria | Implementation |
|----------|---------------|
| **Extraction Accuracy** | Multi-format parsers with OCR for scanned Indian PDFs |
| **Research Depth** | Web crawling for news, MCA, legal filings |
| **Explainability** | SHAP-based model explanations with clear rationale |
| **Indian Context** | GST reconciliation, CIBIL, MCA, RBI compliance |

---

## 🎯 Use Cases

1. **Pre-Sanction Due Diligence**: Comprehensive assessment before loan approval
2. **Portfolio Monitoring**: Continuous monitoring of existing borrowers
3. **Early Warning System**: Proactive risk detection
4. **Regulatory Compliance**: RBI IRAC guidelines alignment
5. **Credit Committee Support**: Professional CAM for decision-making

---

## 🚀 Getting Started

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run pages/01_Dashboard.py
```

---

## 📈 Business Impact

- **Time Savings**: Reduce CAM preparation from weeks to minutes
- **Risk Reduction**: Early detection of fraud and default signals
- **Consistency**: Standardized assessment across all applications
- **Scalability**: Handle 10x more applications with same team
- **Compliance**: Audit-ready documentation for regulators

---

## 🔒 Security & Compliance

- Data encryption at rest and in transit
- Role-based access control
- Audit logging for all actions
- RBI Master Direction compliance
- IFRS 9 alignment for provisioning

---

## 📝 License

Proprietary - For hackathon demonstration purposes

---

## 👥 Team

Built for the Intelli-Credit Hackathon Challenge

---

## 📞 Contact

For questions or demonstrations, please contact the development team.
