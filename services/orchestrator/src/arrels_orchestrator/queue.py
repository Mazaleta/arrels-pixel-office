from __future__ import annotations

import json
from pathlib import Path
import sqlite3
from typing import Iterable

from .models import Assignment, WorkPackage


class WorkQueue:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path)
        self.connection.row_factory = sqlite3.Row
        self.connection.executescript(
            """
            PRAGMA journal_mode = WAL;
            CREATE TABLE IF NOT EXISTS queue_items (
              work_package_id INTEGER PRIMARY KEY,
              lock_version INTEGER NOT NULL,
              payload TEXT NOT NULL,
              state TEXT NOT NULL DEFAULT 'pending',
              worker TEXT,
              created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
              updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS queue_state_idx ON queue_items(state, created_at);
            CREATE TABLE IF NOT EXISTS work_links (
              work_package_id INTEGER PRIMARY KEY,
              repository TEXT NOT NULL,
              branch TEXT NOT NULL,
              pr_url TEXT NOT NULL,
              lock_version INTEGER NOT NULL DEFAULT 0,
              updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            """
        )

    def close(self) -> None:
        self.connection.close()

    def enqueue(self, packages: Iterable[WorkPackage]) -> int:
        inserted = 0
        with self.connection:
            for package in packages:
                cursor = self.connection.execute(
                    """INSERT OR IGNORE INTO queue_items(work_package_id, lock_version, payload)
                       VALUES (?, ?, ?)""",
                    (package.id, package.lock_version, json.dumps(package.to_dict(), ensure_ascii=False)),
                )
                inserted += cursor.rowcount
        return inserted

    def assign(self, workers: tuple[str, ...]) -> list[Assignment]:
        assignments: list[Assignment] = []
        with self.connection:
            busy = {
                row["worker"]
                for row in self.connection.execute("SELECT worker FROM queue_items WHERE state = 'active'")
            }
            available = [worker for worker in workers if worker not in busy]
            rows = self.connection.execute(
                "SELECT * FROM queue_items WHERE state = 'pending' ORDER BY created_at, work_package_id LIMIT ?",
                (len(available),),
            ).fetchall()
            for worker, row in zip(available, rows, strict=False):
                self.connection.execute(
                    "UPDATE queue_items SET state='active', worker=?, updated_at=CURRENT_TIMESTAMP WHERE work_package_id=?",
                    (worker, row["work_package_id"]),
                )
                assignments.append(Assignment(worker, WorkPackage(**json.loads(row["payload"]))))
        return assignments

    def active(self) -> list[Assignment]:
        rows = self.connection.execute(
            "SELECT * FROM queue_items WHERE state='active' ORDER BY worker"
        ).fetchall()
        return [Assignment(row["worker"], WorkPackage(**json.loads(row["payload"]))) for row in rows]

    def complete(self, work_package_id: int) -> None:
        with self.connection:
            self.connection.execute(
                "UPDATE queue_items SET state='completed', updated_at=CURRENT_TIMESTAMP WHERE work_package_id=?",
                (work_package_id,),
            )

    def active_count(self) -> int:
        row = self.connection.execute(
            "SELECT COUNT(*) AS total FROM queue_items WHERE state='active'"
        ).fetchone()
        return int(row["total"])

    def save_pull_request(
        self, work_package_id: int, repository: str, branch: str, pr_url: str, lock_version: int
    ) -> None:
        with self.connection:
            self.connection.execute(
                """INSERT INTO work_links(work_package_id, repository, branch, pr_url, lock_version)
                   VALUES (?, ?, ?, ?, ?)
                   ON CONFLICT(work_package_id) DO UPDATE SET
                     repository=excluded.repository, branch=excluded.branch, pr_url=excluded.pr_url,
                     lock_version=excluded.lock_version, updated_at=CURRENT_TIMESTAMP""",
                (work_package_id, repository, branch, pr_url, lock_version),
            )

    def pull_request(self, work_package_id: int) -> dict | None:
        row = self.connection.execute(
            "SELECT * FROM work_links WHERE work_package_id=?", (work_package_id,)
        ).fetchone()
        return dict(row) if row else None
