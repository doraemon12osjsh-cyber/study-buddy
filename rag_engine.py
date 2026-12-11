import json
import os
import re
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

load_dotenv()

llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.3)
embeddings = GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")


def build_knowledge_base(uploaded_files):
  """Extracts text per PDF, builds a metadata-tagged FAISS index, and returns per-file texts."""
  splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
  all_docs = []
  files_text = {}

  for file in uploaded_files:
    reader = PdfReader(file)
    file_raw_text = ""
    for page in reader.pages:
      file_raw_text += page.extract_text() or ""

    if file_raw_text.strip():
      files_text[file.name] = file_raw_text[:15000]
      chunks = splitter.split_text(file_raw_text)
      for chunk in chunks:
        all_docs.append(
            Document(page_content=chunk, metadata={"source": file.name})
        )

  if not all_docs:
    raise ValueError("No readable text found in the uploaded PDF(s).")

  vector_store = FAISS.from_documents(all_docs, embedding=embeddings)
  return vector_store, files_text


def generate_smart_summary(context_text):
  """Generates a well-structured, easy-to-revise study summary."""
  prompt = (
      "You are an expert study tutor. Summarize the notes below into a clean,"
      " high-value study guide using this exact structure:\n### 🌟 Big Picture"
      " Overview\n(2-3 clear sentences explaining the main theme)\n\n### 📌"
      " Core Concepts & Definitions\n(Bullet points with **bold** key terms"
      " and simple explanations)\n\n### 💡 Quick Exam Takeaways\n(3-5"
      " must-remember facts or comparisons)\n\nNotes:\n"
      + context_text
  )
  response = llm.invoke(prompt)
  return response.content


def generate_flashcards_json(context_text):
  """Generates 8 active-recall flashcards in clean JSON format."""
  prompt = (
      "Based strictly on these notes, create 8 active-recall flashcards. "
      "Return ONLY a valid JSON list of objects (no markdown, no backticks, no"
      " extra text). Each object must have exact keys: 'front' (concise"
      " question or term) and 'back' (clear, concise answer).\n\nNotes:\n"
      + context_text
  )
  response = llm.invoke(prompt)
  content = response.content.strip()
  match = re.search(r"\[.*\]", content, re.DOTALL)
  if match:
    content = match.group(0)
  return json.loads(content)


def ask_grounded_question(vector_store, question, selected_source="All PDFs"):
  """Retrieves relevant chunks (optionally filtered by PDF) and answers strictly from notes."""
  if selected_source != "All PDFs":
    docs = vector_store.similarity_search(
        question, k=4, filter={"source": selected_source}
    )
  else:
    docs = vector_store.similarity_search(question, k=4)

  if not docs:
    return "I cannot find this in the selected PDF."

  context = "\n\n".join([doc.page_content for doc in docs])
  prompt = (
      "Answer the question using ONLY the context below. If the answer is not"
      " in the context, say 'I cannot find this in the uploaded"
      f" notes.'\n\nContext:\n{context}\n\nQuestion: {question}"
  )
  response = llm.invoke(prompt)
  return response.content


def generate_interactive_quiz(context_text):
  """Generates a 5-question MCQ quiz in clean JSON format."""
  prompt = (
      "Based strictly on these notes, create a 5-question multiple-choice"
      " quiz. Return ONLY a valid JSON list of objects (no markdown, no"
      " backticks, no extra text). Each object must have exact keys:"
      " 'question', 'options' (list of 4 strings), 'answer' (exact string"
      " matching one option), and 'explanation'.\n\nNotes:\n"
      + context_text
  )
  response = llm.invoke(prompt)
  content = response.content.strip()
  match = re.search(r"\[.*\]", content, re.DOTALL)
  if match:
    content = match.group(0)
  return json.loads(content)

