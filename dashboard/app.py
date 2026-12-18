import os
import sys
import json
import tempfile
import asyncio
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

# Load Google Cloud credentials from Streamlit Secrets
if "gcp_service_account" in st.secrets:
    st.success("Google Cloud credentials found in Streamlit Secrets")
    credentials_info = dict(st.secrets["gcp_service_account"])

    credentials_file = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        delete=False
    )

    json.dump(credentials_info, credentials_file)
    credentials_file.close()

    os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = credentials_file.name

os.environ["GOOGLE_CLOUD_PROJECT"] = "621543394058"
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "TRUE"

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from finwise_ai.agent import root_agent
