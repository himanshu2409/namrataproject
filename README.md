# SQLite + OpenAI AI Agent

Ask questions in plain English — the AI answers using **only your data** stored in SQLite.

## Setup

```bash
cd C:\Users\hyadav\sqlite-ai-agent

# 1. Create a virtual environment (recommended)
python -m venv venv
venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set your OpenAI API key
set OPENAI_API_KEY=sk-...your-key-here...
```

## Step 1 — Add your data

```bash
# Interactive mode (prompts for title + content)
python add_data.py

# One-shot (pass title and content directly)
python add_data.py --title "Refund Policy" --content "Customers can request a refund within 30 days."

# List all stored entries
python add_data.py --list

# Delete an entry by ID
python add_data.py --delete 3
```

## Step 2 — Ask the AI

```bash
# Single question
python agent.py "What is the refund policy?"

# Interactive chat mode
python agent.py
```

## Files

| File | Purpose |
|------|---------|
| `db.py` | SQLite helpers (create table, insert, query) |
| `add_data.py` | Add / list / delete data entries |
| `agent.py` | Ask OpenAI questions based on your data |
| `data.db` | SQLite database file (created automatically) |
