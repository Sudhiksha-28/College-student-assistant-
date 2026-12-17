import os
import re
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
from assistant import StudyAssistant, load_documents, estimate_tokens

st.set_page_config(page_title="College Study Assistant", page_icon="🎓", layout="wide")
st.title("🎓 College Study Assistant")
st.caption("A grounded study helper that answers from your uploaded notes and shows its sources.")

with st.sidebar:
    st.header("Settings")
    use_openai = st.toggle("Use OpenAI for answer generation", value=bool(os.getenv("OPENAI_API_KEY")))
    st.caption("Without an API key, the app uses a local extractive answer mode.")
    if use_openai and not os.getenv("OPENAI_API_KEY"):
        st.warning("Set OPENAI_API_KEY in your environment or .env file to enable OpenAI.")
    st.divider()
    st.subheader("Add study materials")
    uploads = st.file_uploader("Upload PDF, TXT or MD files", type=["pdf", "txt", "md"], accept_multiple_files=True)
    if st.button("Load uploaded notes", use_container_width=True):
        docs = load_documents(uploads or [])
        if docs:
            st.session_state["documents"] = docs
            st.success(f"Loaded {len(docs)} text section(s).")
        else:
            st.warning("No readable text found. Try a text-based PDF or TXT/MD file.")

if "documents" not in st.session_state:
    st.session_state["documents"] = []
if "assistant" not in st.session_state:
    st.session_state["assistant"] = StudyAssistant()
if "history" not in st.session_state:
    st.session_state["history"] = []

st.info("To begin, upload your class notes in the sidebar. You can also try the built-in sample notes below.")
if not st.session_state["documents"]:
    if st.button("Load built-in sample notes"):
        sample_path = os.path.join("data", "sample_notes.txt")
        st.session_state["documents"] = load_documents([sample_path])
        st.success("Sample notes loaded.")

if st.session_state["documents"]:
    st.success(f"Knowledge base ready: {len(st.session_state['documents'])} section(s)")
else:
    st.warning("No notes loaded yet. The assistant will ask you to upload notes before answering.")

for item in st.session_state["history"]:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
        if item.get("sources"):
            st.caption("Sources: " + ", ".join(item["sources"]))

question = st.chat_input("Ask a question from your study notes...")
if question:
    st.session_state["history"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    assistant = st.session_state["assistant"]
    with st.chat_message("assistant"):
        result = assistant.answer(question, st.session_state["documents"], use_openai=use_openai)
        st.markdown(result["answer"])
        if result["sources"]:
            st.caption("Sources: " + ", ".join(result["sources"]))
        st.caption(
            f"Estimated input tokens: {result['input_tokens']} · "
            f"Estimated output tokens: {result['output_tokens']} · "
            f"Mode: {result['mode']}"
        )
    st.session_state["history"].append({
        "role": "assistant", "content": result["answer"], "sources": result["sources"]
    })

with st.expander("How this assistant stays grounded"):
    st.markdown("""
    1. It searches the uploaded notes for relevant sections.
    2. It answers only when the notes contain relevant information.
    3. It refuses off-topic and unsafe requests.
    4. It displays source labels and token estimates.
    5. The evaluation script tests expected answers and guardrails.
    """)
