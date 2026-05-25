"""
add_data.py — Add custom data to the SQLite database.

Usage:
  python add_data.py                        # interactive mode
  python add_data.py --title "T" --content "C"  # one-shot mode
  python add_data.py --list                 # list all entries
  python add_data.py --delete 3             # delete entry with id=3
"""
import argparse
from db import init_db, add_document, get_all_documents, delete_document


def interactive_mode():
    print("=== Add data to the database (type 'quit' to exit) ===")
    while True:
        title = input("\nTitle (or 'quit'): ").strip()
        if title.lower() == "quit":
            break
        if not title:
            print("Title cannot be empty.")
            continue
        content = input("Content: ").strip()
        if not content:
            print("Content cannot be empty.")
            continue
        add_document(title, content)


def list_documents():
    docs = get_all_documents()
    if not docs:
        print("No documents found.")
        return
    print(f"\n{'ID':<5} {'TITLE':<30} CONTENT")
    print("-" * 80)
    for doc in docs:
        preview = doc["content"][:60].replace("\n", " ")
        if len(doc["content"]) > 60:
            preview += "..."
        print(f"{doc['id']:<5} {doc['title']:<30} {preview}")


def main():
    init_db()
    parser = argparse.ArgumentParser(description="Manage SQLite data entries")
    parser.add_argument("--title",   help="Title of the entry")
    parser.add_argument("--content", help="Content of the entry")
    parser.add_argument("--list",    action="store_true", help="List all entries")
    parser.add_argument("--delete",  type=int, metavar="ID", help="Delete entry by ID")
    args = parser.parse_args()

    if args.list:
        list_documents()
    elif args.delete:
        delete_document(args.delete)
    elif args.title and args.content:
        add_document(args.title, args.content)
    else:
        interactive_mode()


if __name__ == "__main__":
    main()
