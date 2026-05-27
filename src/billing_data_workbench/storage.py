from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from billing_data_workbench.profiler import DatasetProfile
from billing_data_workbench.validator import DatasetValidation


def connect(path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def init_db(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        create table if not exists runs (
            run_id integer primary key autoincrement,
            created_at text not null,
            status text not null,
            dataset_count integer not null,
            issue_count integer not null,
            report text not null,
            results_json text not null,
            profiles_json text not null
        )
        """
    )
    connection.commit()


def save_run(
    connection: sqlite3.Connection,
    results: list[DatasetValidation],
    profiles: list[DatasetProfile],
    report: str,
) -> int:
    issue_count = sum(len(result.issues) for result in results)
    status = "pass" if issue_count == 0 else "fail"
    cursor = connection.execute(
        """
        insert into runs (created_at, status, dataset_count, issue_count, report, results_json, profiles_json)
        values (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
            status,
            len(results),
            issue_count,
            report,
            json.dumps([asdict(result) for result in results], sort_keys=True),
            json.dumps([asdict(profile) for profile in profiles], sort_keys=True),
        ),
    )
    connection.commit()
    return int(cursor.lastrowid)


def list_runs(connection: sqlite3.Connection) -> list[dict]:
    rows = connection.execute(
        "select run_id, created_at, status, dataset_count, issue_count from runs order by run_id desc"
    ).fetchall()
    return [dict(row) for row in rows]


def get_run(connection: sqlite3.Connection, run_id: int) -> dict | None:
    row = connection.execute("select * from runs where run_id = ?", (run_id,)).fetchone()
    return dict(row) if row else None
