🌷 Study Atelier — AI Study Buddy & Quiz Generator

An aesthetic, distraction-free RAG (Retrieval-Augmented Generation) study workspace built with Streamlit, LangChain, Groq, Google Gemini Embeddings, and FAISS. Upload your PDF lecture notes to generate structured study guides, interactive flip-card flashcards, graded multiple-choice quizzes, and grounded Q&A answers.

✨ Features

• 🎨 Pinterest-Inspired Aesthetic UI: Warm cream and pastel tones with clean typography (Playfair Display & DM Sans) designed for calm, focused revision.
• 🎯 Per-PDF Source Filtering: Upload multiple PDFs at once and study from All PDFs combined or isolate a single PDF across every tab.
• 📄 Structured Smart Summaries: Turns raw notes into an organized study guide with a Big Picture Overview, Core Concepts & Definitions, and Quick Exam Takeaways.
• 🃏 Interactive Flip-Card Flashcards: Active-recall flashcards with Flip to Answer, Previous, and Next navigation controls.
• 📝 Graded Interactive MCQ Quiz: Generates multiple-choice questions with clickable radio options, instant right/wrong feedback, explanations, and final scoring.
• 💬 Grounded Q&A Chat: Ask questions strictly anchored to your uploaded documents via FAISS similarity search—preventing hallucinations.
• 💾 Persistent Session State: Switch freely between Summary, Flashcards, Quiz, and Chat tabs without losing your generated progress.

🛠️ Tech Stack

• Frontend & UI: Streamlit + Custom CSS
• Orchestration: LangChain
• LLM Inference: Groq (openai/gpt-oss-120b)
• Embeddings: Google Generative AI (models/gemini-embedding-001)
• Vector Database: FAISS (CPU)
• PDF Parsing: pypdf

📂 Project Structure

Show Code
Download diagram SVG

🚀 How to Run Locally

1. Clone the repository:bash
git clone https://github.com/doraemon12osjsh-cyber/study-buddy.git
cd study-buddy
Use code with caution.
2. Create and activate a virtual environment (recommended):bash
python -m venv .venv
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
Use code with caution.
3. Install dependencies:bash
pip install -r requirements.txt
Use code with caution.
4. Set up your API keys:
Create a .env file in the root directory and add your keys:env
GROQ_API_KEY=your_groq_api_key_here
GOOGLE_API_KEY=your_google_gemini_api_key_here
Use code with caution.
5. Launch the app:bash
streamlit run app.py
Use code with caution.