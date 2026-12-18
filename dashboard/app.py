import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import asyncio
import streamlit as st
from dotenv import load_dotenv

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from finwise_ai.agent import root_agent

load_dotenv("finwise_ai/.env")

APP_NAME = "finwise_ai"
USER_ID = "finwise_user"


@st.cache_resource
def setup_agent():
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


async def ask_agent(runner, session_id, prompt):
    message = types.Content(
        role="user",
        parts=[types.Part(text=prompt)],
    )

    response = ""

    async for event in runner.run_async(
        user_id=USER_ID,
        session_id=session_id,
        new_message=message,
    ):
        if event.is_final_response() and event.content:
            if event.content.parts:
                response = "\n".join(
                    part.text
                    for part in event.content.parts
                    if part.text
                )

    return response or "No response received. Please try again."


st.set_page_config(
    page_title="FinWise AI",
    page_icon="💰",
    layout="wide",
)

st.title("💰 FinWise AI")
st.caption("Your AI-powered Indian personal finance assistant")

with st.sidebar:
    st.header("FinWise AI")
    st.write("Financial education, calculations and research.")
    st.divider()
    st.write("**Available capabilities**")
    st.write("• EMI and SIP calculations")
    st.write("• Budget analysis")
    st.write("• Financial education")
    st.write("• Market research")
    st.write("• Fraud awareness")
    st.divider()
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.session_state.session_id = None
        st.rerun()


runner, session_service = setup_agent()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "session_id" not in st.session_state:
    st.session_state.session_id = None

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

prompt = st.chat_input("Ask FinWise AI a financial question...")

if prompt:
    st.session_state.messages.append(
        {"role": "user", "content": prompt}
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("FinWise AI is thinking..."):
            try:
                if st.session_state.session_id is None:
                    session = asyncio.run(
                        create_chat_session(session_service)
                    )
                    st.session_state.session_id = session.id

                answer = asyncio.run(
                    ask_agent(
                        runner,
                        st.session_state.session_id,
                        prompt,
                    )
                )

                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as error:
                st.error(f"Error: {error}")
