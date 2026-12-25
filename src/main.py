import sys
from pathlib import Path

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
from src.core.config import CHAT_BOT_UI, AUTH_UI




st.set_page_config(page_title="Financial AI Assistant", page_icon="📊", layout="wide")

if st.session_state.get("access_token"):
    page = st.Page(CHAT_BOT_UI, title="Chatbot")
else:
    page = st.Page(AUTH_UI, title="Login")

st.navigation([page]).run()