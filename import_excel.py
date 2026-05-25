"""
import_excel.py — Import project management OR deployment data from Excel into SQLite.

Usage:
    python import_excel.py --file data.xlsx --type tasks
    python import_excel.py --file devops_deployments.xlsx --type deployments --clear
"""
import argparse
import pandas as pd
from db import (
    init_db, init_tasks_table, insert_task, get_all_tasks,
    init_deployments_table, insert_deployment, get_all_deployments,
)

TASK_COLUMN_MAP = {
    "project name":   "project_name",
    "task name":      "task_name",
    "assigned to":    "assigned_to",
    "start date":     "start_date",
    "days required":  "days_required",
    "end date":       "end_date",
    "progress":       "progress",
}

DEPLOYMENT_COLUMN_MAP = {
    "service name":    "service_name",
    "version":         "version",
    "environment":     "environment",
    "deployed by":     "deployed_by",
    "deploy date":     "deploy_date",
    "rollback?":       "rollback",
    "rollback":        "rollback",
    "status":          "status",
    "downtime (mins)": "downtime_mins",
    "downtime mins":   "downtime_mins",
    "notes":           "notes",
}


def _find_header_row(file_path: str, sheet_name, column_map: dict) -> int:
    """Scan up to first 10 rows to find the one containing column headers."""
    raw = pd.read_excel(file_path, sheet_name=sheet_name, header=None, dtype=str)
    for i, row in raw.iterrows():
        normalized = [str(v).strip().lower() for v in row.values if pd.notna(v)]
        matches = sum(1 for col in column_map if col in normalized)
        if matches >= 2:
            return i
        if i >= 10:
            break
    return 0


def import_from_excel(file_path: str, sheet_name=0, clear: bool = False):
    """Import tasks from Excel (legacy/project management format)."""
    header_row = _find_header_row(file_path, sheet_name, TASK_COLUMN_MAP)
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row, dtype=str)
    df.columns = [str(c).strip().lower() for c in df.columns]
    df.rename(columns=TASK_COLUMN_MAP, inplace=True)

    required = {"project_name", "task_name"}
    missing = required - set(df.columns)
    if missing:
        print(f"ERROR: Missing required columns: {missing}")
        print(f"Columns found: {list(df.columns)}")
        return

    if clear:
        from db import get_connection
        with get_connection() as conn:
            conn.execute("DELETE FROM tasks")
            conn.commit()
        print("Cleared existing tasks.")

    count = 0
    for _, row in df.iterrows():
        if pd.isna(row.get("project_name")) or str(row.get("project_name")).strip() == "":
            continue
        days = row.get("days_required", "")
        try:
            days = int(float(str(days))) if days and str(days).strip() not in ("", "nan") else None
        except ValueError:
            days = None
        progress = str(row.get("progress", "")).strip()
        insert_task(
            project_name  = str(row.get("project_name", "")).strip(),
            task_name     = str(row.get("task_name", "")).strip(),
            assigned_to   = str(row.get("assigned_to", "")).strip() or None,
            start_date    = str(row.get("start_date", "")).strip() or None,
            days_required = days,
            end_date      = str(row.get("end_date", "")).strip() or None,
            progress      = progress or None,
        )
        count += 1
    print(f"Imported {count} task(s) from '{file_path}'")


def import_deployments_from_excel(file_path: str, sheet_name=0, clear: bool = False):
    """Import deployments from Excel (DevOps deployment tracker format)."""
    header_row = _find_header_row(file_path, sheet_name, DEPLOYMENT_COLUMN_MAP)
    df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row, dtype=str)
    df.columns = [str(c).strip().lower() for c in df.columns]
    df.rename(columns=DEPLOYMENT_COLUMN_MAP, inplace=True)

    required = {"service_name"}
    missing = required - set(df.columns)
    if missing:
        print(f"ERROR: Missing required columns: {missing}")
        print(f"Columns found: {list(df.columns)}")
        return

    if clear:
        from db import get_connection
        with get_connection() as conn:
            conn.execute("DELETE FROM deployments")
            conn.commit()
        print("Cleared existing deployments.")

    count = 0
    for _, row in df.iterrows():
        if pd.isna(row.get("service_name")) or str(row.get("service_name")).strip() == "":
            continue
        downtime = row.get("downtime_mins", "")
        try:
            downtime = int(float(str(downtime))) if downtime and str(downtime).strip() not in ("", "nan") else 0
        except ValueError:
            downtime = 0
        insert_deployment(
            service_name  = str(row.get("service_name", "")).strip(),
            version       = str(row.get("version", "")).strip() or None,
            environment   = str(row.get("environment", "")).strip() or None,
            deployed_by   = str(row.get("deployed_by", "")).strip() or None,
            deploy_date   = str(row.get("deploy_date", "")).strip() or None,
            rollback      = str(row.get("rollback", "No")).strip(),
            status        = str(row.get("status", "")).strip() or None,
            downtime_mins = downtime,
            notes         = str(row.get("notes", "")).strip() or None,
        )
        count += 1
    print(f"Imported {count} deployment(s) from '{file_path}'")


def main():
    init_db()
    init_tasks_table()
    init_deployments_table()

    parser = argparse.ArgumentParser(description="Import Excel data into SQLite")
    parser.add_argument("--file",  required=True, help="Path to the Excel file (.xlsx)")
    parser.add_argument("--type",  choices=["tasks", "deployments"], default="deployments",
                        help="Type of data to import (default: deployments)")
    parser.add_argument("--sheet", default=0,     help="Sheet name or index (default: first sheet)")
    parser.add_argument("--clear", action="store_true", help="Clear existing data before importing")
    args = parser.parse_args()

    if args.type == "deployments":
        import_deployments_from_excel(args.file, sheet_name=args.sheet, clear=args.clear)
        print(f"Total deployments in database: {len(get_all_deployments())}")
    else:
        import_from_excel(args.file, sheet_name=args.sheet, clear=args.clear)
        print(f"Total tasks in database: {len(get_all_tasks())}")


if __name__ == "__main__":
    main()
