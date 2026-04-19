from groq import Groq
import os
from dotenv import load_dotenv
from snowflake_helper import store_chunks, search_chunks
import PyPDF2
import io

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def extract_text(uploaded_file):
    if uploaded_file.name.endswith(".pdf"):
        reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text
    else:
        return uploaded_file.read().decode("utf-8")

def chunk_text(text, chunk_size=500, overlap=50):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size - overlap):
        chunk = " ".join(words[i:i + chunk_size])
        if chunk:
            chunks.append(chunk)
    return chunks

def process_file(uploaded_file):
    text = extract_text(uploaded_file)
    chunks = chunk_text(text)
    store_chunks(uploaded_file.name, chunks)
    return len(chunks)

def answer_question(question):
    relevant_chunks = search_chunks(question)
    if not relevant_chunks:
        context = "No relevant notes found. Please upload some notes first."
    else:
        context = "\n\n".join(relevant_chunks)

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are Study Buddy, a helpful and friendly AI tutor. Answer the student's question based on their uploaded notes. If the answer isn't in the notes, say so honestly and give a general helpful answer. Keep answers clear and easy to understand."
            },
            {
                "role": "user",
                "content": f"NOTES:\n{context}\n\nQUESTION: {question}"
            }
        ],
        max_tokens=1024
    )
    return response.choices[0].message.content
