"""
db.py — SQLite database helper
Creates the database and provides functions to add/retrieve data.
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data.db")


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create the documents table if it doesn't exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                title   TEXT NOT NULL,
                content TEXT NOT NULL
            )
        """)
        conn.commit()
    print(f"Database ready at: {DB_PATH}")


def add_document(title: str, content: str):
    """Insert a new document into the database."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO documents (title, content) VALUES (?, ?)",
            (title, content),
        )
        conn.commit()
    print(f"Added: '{title}'")


def get_all_documents() -> list[dict]:
    """Return all documents as a list of dicts."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, title, content FROM documents ORDER BY id"
        ).fetchall()
    return [{"id": r[0], "title": r[1], "content": r[2]} for r in rows]


def delete_document(doc_id: int):
    """Delete a document by its ID."""
    with get_connection() as conn:
        conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
        conn.commit()
    print(f"Deleted document id={doc_id}")


# ---------------------------------------------------------------------------
# Tasks table — Project Management data
# ---------------------------------------------------------------------------

def init_tasks_table():
    """Create the tasks table if it doesn't exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                project_name  TEXT NOT NULL,
                task_name     TEXT NOT NULL,
                assigned_to   TEXT,
                start_date    TEXT,
                days_required INTEGER,
                end_date      TEXT,
                progress      TEXT
            )
        """)
        conn.commit()


def insert_task(project_name: str, task_name: str, assigned_to: str,
                start_date: str, days_required: int, end_date: str, progress: str):
    """Insert a single task row."""
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO tasks
               (project_name, task_name, assigned_to, start_date, days_required, end_date, progress)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (project_name, task_name, assigned_to, start_date, days_required, end_date, progress),
        )
        conn.commit()


def get_all_tasks() -> list[dict]:
    """Return all tasks as a list of dicts."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, project_name, task_name, assigned_to, start_date, days_required, end_date, progress FROM tasks ORDER BY id"
        ).fetchall()
    return [
        {
            "id": r[0], "project_name": r[1], "task_name": r[2],
            "assigned_to": r[3], "start_date": r[4], "days_required": r[5],
            "end_date": r[6], "progress": r[7],
        }
        for r in rows
    ]


def delete_task(task_id: int):
    """Delete a task by its ID."""
    with get_connection() as conn:
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()


# ---------------------------------------------------------------------------
# Deployments table — DevOps Deployment Tracker
# ---------------------------------------------------------------------------

def init_deployments_table():
    """Create the deployments table if it doesn't exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS deployments (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                service_name     TEXT NOT NULL,
                version          TEXT,
                environment      TEXT,
                deployed_by      TEXT,
                deploy_date      TEXT,
                rollback         TEXT,
                status           TEXT,
                downtime_mins    INTEGER,
                notes            TEXT
            )
        """)
        conn.commit()


def insert_deployment(service_name: str, version: str, environment: str,
                      deployed_by: str, deploy_date: str, rollback: str,
                      status: str, downtime_mins: int, notes: str):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO deployments
               (service_name, version, environment, deployed_by, deploy_date,
                rollback, status, downtime_mins, notes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (service_name, version, environment, deployed_by, deploy_date,
             rollback, status, downtime_mins, notes),
        )
        conn.commit()


def get_all_deployments() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT id, service_name, version, environment, deployed_by,
                      deploy_date, rollback, status, downtime_mins, notes
               FROM deployments ORDER BY id"""
        ).fetchall()
    return [
        {
            "id": r[0], "service_name": r[1], "version": r[2],
            "environment": r[3], "deployed_by": r[4], "deploy_date": r[5],
            "rollback": r[6], "status": r[7], "downtime_mins": r[8], "notes": r[9],
        }
        for r in rows
    ]


def delete_deployment(dep_id: int):
    with get_connection() as conn:
        conn.execute("DELETE FROM deployments WHERE id = ?", (dep_id,))
        conn.commit()


if __name__ == "__main__":
    init_db()
    init_tasks_table()
    init_deployments_table()
