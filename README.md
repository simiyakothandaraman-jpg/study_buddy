# 🧠 Study Buddy

> AI-powered study assistant built with Snowflake + Groq LLaMA3 for AI Hackfest 2026

## What it does
Upload your lecture notes or study materials (PDF or TXT), then ask any question about them. Study Buddy retrieves the most relevant parts from Snowflake and uses Groq LLaMA3 AI to give you a clear, helpful answer.

## Tech Stack
- **Snowflake** — Cloud database to store and search note chunks
- **Groq LLaMA3** — Fast, free AI to answer questions
- **Streamlit** — Clean and colorful web UI
- **Python** — Backend logic

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/study-buddy.git
cd study-buddy
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up Snowflake
Run this SQL in your Snowflake worksheet:
```sql
CREATE DATABASE study_buddy;
USE DATABASE study_buddy;
CREATE SCHEMA main;

CREATE TABLE study_buddy.main.chunks (
    id STRING DEFAULT UUID_STRING(),
    filename STRING,
    chunk_text STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE IF NOT EXISTS users (
    id STRING DEFAULT UUID_STRING(),
    username STRING UNIQUE,
    password_hash STRING,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);
```

### 4. Configure environment
Copy `.env.example` to `.env` and fill in your credentials:
```
SNOWFLAKE_USER=your_username
SNOWFLAKE_PASSWORD=your_password
SNOWFLAKE_ACCOUNT=your_account_identifier
SNOWFLAKE_DATABASE=study_buddy
SNOWFLAKE_SCHEMA=main
GROQ_API_KEY=your_groq_api_key
```

### 5. Run the app
```bash
streamlit run app.py
```

## How it works
1. Sign up / Login
2. Upload a PDF or TXT file
3. Click ⚡ Process to store in Snowflake
4. Ask any question in the chat
5. Get smart AI answers based on your notes!

## Built for
AI Hackfest 2026 — MLH Hackathon
