import asyncio
import json
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Configure Streamlit page first
st.set_page_config(
    page_title="FinWise AI | Personal Finance Intelligence",
    page_icon="💠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Add project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Load local .env if present (ignored in production / git)
load_dotenv(PROJECT_ROOT / "finwise_ai" / ".env", override=False)

APP_NAME = "finwise_ai"
USER_ID = "finwise_user"
MODEL_NAME = "gemini-3.8-flash"
VERTEX_LOCATION = "global"

SPECIALIST_AGENTS = [
    ("Financial Research", "RBI, SEBI, AMFI & statutory circulars"),
    ("Financial Calculation", "EMI, SIP, CAGR & inflation math"),
    ("Investment Analysis", "Mutual funds, PPF, NPS, FDs & SGBs"),
    ("Budget Analysis", "50/30/20 & zero-based budget plans"),
    ("Fraud Detection", "UPI scams, phishing & lending red flags"),
    ("Financial Comparison", "Side-by-side product evaluations"),
    ("Financial Education", "Concepts, guides & interactive quizzes"),
    ("Report Generation", "Structured multi-agent summaries"),
    ("Market Intelligence", "NIFTY/SENSEX & market fundamentals"),
]

EXAMPLE_PROMPTS = [
    "Calculate the EMI for a ₹25,00,000 home loan at 8.5% p.a. for 20 years.",
    "Analyze my ₹85,000 monthly income with ₹42,000 essential expenses using the 50/30/20 rule.",
    "Compare PPF vs ELSS mutual funds on returns, lock-in period, liquidity, and tax treatment.",
    "Check this message for scam red flags: 'Your KYC is suspended, click bit.ly/verify-upi and share OTP.'",
]


def _write_service_account_temp_file(credentials_info: dict) -> str:
    """Write service account JSON once to a restricted temp file and return its path."""
    credentials_file = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        prefix="finwise_gcp_",
        delete=False,
        encoding="utf-8",
    )
    json.dump(credentials_info, credentials_file)
    credentials_file.close()
    try:
        os.chmod(credentials_file.name, 0o600)
    except OSError:
        pass
    return credentials_file.name


def _has_local_adc() -> bool:
    """Check whether Google Cloud Application Default Credentials exist locally."""
    candidates = [
        Path.home() / ".config" / "gcloud" / "application_default_credentials.json",
    ]
    appdata = os.environ.get("APPDATA")
    if appdata:
        candidates.append(Path(appdata) / "gcloud" / "application_default_credentials.json")
    return any(path.is_file() for path in candidates)


@st.cache_resource(show_spinner=False)
def configure_vertex_auth() -> dict:
    """Configure Vertex AI authentication once per server process.

    Supports:
    1. Streamlit Secrets (`gcp_service_account` table)
    2. Environment variable `GCP_SERVICE_ACCOUNT_JSON` (raw JSON string)
    3. Existing `GOOGLE_APPLICATION_CREDENTIALS` file + `GOOGLE_CLOUD_PROJECT`
    4. Local gcloud Application Default Credentials (ADC) + `GOOGLE_CLOUD_PROJECT`
    """
    os.environ["GOOGLE_CLOUD_LOCATION"] = VERTEX_LOCATION
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "TRUE"

    # 1. Streamlit Secrets
    try:
        if "gcp_service_account" in st.secrets:
            credentials_info = dict(st.secrets["gcp_service_account"])
            project_id = credentials_info.get("project_id")
            if not project_id:
                return {
                    "configured": False,
                    "mode": "Streamlit Secrets",
                    "project_id": None,
                    "error": "`gcp_service_account` in Streamlit Secrets is missing `project_id`.",
                }
            cred_path = _write_service_account_temp_file(credentials_info)
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred_path
            os.environ["GOOGLE_CLOUD_PROJECT"] = str(project_id)
            return {
                "configured": True,
                "mode": "Streamlit Secrets (Service Account)",
                "project_id": str(project_id),
                "error": None,
            }
    except Exception:
        # st.secrets raises if no secrets.toml exists; fall through to env/ADC
        pass

    # 2. GCP_SERVICE_ACCOUNT_JSON environment variable
    sa_json_env = os.environ.get("GCP_SERVICE_ACCOUNT_JSON", "").strip()
    if sa_json_env:
        try:
            credentials_info = json.loads(sa_json_env)
            project_id = credentials_info.get("project_id") or os.environ.get("GOOGLE_CLOUD_PROJECT")
            if not project_id:
                return {
                    "configured": False,
                    "mode": "Environment JSON",
                    "project_id": None,
                    "error": "`GCP_SERVICE_ACCOUNT_JSON` is missing `project_id`.",
                }
            cred_path = _write_service_account_temp_file(credentials_info)
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = cred_path
            os.environ["GOOGLE_CLOUD_PROJECT"] = str(project_id)
            return {
                "configured": True,
                "mode": "Environment Variable (Service Account)",
                "project_id": str(project_id),
                "error": None,
            }
        except json.JSONDecodeError as exc:
            return {
                "configured": False,
                "mode": "Environment JSON",
                "project_id": None,
                "error": f"Invalid JSON in `GCP_SERVICE_ACCOUNT_JSON`: {exc}",
            }

    # 3. GOOGLE_APPLICATION_CREDENTIALS file path
    gac_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip()
    if gac_path and Path(gac_path).is_file():
        project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
        if not project_id:
            try:
                with open(gac_path, "r", encoding="utf-8") as f:
                    project_id = json.load(f).get("project_id", "")
            except Exception:
                project_id = ""
        if project_id:
            os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
            return {
                "configured": True,
                "mode": "Service Account File",
                "project_id": project_id,
                "error": None,
            }

    # 4. Local Application Default Credentials (ADC)
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "").strip()
    if project_id and not project_id.startswith("Client(") and _has_local_adc():
        return {
            "configured": True,
            "mode": "Local ADC",
            "project_id": project_id,
            "error": None,
        }

    return {
        "configured": False,
        "mode": "Not Configured",
        "project_id": None,
        "error": (
            "Vertex AI credentials are not configured. Add `[gcp_service_account]` to "
            "Streamlit Secrets (or `.streamlit/secrets.toml` locally), or set "
            "`GOOGLE_APPLICATION_CREDENTIALS` and `GOOGLE_CLOUD_PROJECT`."
        ),
    }


def run_async(coro):
    """Execute an async coroutine safely whether or not an event loop is running."""
    try:
        asyncio.get_running_loop()
    except RuntimeError:
        return asyncio.run(coro)
    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(asyncio.run, coro).result()


@st.cache_resource(show_spinner=False)
def setup_agent():
    """Initialize ADK Runner and InMemorySessionService after auth is configured."""
    from google.adk.runners import Runner
    from google.adk.sessions import InMemorySessionService
    from finwise_ai.agent import root_agent

    session_service = InMemorySessionService()
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )
    return runner, session_service


async def create_chat_session(session_service):
    return await session_service.create_session(
        app_name=APP_NAME,
        user_id=USER_ID,
    )


async def ask_agent(runner, session_service, session_id: str, prompt: str) -> tuple[str, str]:
    """Send a prompt to the ADK root_agent and return (response_text, active_session_id)."""
    from google.genai import types

    existing = await session_service.get_session(
        app_name=APP_NAME,
        user_id=USER_ID,
        session_id=session_id,
    )
    if existing is None:
        new_session = await create_chat_session(session_service)
        session_id = new_session.id

    message = types.Content(
        role="user",
        parts=[types.Part(text=prompt)],
    )

    final_chunks = []
    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message,
    ):
        if event.is_final_response() and event.content and event.content.parts:
            text = "\n".join(
                part.text for part in event.content.parts if getattr(part, "text", None)
            ).strip()
            if text:
                final_chunks.append(text)

    response_text = "\n\n".join(final_chunks).strip()
    if not response_text:
        raise RuntimeError(
            "The agent completed without returning a text response. Please rephrase your question and try again."
        )
    return response_text, session_id


def inject_custom_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {
            --fw-bg: #070D19;
            --fw-surface: #0D1628;
            --fw-card: #111D35;
            --fw-border: rgba(56, 189, 248, 0.16);
            --fw-blue: #38BDF8;
            --fw-primary: #2563EB;
            --fw-teal: #14B8A6;
            --fw-text: #F1F5F9;
            --fw-muted: #94A3B8;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }

        .stApp {
            background: radial-gradient(circle at 15% 10%, rgba(37, 99, 235, 0.12), transparent 38%),
                        radial-gradient(circle at 85% 15%, rgba(20, 184, 166, 0.10), transparent 35%),
                        var(--fw-bg);
            color: var(--fw-text);
        }

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #091122 0%, #070D19 100%);
            border-right: 1px solid var(--fw-border);
        }

        .fw-brand {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 6px 0 12px 0;
        }

        .fw-logo {
            width: 40px;
            height: 40px;
            border-radius: 10px;
            background: linear-gradient(135deg, #2563EB 0%, #14B8A6 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 18px;
            color: #FFFFFF;
            box-shadow: 0 4px 16px rgba(20, 184, 166, 0.25);
            flex-shrink: 0;
        }

        .fw-brand-title {
            font-size: 1.15rem;
            font-weight: 700;
            color: #F8FAFC;
            line-height: 1.2;
        }

        .fw-brand-sub {
            font-size: 0.78rem;
            color: var(--fw-muted);
        }

        .fw-status-card {
            background: var(--fw-card);
            border: 1px solid var(--fw-border);
            border-radius: 12px;
            padding: 12px 14px;
            margin: 10px 0 14px 0;
        }

        .fw-status-row {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.84rem;
            font-weight: 600;
        }

        .fw-dot-ok {
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #14B8A6;
            box-shadow: 0 0 8px #14B8A6;
            display: inline-block;
        }

        .fw-dot-err {
            width: 9px;
            height: 9px;
            border-radius: 50%;
            background: #EF4444;
            box-shadow: 0 0 8px #EF4444;
            display: inline-block;
        }

        .fw-status-meta {
            margin-top: 6px;
            font-size: 0.75rem;
            color: var(--fw-muted);
            line-height: 1.45;
        }

        .fw-agent-pill {
            background: rgba(17, 29, 53, 0.85);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 8px;
            padding: 7px 10px;
            margin-bottom: 6px;
        }

        .fw-agent-name {
            font-size: 0.80rem;
            font-weight: 600;
            color: #E2E8F0;
        }

        .fw-agent-desc {
            font-size: 0.72rem;
            color: var(--fw-muted);
        }

        /* Hero banner */
        .fw-hero {
            background: linear-gradient(135deg, rgba(17, 29, 53, 0.95) 0%, rgba(13, 22, 40, 0.95) 100%);
            border: 1px solid var(--fw-border);
            border-radius: 16px;
            padding: 22px 26px;
            margin-bottom: 18px;
            box-shadow: 0 10px 30px rgba(0, 0, 0, 0.28);
        }

        .fw-hero-badge {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: #2DD4BF;
            background: rgba(20, 184, 166, 0.12);
            border: 1px solid rgba(20, 184, 166, 0.30);
            border-radius: 999px;
            padding: 3px 10px;
            margin-bottom: 10px;
        }

        .fw-hero h1 {
            margin: 0 0 6px 0;
            font-size: 1.75rem;
            font-weight: 700;
            color: #F8FAFC;
        }

        .fw-hero p {
            margin: 0;
            font-size: 0.95rem;
            color: var(--fw-muted);
            max-width: 720px;
        }

        /* Feature cards */
        .fw-card {
            background: var(--fw-card);
            border: 1px solid var(--fw-border);
            border-radius: 14px;
            padding: 16px 18px;
            height: 100%;
        }

        .fw-card-title {
            font-size: 0.94rem;
            font-weight: 600;
            color: #38BDF8;
            margin-bottom: 5px;
        }

        .fw-card-body {
            font-size: 0.83rem;
            color: var(--fw-muted);
            line-height: 1.45;
        }

        /* Chat bubbles */
        [data-testid="stChatMessage"] {
            background: rgba(17, 29, 53, 0.72);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 14px;
            padding: 14px 16px;
            margin-bottom: 10px;
        }

        /* Example prompt buttons */
        div.stButton > button {
            border-radius: 10px;
            border: 1px solid rgba(56, 189, 248, 0.24);
            background: rgba(17, 29, 53, 0.85);
            color: #E2E8F0;
            font-size: 0.84rem;
            font-weight: 500;
            text-align: left;
            transition: all 0.18s ease;
        }

        div.stButton > button:hover {
            border-color: #14B8A6;
            background: rgba(20, 184, 166, 0.14);
            color: #FFFFFF;
        }

        @media (max-width: 768px) {
            .fw-hero {
                padding: 16px 18px;
            }
            .fw-hero h1 {
                font-size: 1.35rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(auth_status: dict):
    with st.sidebar:
        st.markdown(
            """
            <div class="fw-brand">
                <div class="fw-logo">FW</div>
                <div>
                    <div class="fw-brand-title">FinWise AI</div>
                    <div class="fw-brand-sub">Indian Personal Finance Suite</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        dot_class = "fw-dot-ok" if auth_status["configured"] else "fw-dot-err"
        status_label = "Vertex AI Connected" if auth_status["configured"] else "Action Required"
        project_display = auth_status["project_id"] or "Not set"
        st.markdown(
            f"""
            <div class="fw-status-card">
                <div class="fw-status-row">
                    <span class="{dot_class}"></span>
                    <span>{status_label}</span>
                </div>
                <div class="fw-status-meta">
                    Auth: {auth_status["mode"]}<br>
                    Project: {project_display}<br>
                    Model: {MODEL_NAME} ({VERTEX_LOCATION})
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if st.button("✨ New Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.session_state.pending_prompt = None
            st.rerun()

        st.markdown("### 9 Specialist Agents")
        with st.expander("View active multi-agent roster", expanded=False):
            for name, desc in SPECIALIST_AGENTS:
                st.markdown(
                    f"""
                    <div class="fw-agent-pill">
                        <div class="fw-agent-name">{name}</div>
                        <div class="fw-agent-desc">{desc}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

        st.caption(
            "Educational & research tool only. Verify statutory circulars and consult a SEBI-registered advisor for personalized investment decisions."
        )


def render_welcome_screen():
    col1, col2, col3, col4 = st.columns(4)
    cards = [
        ("Calculations", "Step-by-step EMI, SIP, CAGR, compound interest & inflation math in INR (₹)."),
        ("Budget & Tax", "50/30/20 & zero-based budgeting, emergency fund targets & tax rules."),
        ("Market & Rules", "Live Google Search for RBI, SEBI, AMFI circulars & market fundamentals."),
        ("Fraud Shield", "Analyze suspicious SMS, WhatsApp, or UPI messages for scam red flags."),
    ]
    for col, (title, body) in zip([col1, col2, col3, col4], cards):
        with col:
            st.markdown(
                f"""
                <div class="fw-card">
                    <div class="fw-card-title">{title}</div>
                    <div class="fw-card-body">{body}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("#### Try an example question")
    q_col1, q_col2 = st.columns(2)
    for idx, example in enumerate(EXAMPLE_PROMPTS):
        target_col = q_col1 if idx % 2 == 0 else q_col2
        with target_col:
            if st.button(example, key=f"example_{idx}", use_container_width=True):
                st.session_state.pending_prompt = example
                st.rerun()


def main():
    inject_custom_css()
    auth_status = configure_vertex_auth()
    render_sidebar(auth_status)

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None

    st.markdown(
        """
        <div class="fw-hero">
            <div class="fw-hero-badge">Multi-Agent Vertex AI • 9 Specialists</div>
            <h1>FinWise AI</h1>
            <p>Ask about loan EMIs, SIP projections, Indian tax &amp; investment vehicles, budgeting, RBI/SEBI circulars, or suspicious financial messages.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not auth_status["configured"]:
        st.error(auth_status["error"])
        st.info(
            "For **Streamlit Community Cloud**, open **App Settings → Secrets** and add your "
            "Google Cloud Service Account JSON under `[gcp_service_account]` with the **Vertex AI User** (`roles/aiplatform.user`) role."
        )
        return

    try:
        runner, session_service = setup_agent()
    except Exception as exc:
        st.error(f"Failed to initialize FinWise AI agents: {exc}")
        return

    if not st.session_state.messages:
        render_welcome_screen()

    for message in st.session_state.messages:
        avatar = "👤" if message["role"] == "user" else "💠"
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])

    typed_prompt = st.chat_input("Ask FinWise AI a personal finance question...")
    prompt = typed_prompt or st.session_state.pending_prompt
    if st.session_state.pending_prompt:
        st.session_state.pending_prompt = None

    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(prompt)

        with st.chat_message("assistant", avatar="💠"):
            with st.spinner("Coordinating FinWise specialist agents..."):
                try:
                    if st.session_state.session_id is None:
                        session = run_async(create_chat_session(session_service))
                        st.session_state.session_id = session.id

                    answer, active_session_id = run_async(
                        ask_agent(
                            runner,
                            session_service,
                            st.session_state.session_id,
                            prompt,
                        )
                    )
                    st.session_state.session_id = active_session_id
                    st.markdown(answer)
                    st.session_state.messages.append({"role": "assistant", "content": answer})
                except Exception as exc:
                    st.error(f"Agent execution error: {exc}")


if __name__ == "__main__":
    main()
