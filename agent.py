"""
agent.py — Ask the AI a question answered from your SQLite data.

Usage:
  python agent.py "What is the refund policy?"
  python agent.py          # interactive chat mode

Requires a GitHub Personal Access Token (free):
  1. Go to https://github.com/settings/tokens  (or https://github.com/settings/tokens?type=beta)
  2. Generate a token (no special scopes needed for GitHub Models)
  3. Run:  set GITHUB_TOKEN=ghp_...
"""
import os
import sys
from openai import OpenAI
from dotenv import load_dotenv
from db import init_db, get_all_documents

load_dotenv()  # loads GITHUB_TOKEN from .env file if present

# ---------------------------------------------------------------------------
# GitHub Models — free AI inference, OpenAI-compatible
# Endpoint: https://models.inference.ai.azure.com
# Token:    GitHub Personal Access Token  (set GITHUB_TOKEN env var)
# Models:   gpt-4o, gpt-4o-mini, Phi-3, Llama-3, Mistral, etc.
# ---------------------------------------------------------------------------

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

client = OpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=GITHUB_TOKEN,
)


def build_context() -> str:
    """Load all documents from SQLite and format them as context."""
    docs = get_all_documents()
    if not docs:
        return ""
    lines = []
    for doc in docs:
        lines.append(f"[{doc['title']}]\n{doc['content']}")
    return "\n\n---\n\n".join(lines)


def ask(question: str) -> str:
    """Send the question + DB context to OpenAI and return the answer."""
    context = build_context()
    if not context:
        return (
            "The database is empty. Please add some data first using:\n"
            "  python add_data.py"
        )

    system_prompt = (
        "You are a helpful assistant. Answer the user's question using ONLY "
        "the information provided in the context below. "
        "If the answer is not in the context, say so clearly.\n\n"
        "=== CONTEXT ===\n"
        f"{context}\n"
        "=== END CONTEXT ==="
    )

    response = client.chat.completions.create(
        model="gpt-4o-mini",   # free via GitHub Models; swap for "gpt-4o" or "Phi-3-medium-128k-instruct" etc.
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": question},
        ],
        temperature=0.2,
    )
    return response.choices[0].message.content.strip()


def interactive_mode():
    print("=== AI Agent — ask questions about your data (type 'quit' to exit) ===")
    while True:
        question = input("\nYou: ").strip()
        if question.lower() in ("quit", "exit", "q"):
            break
        if not question:
            continue
        print("\nAgent:", ask(question))


def main():
    if not GITHUB_TOKEN:
        print(
            "Error: GITHUB_TOKEN environment variable is not set.\n"
            "\n"
            "Steps to get a free GitHub token:\n"
            "  1. Go to https://github.com/settings/tokens\n"
            "  2. Click 'Generate new token' (classic or fine-grained, no extra scopes needed)\n"
            "  3. Copy the token and run:\n"
            "       set GITHUB_TOKEN=ghp_...your-token...\n"
        )
        sys.exit(1)

    init_db()

    if len(sys.argv) > 1:
        question = " ".join(sys.argv[1:])
        print("Agent:", ask(question))
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
