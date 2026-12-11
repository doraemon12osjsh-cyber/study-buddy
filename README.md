# 📚 AI Study Buddy & Quiz Generator

An AI-powered RAG (Retrieval-Augmented Generation) study assistant built with **Streamlit**, **LangChain**, **Groq**, and **Google Gemini Embeddings**. Upload your study PDFs to generate summaries, flashcards, interactive MCQs, and ask grounded questions directly from your notes.

## ✨ Features
- **📄 Smart Summary:** Generates concise bullet-point study notes.
- **🗂️ Flashcards:** Creates active-recall Q&A flashcards.
- **📝 Interactive Quiz:** Generates multiple-choice questions with instant right/wrong feedback, explanations, and scoring.
- **💬 Grounded Q&A Chat:** Answers questions strictly based on your uploaded documents using FAISS vector search.

## 🚀 How to Run Locally
1. Clone the repository and navigate to the project folder.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the root directory and add your API keys:
   ```env
   GROQ_API_KEY=your_groq_api_key
   GOOGLE_API_KEY=your_google_gemini_api_key
   ```
4. Run the Streamlit app:
   ```bash
   streamlit run app.py
   ```
