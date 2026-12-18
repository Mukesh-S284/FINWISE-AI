# 💠 FinWise AI — Multi-Agent Indian Personal Finance Assistant

[![Live App](https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-14B8A6?style=for-the-badge&logo=streamlit&logoColor=white)](https://finwise-ai-app.streamlit.app/)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Google ADK](https://img.shields.io/badge/Google%20ADK-2.17.1-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://google.github.io/adk-docs/)
[![Vertex AI](https://img.shields.io/badge/Vertex%20AI-Gemini%203.8%20Flash-2563EB?style=for-the-badge&logo=googlecloud&logoColor=white)](https://cloud.google.com/vertex-ai)
[![License: MIT](https://img.shields.io/badge/License-MIT-0EA5E9?style=for-the-badge)](LICENSE)

> **🌐 Use FinWise AI Live:** **[Open FinWise AI Web App → https://finwise-ai-app.streamlit.app/](https://finwise-ai-app.streamlit.app/)**

**FinWise AI** is a production-deployed, multi-agent personal finance intelligence platform tailored for Indian users. Built with **Python**, **Streamlit**, **Google Agent Development Kit (ADK)**, and **Google Vertex AI (`gemini-3.8-flash` on `global`)**, an orchestrator agent routes user queries across **9 specialist AI agents** with live web grounding (`GoogleSearchTool` & `url_context`).

---

## 📸 Live Demo & Sample Output

![FinWise AI Live Multi-Agent Demo](assets/finwise-demo.jpg)

**Sample Multi-Agent Prompt:**
> *"I have ₹1,00,000. Analyze the best investment options in India, compare their risks and expected returns, create a simple budget, calculate 5-year growth, and give me a professional financial recommendation."*

**What FinWise AI Produces:**
- **5-Year Growth Comparison Table** using $A = P(1 + r)^t$ across Fixed Deposit (~7% p.a.), Balanced Hybrid Fund (~9% p.a. hypothetical), and Equity Index Fund (~12% p.a. hypothetical) with clear risk levels and volatility disclaimers.
- **Budgeting Guidance** (50/30/20 baseline rule) tailored to monthly income and expenses.
- **Practical Next Steps** (3–6 month emergency fund priority and horizon-based asset alignment).

---

## ✨ Key Features

- **9-Agent Orchestrated Architecture:** `FinWise_AI` (`root_agent`) delegates specialized queries to dedicated domain agents for research, math, investments, budgeting, fraud detection, comparisons, education, reporting, and market intelligence.
- **Step-by-Step INR (₹) Financial Math:** Computes loan EMIs, amortization schedules, SIP future values, compound/simple interest, CAGR, and inflation-adjusted purchasing power with explicit formulas and intermediate verification.
- **Live Regulatory & Market Grounding:** Uses `GoogleSearchTool` and `url_context` to locate and cite current circulars, notifications, and guidelines from **RBI**, **SEBI**, **AMFI**, **NSE**, **BSE**, and the **Ministry of Finance**.
- **Scam & Fraud Shield:** Analyzes suspicious SMS, WhatsApp, email, or investment messages for UPI fraud, phishing links, illegal digital lending apps, and Ponzi red flags.
- **Premium Dark-Navy Fintech UI:** Responsive Streamlit interface with custom dark-navy/teal styling, live Vertex AI connection indicator, collapsible 9-agent roster, clickable example prompts, and one-click conversation reset.
- **Multi-Source Cloud Authentication:** Supports **Streamlit Secrets** (`[gcp_service_account]`), `GCP_SERVICE_ACCOUNT_JSON`, `GOOGLE_APPLICATION_CREDENTIALS`, and local `gcloud` ADC—cached once per server process with zero secrets committed to Git.

---

## 🧠 Multi-Agent Architecture

```mermaid
flowchart TD
    U[User Query in Streamlit UI] --> R[FinWise_AI<br/>Root Orchestrator Agent]
    R --> A1[financial_research_agent<br/>RBI, SEBI, AMFI, NSE/BSE]
    R --> A2[financial_calculation_agent<br/>EMI, SIP, CAGR, Inflation]
    R --> A3[investment_analysis_agent<br/>Mutual Funds, PPF, NPS, SGB, FD]
    R --> A4[budget_analysis_agent<br/>50/30/20 & Zero-Based Plans]
    R --> A5[fraud_detection_agent<br/>UPI, Phishing & Lending Scams]
    R --> A6[financial_comparison_agent<br/>Side-by-Side Product Tables]
    R --> A7[financial_education_agent<br/>Concepts & Interactive Quizzes]
    R --> A8[report_generation_agent<br/>Structured Markdown Reports]
    R --> A9[market_intelligence_agent<br/>NIFTY/SENSEX & Fundamentals]

    A1 & A2 & A3 & A4 & A5 & A6 & A7 & A8 & A9 --> T[GoogleSearchTool & url_context]
    T --> V[Google Vertex AI<br/>gemini-3.8-flash @ global]
```

---

## 🤖 The 9 Specialist Agents

| # | Agent | Core Responsibility | Example Prompt |
|---|-------|---------------------|----------------|
| 1 | `financial_research_agent` | Official Indian financial regulations, circulars & statutory announcements | *"What are the latest RBI guidelines on digital lending?"* |
| 2 | `financial_calculation_agent` | Loan EMI, amortization, SIP future value, CAGR & inflation math in INR (₹) | *"Calculate the EMI for a ₹25,00,000 home loan at 8.5% p.a. for 20 years."* |
| 3 | `investment_analysis_agent` | Risk-return profiles, lock-ins, liquidity & Indian tax treatment (MF, PPF, NPS, SGB, FD) | *"Explain PPF vs NPS lock-in rules and tax treatment."* |
| 4 | `budget_analysis_agent` | 50/30/20 & zero-based budgeting, savings rate & 3–6 month emergency fund targets | *"Analyze my ₹85,000 monthly income with ₹42,000 essential expenses."* |
| 5 | `fraud_detection_agent` | UPI scam, phishing link, fake endorsement & illegal lending app detection | *"Check this message for scam red flags: 'KYC suspended, click bit.ly/...'"* |
| 6 | `financial_comparison_agent` | Structured side-by-side product comparisons across rates, fees & taxation | *"Compare PPF vs ELSS mutual funds on returns, lock-in, and tax."* |
| 7 | `financial_education_agent` | Financial literacy guides and interactive multiple-choice quizzes | *"Explain compounding vs inflation with an Indian example and quiz me."* |
| 8 | `report_generation_agent` | Compiles multi-agent findings into executive summaries & markdown tables | *"Create a structured summary report comparing FD, PPF, and Debt Funds."* |
| 9 | `market_intelligence_agent` | NIFTY/SENSEX trends, mutual funds, company fundamentals & market news | *"Summarize recent NIFTY 50 sector performance and key drivers."* |

---

## 📁 Project Structure

```text
FINWISE-AI/
├── .github/
│   └── ISSUE_TEMPLATE/         # Bug report & feature request templates
├── .streamlit/
│   └── config.toml             # Headless production server & dark fintech theme
├── dashboard/
│   └── app.py                  # Streamlit UI, Vertex AI auth & ADK Runner integration
├── finwise_ai/
│   ├── __init__.py             # Package export
│   └── agent.py                # Root orchestrator + 9 specialist ADK LlmAgents
├── .gitignore                  # Excludes .env, *.json, *.bak, .venv, secrets.toml
├── .python-version             # Python 3.12 pin for cloud builds
├── LICENSE                     # MIT License
├── README.md                   # Project documentation
└── requirements.txt            # Pinned production dependencies
```

---

## 🚀 Quick Start (Local Development)

### 1. Clone & Install
```bash
git clone https://github.com/Mukesh-S284/FINWISE-AI.git
cd FINWISE-AI
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Vertex AI Authentication
Choose either option:
- **Option A — Local `gcloud` ADC:**
  ```bash
  gcloud auth application-default login
  ```
  Create `finwise_ai/.env` (gitignored):
  ```env
  GOOGLE_GENAI_USE_VERTEXAI=TRUE
  GOOGLE_CLOUD_PROJECT=your-gcp-project-id
  GOOGLE_CLOUD_LOCATION=global
  ```
- **Option B — Local `.streamlit/secrets.toml` (gitignored):**
  Add your service account under `[gcp_service_account]` (see format below).

### 3. Run the App
```bash
streamlit run dashboard/app.py
```

---

## ☁️ Streamlit Community Cloud Deployment

1. Connect `Mukesh-S284/FINWISE-AI` (`main` branch, main file `dashboard/app.py`) on [share.streamlit.io](https://share.streamlit.io/).
2. Ensure your Google Cloud project has **Vertex AI API** (`aiplatform.googleapis.com`) enabled and your service account has the **Vertex AI User** (`roles/aiplatform.user`) role.
3. In **App Settings → Secrets**, add:
   ```toml
   [gcp_service_account]
   type = "service_account"
   project_id = "your-gcp-project-id"
   private_key_id = "..."
   private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"
   client_email = "your-sa@your-gcp-project-id.iam.gserviceaccount.com"
   client_id = "..."
   auth_uri = "https://accounts.google.com/o/oauth2/auth"
   token_uri = "https://oauth2.googleapis.com/token"
   auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"
   client_x509_cert_url = "..."
   ```

---

## 🔒 Security & Disclaimer

- **No Secrets in Git:** `.env`, `*.json`, and `.streamlit/secrets.toml` are strictly excluded via `.gitignore`.
- **Educational Use Only:** FinWise AI provides financial education, mathematical simulations, and research summaries—not personalized investment advice or buy/sell recommendations. Always verify statutory circulars and consult a SEBI-registered advisor before making financial decisions.
