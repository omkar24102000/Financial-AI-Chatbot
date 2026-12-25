import streamlit as st

from src.finbert_embeddings import FinBERTEmbedding
from src.llm_generator import run_assistant_chat


@st.cache_resource  # load the model only once
def load_embedding_model():
    return FinBERTEmbedding()


embedding_model = load_embedding_model()
user = st.session_state["user"]

st.title("📊 Financial AI Assistant")

with st.sidebar:
    model = st.selectbox("Select LLM", ["qwen3:4b", "qwen3:1.7b"])
    st.write(f"Welcome, {user['email']}")
    st.write(f"Account ID: {user['account_id']}")
    if st.button("Logout"):
        st.session_state.clear()
        st.rerun()

st.session_state.setdefault("messages", [])
st.session_state.setdefault("llm_history", [])

# redraw old messages on every rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask your financial question...")

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            answer, history = run_assistant_chat(
                question,
                embedding_model,
                account_id=user["account_id"],
                chat_history=st.session_state.llm_history,
                # model=model,  # enable after adding this parameter to the function
            )
        st.write(answer)

    st.session_state.llm_history = history
    st.session_state.messages += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]