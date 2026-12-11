import os
from dotenv import load_dotenv
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq

load_dotenv()

# Initialize fast LLM and local embeddings
llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.3)
from langchain_google_genai import GoogleGenerativeAIEmbeddings
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")



def build_knowledge_base(uploaded_files):
    """Extracts text from uploaded PDFs, chunks it, and builds a FAISS index."""
    raw_text = ""
    for file in uploaded_files:
        reader = PdfReader(file)
        for page in reader.pages:
            raw_text += page.extract_text() or ""
    if not raw_text.strip():
            raise ValueError("No readable text found in the uploaded PDF.")

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    chunks = splitter.split_text(raw_text)
   
    vector_store = FAISS.from_texts(chunks, embedding=embeddings)
    return vector_store, raw_text[:12000]  # Return index + sample text for summaries

def generate_study_material(context_text, mode):
    """Generates summaries, flashcards, or quizzes from the material."""
    prompts = {
        "summary": "Create a structured, bullet-point summary of the key concepts in these notes:\n\n",
        "flashcards": "Generate 8 Q&A flashcards (Format: **Q:** ... **A:** ...) based strictly on these notes:\n\n",
        "quiz": "Create a 5-question multiple-choice quiz with 4 options (A-D) and an Answer Key at the bottom based strictly on these notes:\n\n"
    }
    response = llm.invoke(prompts[mode] + context_text)
    return response.content

def ask_grounded_question(vector_store, question):
    """Retrieves relevant chunks and answers strictly based on the material."""
    docs = vector_store.similarity_search(question, k=4)
    context = "\n\n".join([doc.page_content for doc in docs])
   
    prompt = (
        "Answer the question using ONLY the context below. "
        "If the answer is not in the context, say 'I cannot find this in the uploaded notes.'\n\n"
        f"Context:\n{context}\n\nQuestion: {question}"
    )
    response = llm.invoke(prompt)
    return response.content

import json

def generate_interactive_quiz(context_text):
    """Generates a 5-question MCQ quiz in clean JSON format."""
    prompt = (
        "Based strictly on these notes, create a 5-question multiple-choice quiz. "
        "Return ONLY a valid JSON list of objects (no markdown, no backticks, no extra text). "
        "Each object must have exact keys: 'question', 'options' (list of 4 strings), 'answer' (exact string matching one option), and 'explanation'.\n\n"
        + context_text
    )
    response = llm.invoke(prompt)
    content = response.content.strip()
    if content.startswith("```"):
        content = content.strip("`").replace("json\n", "", 1).strip()
    return json.loads(content)


