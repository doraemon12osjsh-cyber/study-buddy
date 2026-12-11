
from rag_engine import (
    ask_grounded_question,
    build_knowledge_base,
    generate_flashcards_json,
    generate_interactive_quiz,
    generate_smart_summary,
)
import streamlit as st

st.set_page_config(page_title="Study Atelier", page_icon="🌷", layout="wide")

# --- PINTEREST-INSPIRED AESTHETIC CSS ---
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@400;500;600;700&display=swap');

.stApp {
    background-color: #FAF7F2;
    color: #3D352E;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #2F2721 !important;
}

section[data-testid="stSidebar"] {
    background-color: #F3ECE2 !important;
    border-right: 1px solid #E6DDD0;
}

.stButton > button {
    background-color: #E8C5C0 !important;
    color: #2F2721 !important;
    border: none !important;
    border-radius: 20px !important;
    padding: 0.5rem 1.4rem !important;
    font-weight: 600 !important;
    box-shadow: 0 4px 12px rgba(232, 197, 192, 0.35);
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background-color: #DFAFA8 !important;
    transform: translateY(-1px);
}

.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background-color: #F3ECE2;
    padding: 6px;
    border-radius: 25px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 20px;
    padding: 8px 18px;
    color: #5C5046;
    font-weight: 500;
}

.stTabs [aria-selected="true"] {
    background-color: #FFFFFF !important;
    color: #2F2721 !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.summary-paper {
    background-color: #FFFFFF;
    border: 1px solid #EAE2D6;
    border-radius: 22px;
    padding: 28px 32px;
    box-shadow: 0 8px 24px rgba(61, 53, 46, 0.05);
    margin-top: 12px;
}

.flashcard-front {
    background: linear-gradient(135deg, #FFFDFB 0%, #F9EFEA 100%);
    border: 1.5px solid #EAD8D1;
    border-radius: 26px;
    padding: 55px 40px;
    min-height: 270px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    box-shadow: 0 12px 30px rgba(180, 145, 135, 0.12);
    margin: 15px 0;
}

.flashcard-back {
    background: linear-gradient(135deg, #F4F7F2 0%, #E7EFE4 100%);
    border: 1.5px solid #CEDCC9;
    border-radius: 26px;
    padding: 55px 40px;
    min-height: 270px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    box-shadow: 0 12px 30px rgba(135, 160, 130, 0.14);
    margin: 15px 0;
}

.card-badge {
    font-size: 0.78rem;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    font-weight: 700;
    color: #8C7A6B;
    margin-bottom: 14px;
}

.card-text {
    font-family: 'Playfair Display', serif;
    font-size: 1.45rem;
    color: #2F2721;
    line-height: 1.5;
}
</style>
""",
    unsafe_allow_html=True,
)

# --- PERSISTENT SESSION STATE ---
defaults = {
    "vector_store": None,
    "files_text": {},
    "summary_output": "",
    "flashcards": [],
    "fc_index": 0,
    "fc_flipped": False,
    "quiz_data": None,
    "quiz_submitted": False,
    "messages": [],
}

for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

st.title("🌷 Study Atelier")
st.caption(
    "Your aesthetic, distraction-free workspace for notes, active-recall "
    "flashcards & quizzes"
)

# --- SIDEBAR ---
with st.sidebar:
    st.header("📂 Study Materials")

    uploaded_files = st.file_uploader(
        "Upload PDF notes",
        type=["pdf"],
        accept_multiple_files=True,
    )

    if st.button("✨ Build Knowledge Base"):
        if uploaded_files:
            with st.spinner("Organizing your study notes..."):
                try:
                    vs, f_texts = build_knowledge_base(uploaded_files)

                    st.session_state.vector_store = vs
                    st.session_state.files_text = f_texts
                    st.session_state.summary_output = ""
                    st.session_state.flashcards = []
                    st.session_state.fc_index = 0
                    st.session_state.fc_flipped = False
                    st.session_state.quiz_data = None
                    st.session_state.quiz_submitted = False
                    st.session_state.messages = []

                    st.success(f"Ready! Loaded {len(f_texts)} PDF(s).")

                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.warning("Upload at least one PDF first.")

    selected_pdf = "All PDFs"

    if st.session_state.files_text:
        st.divider()
        st.subheader("🎯 Active Source")

        pdf_options = ["All PDFs"] + list(st.session_state.files_text.keys())

        selected_pdf = st.selectbox(
            "Study from:",
            pdf_options,
        )


def get_selected_context():
    if selected_pdf == "All PDFs":
        combined = "\n\n---\n\n".join(
            st.session_state.files_text.values()
        )
        return combined[:15000]

    return st.session_state.files_text[selected_pdf]


# --- MAIN TABS ---
if st.session_state.vector_store:

    tab1, tab2, tab3, tab4 = st.tabs([
        "📄 Smart Summary",
        "🃏 Flashcards",
        "📝 Practice Quiz",
        "💬 Ask Your Notes",
    ])

    # TAB 1: STRUCTURED SUMMARY
    with tab1:

        if st.button("✨ Generate Smart Summary"):
            with st.spinner(f"Crafting summary from {selected_pdf}..."):
                st.session_state.summary_output = generate_smart_summary(
                    get_selected_context()
                )

        if st.session_state.summary_output:
            st.markdown(
                f'<div class="summary-paper">{st.session_state.summary_output}</div>',
                unsafe_allow_html=True,
            )

    # TAB 2: INTERACTIVE FLIP FLASHCARDS
    with tab2:

        col_gen, col_info = st.columns([1, 2])

        with col_gen:
            if st.button("🃏 Create Flashcard Deck"):
                with st.spinner(f"Creating deck from {selected_pdf}..."):
                    try:
                        st.session_state.flashcards = generate_flashcards_json(
                            get_selected_context()
                        )
                        st.session_state.fc_index = 0
                        st.session_state.fc_flipped = False

                    except Exception as e:
                        st.error(f"Could not generate flashcards: {e}")

        if st.session_state.flashcards:

            cards = st.session_state.flashcards
            idx = st.session_state.fc_index
            current_card = cards[idx]

            st.markdown(
                f"<p style='text-align:center; color:#8C7A6B; font-weight:600;'>"
                f"Card {idx + 1} of {len(cards)}</p>",
                unsafe_allow_html=True,
            )

            # Display Front or Back
            if not st.session_state.fc_flipped:
                st.markdown(
                    f"""
                    <div class="flashcard-front">
                        <div class="card-badge">Question • Front</div>
                        <div class="card-text">{current_card['front']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""
                    <div class="flashcard-back">
                        <div class="card-badge">Answer • Back</div>
                        <div class="card-text">{current_card['back']}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # Navigation & Flip Controls
            c1, c2, c3 = st.columns([1, 1.2, 1])

            with c1:
                if st.button("⬅️ Previous", use_container_width=True):
                    st.session_state.fc_index = (idx - 1) % len(cards)
                    st.session_state.fc_flipped = False
                    st.rerun()

            with c2:
                flip_label = (
                    "🔄 Flip to Question"
                    if st.session_state.fc_flipped
                    else "✨ Flip to Answer"
                )

                if st.button(flip_label, use_container_width=True):
                    st.session_state.fc_flipped = not st.session_state.fc_flipped
                    st.rerun()

            with c3:
                if st.button("Next ➡️", use_container_width=True):
                    st.session_state.fc_index = (idx + 1) % len(cards)
                    st.session_state.fc_flipped = False
                    st.rerun()

    # TAB 3: INTERACTIVE MCQ QUIZ
    with tab3:

        if st.button("📝 Generate Practice Quiz"):
            with st.spinner(f"Building quiz from {selected_pdf}..."):
                try:
                    st.session_state.quiz_data = generate_interactive_quiz(
                        get_selected_context()
                    )
                    st.session_state.quiz_submitted = False

                except Exception as e:
                    st.error(f"Could not generate quiz. Try again. ({e})")

        if st.session_state.quiz_data:

            with st.form("practice_quiz_form"):

                for i, q in enumerate(st.session_state.quiz_data):
                    st.markdown(f"**{i + 1}. {q['question']}**")

                    st.radio(
                        "Select an option:",
                        q["options"],
                        key=f"quiz_q_{i}",
                        index=None,
                        label_visibility="collapsed",
                    )

                    st.write("---")

                if st.form_submit_button("✅ Submit Answers"):
                    st.session_state.quiz_submitted = True

            if st.session_state.quiz_submitted:

                score = 0

                for i, q in enumerate(st.session_state.quiz_data):
                    selected = st.session_state.get(f"quiz_q_{i}")
                    correct = q["answer"]
                    explanation = q.get("explanation", "")

                    if selected == correct:
                        score += 1
                        st.success(
                            f"**Q{i + 1}: Correct!** ({correct})\n\n{explanation}"
                        )
                    else:
                        st.error(
                            f"**Q{i + 1}: Incorrect.** You selected: *{selected}* | "
                            f"**Right Answer:** {correct}\n\n{explanation}"
                        )

                st.info(
                    f"### 🌸 Final Score: {score} / "
                    f"{len(st.session_state.quiz_data)}"
                )

    # TAB 4: GROUNDED CHAT
    with tab4:

        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

        prompt = st.chat_input(
            f"Ask a question about {selected_pdf}..."
        )

        if prompt:
            st.session_state.messages.append(
                {"role": "user", "content": prompt}
            )

            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                answer = ask_grounded_question(
                    st.session_state.vector_store,
                    prompt,
                    selected_pdf,
                )

                st.markdown(answer)

            st.session_state.messages.append(
                {"role": "assistant", "content": answer}
            )

else:
    st.info(
        "🌷 Upload your study PDFs in the sidebar and click Build Knowledge "
        "Base to begin."
    )


