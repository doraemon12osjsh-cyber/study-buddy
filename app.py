import streamlit as st
from rag_engine import build_knowledge_base, generate_study_material, ask_grounded_question

st.set_page_config(page_title="AI Study Buddy", layout="wide")
st.title("📚 AI Study Buddy & Quiz Generator")

# Initialize session state
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "sample_text" not in st.session_state:
    st.session_state.sample_text = ""
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar: File Upload & Knowledge Base Builder
with st.sidebar:
    st.header("1. Upload Study Material")
    uploaded_files = st.file_uploader("Upload Lecture Notes (PDF)", type=["pdf"], accept_multiple_files=True)
    
    if st.button("Build Knowledge Base", type="primary") and uploaded_files:
        with st.spinner("Processing notes and creating index..."):
            vs, text = build_knowledge_base(uploaded_files)
            st.session_state.vector_store = vs
            st.session_state.sample_text = text
            st.success("Knowledge base ready!")

# Main Interface: Tabs for Study Modes
if st.session_state.vector_store:
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Summary", "🗂️ Flashcards", "❓ Quiz", "💬 Grounded Q&A"])

    with tab1:
        if st.button("Generate Summary"):
            with st.spinner("Summarizing..."):
                st.markdown(generate_study_material(st.session_state.sample_text, "summary"))

    with tab2:
        if st.button("Generate Flashcards"):
            with st.spinner("Creating flashcards..."):
                st.markdown(generate_study_material(st.session_state.sample_text, "flashcards"))

    with tab3:
        if st.button("Generate Practice Quiz"):
            with st.spinner("Building quiz..."):
                st.markdown(generate_study_material(st.session_state.sample_text, "quiz"))

    with tab4:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        if prompt := st.chat_input("Ask a question about your notes..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                answer = ask_grounded_question(st.session_state.vector_store, prompt)
                st.markdown(answer)
                st.session_state.messages.append({"role": "assistant", "content": answer})
else:
    st.info("👈 Upload one or more PDF files in the sidebar and click **Build Knowledge Base** to get started.")


