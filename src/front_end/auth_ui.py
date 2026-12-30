import requests
import streamlit as st
import  os


API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.title("Financial AI Assistant")
choice = st.radio("Select", ["Login", "Signup"], horizontal=True)
email = st.text_input("Email")
password = st.text_input("Password", type="password")

if st.button("Create Account" if choice == "Signup" else "Login"):
    endpoint = "signup" if choice == "Signup" else "login"
    try:
        response = requests.post(
            f"{API_URL}/{endpoint}",
            json={"email": email, "password": password},
            timeout=10,
        )
    except requests.RequestException:
        st.error("Cannot reach the API. Is FastAPI running?")
        st.stop()

    if response.status_code == 422:
        st.error("Enter a valid email and a password of at least 8 characters.")
    elif not response.ok:
        st.error(f"{choice} failed (status {response.status_code})")
    elif choice == "Signup":
        st.success("Signup successful. Please login.")
        st.info(f"Account ID: {response.json()['account_id']}")
    else:
        data = response.json()
        st.session_state.access_token = data["access_token"]
        st.session_state.user = data["user"]
        st.rerun()  # local_main.py now shows the chat page