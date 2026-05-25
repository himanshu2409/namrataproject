"""
tests/test_db.py — Unit tests for db.py
Run with:  python -m pytest tests/ -v
"""
import os
import sys
import tempfile
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import db as _db

# Use a temp file DB so all connections share the same tables
_tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_tmp.close()
_db.DB_PATH = _tmp.name

from db import (
    get_connection,
    init_db,
    init_tasks_table,
    init_deployments_table,
    add_document,
    get_all_documents,
    delete_document,
    insert_task,
    get_all_tasks,
    delete_task,
    insert_deployment,
    get_all_deployments,
    delete_deployment,
)

init_db()
init_tasks_table()
init_deployments_table()


@pytest.fixture(autouse=True)
def clean_tables():
    """Wipe all rows before each test."""
    with get_connection() as conn:
        conn.execute("DELETE FROM documents")
        conn.execute("DELETE FROM tasks")
        conn.execute("DELETE FROM deployments")
        conn.commit()
    yield


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------
class TestDocuments:
    def test_add_and_retrieve(self):
        add_document("Policy", "Refund in 30 days")
        docs = get_all_documents()
        assert len(docs) == 1
        assert docs[0]["title"] == "Policy"
        assert docs[0]["content"] == "Refund in 30 days"

    def test_delete(self):
        add_document("ToDelete", "content")
        doc_id = get_all_documents()[0]["id"]
        delete_document(doc_id)
        assert get_all_documents() == []

    def test_multiple_documents(self):
        add_document("Doc A", "aaa")
        add_document("Doc B", "bbb")
        assert len(get_all_documents()) == 2


# ---------------------------------------------------------------------------
# Tasks
# ---------------------------------------------------------------------------
class TestTasks:
    def test_insert_and_retrieve(self):
        insert_task("Marketing", "Market Research", "Alice", "2024-01-01", 13, "2024-01-14", "78%")
        tasks = get_all_tasks()
        assert len(tasks) == 1
        assert tasks[0]["project_name"] == "Marketing"
        assert tasks[0]["assigned_to"] == "Alice"

    def test_delete_task(self):
        insert_task("Proj", "Task", "Bob", "2024-01-01", 5, "2024-01-06", "50%")
        task_id = get_all_tasks()[0]["id"]
        delete_task(task_id)
        assert get_all_tasks() == []


# ---------------------------------------------------------------------------
# Deployments
# ---------------------------------------------------------------------------
class TestDeployments:
    def _sample(self, service="API Gateway", status="Success", env="Production", downtime=0, rollback="No"):
        insert_deployment(service, "v1.0.0", env, "Alice", "2024-01-01", rollback, status, downtime, "test")

    def test_insert_and_retrieve(self):
        self._sample()
        deps = get_all_deployments()
        assert len(deps) == 1
        assert deps[0]["service_name"] == "API Gateway"
        assert deps[0]["status"] == "Success"

    def test_delete_deployment(self):
        self._sample()
        dep_id = get_all_deployments()[0]["id"]
        delete_deployment(dep_id)
        assert get_all_deployments() == []

    def test_success_rate_calculation(self):
        self._sample(status="Success")
        self._sample(status="Success")
        self._sample(status="Failed")
        deps = get_all_deployments()
        total   = len(deps)
        success = sum(1 for d in deps if d["status"] == "Success")
        assert total == 3
        assert round(success / total * 100, 1) == 66.7

    def test_change_failure_rate(self):
        self._sample(status="Failed")
        self._sample(status="Failed")
        self._sample(status="Success")
        self._sample(status="Success")
        self._sample(status="Success")
        deps = get_all_deployments()
        cfr = sum(1 for d in deps if d["status"] == "Failed") / len(deps) * 100
        assert cfr == 40.0

    def test_mttr_calculation(self):
        self._sample(status="Failed", downtime=30)
        self._sample(status="Failed", downtime=90)
        self._sample(status="Success", downtime=0)
        deps = get_all_deployments()
        failed_downtimes = [d["downtime_mins"] for d in deps if d["status"] == "Failed"]
        mttr = sum(failed_downtimes) / len(failed_downtimes)
        assert mttr == 60.0

    def test_rollback_count(self):
        self._sample(rollback="Yes")
        self._sample(rollback="Yes")
        self._sample(rollback="No")
        deps = get_all_deployments()
        rollbacks = sum(1 for d in deps if d["rollback"] == "Yes")
        assert rollbacks == 2

    def test_environment_filter(self):
        self._sample(env="Production")
        self._sample(env="Staging")
        self._sample(env="Dev")
        deps = get_all_deployments()
        prod_deps = [d for d in deps if d["environment"] == "Production"]
        assert len(prod_deps) == 1
