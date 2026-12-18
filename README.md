# FinWise AI

Multi-agent Indian personal finance assistant built with **Streamlit**, **Google Agent Development Kit (ADK)**, and **Google Vertex AI Gemini** (`gemini-3.8-flash` on the `global` endpoint).

## Multi-Agent Architecture

`FinWise_AI` (`root_agent` in `finwise_ai/agent.py`) coordinates 9 specialist agents:

1. `financial_research_agent` — RBI, SEBI, AMFI, NSE, BSE, and Ministry of Finance circulars
2. `financial_calculation_agent` — Loan EMI, amortization, SIP, CAGR, and inflation math in INR (₹)
3. `investment_analysis_agent` — Mutual funds, index funds, equities, FDs, PPF, NPS, and SGBs
4. `budget_analysis_agent` — 50/30/20 and zero-based budgeting with emergency fund targets
5. `fraud_detection_agent` — Scam, phishing, UPI fraud, and illegal lending app analysis
6. `financial_comparison_agent` — Side-by-side product comparisons
7. `financial_education_agent` — Personal finance lessons and quizzes
8. `report_generation_agent` — Structured multi-agent markdown reports
9. `market_intelligence_agent` — Market conditions, NIFTY/SENSEX trends, and fundamentals

## Local Development

1. Activate your virtual environment and install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Configure Vertex AI authentication using either:
   - Google Cloud ADC (`gcloud auth application-default login`) plus `finwise_ai/.env`:
     ```env
     GOOGLE_GENAI_USE_VERTEXAI=TRUE
     GOOGLE_CLOUD_PROJECT=your-gcp-project-id
     GOOGLE_CLOUD_LOCATION=global
     ```
   - Or `.streamlit/secrets.toml` with `[gcp_service_account]`.
3. Run the Streamlit app:
   ```bash
   streamlit run dashboard/app.py
   ```

## Streamlit Community Cloud Deployment

1. Push this repository to GitHub (`Mukesh-S284/FINWISE-AI`).
2. Open [share.streamlit.io](https://share.streamlit.io/) and deploy:
   - **Repository**: `Mukesh-S284/FINWISE-AI`
   - **Branch**: `main`
   - **Main file path**: `dashboard/app.py`
3. In **App Settings → Secrets**, add your Google Cloud Service Account JSON (grant it the **Vertex AI User** `roles/aiplatform.user` role):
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
