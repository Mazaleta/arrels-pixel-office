from pathlib import Path

from arrels_orchestrator.models import WorkPackage
from arrels_orchestrator.queue import WorkQueue


def package(identifier: int) -> WorkPackage:
    return WorkPackage(identifier, f"Task {identifier}", "Task", "En curso", "Sprint 1", 1, f"/wp/{identifier}")


def test_queue_is_idempotent_and_assigns_one_per_worker(tmp_path: Path):
    queue = WorkQueue(tmp_path / "queue.db")
    assert queue.enqueue([package(1), package(2), package(3)]) == 3
    assert queue.enqueue([package(1)]) == 0
    assignments = queue.assign(("luma", "niko"))
    assert [(item.worker, item.work_package.id) for item in assignments] == [("luma", 1), ("niko", 2)]
    assert queue.assign(("luma", "niko")) == []
    queue.complete(1)
    assert queue.active_count() == 1
    queue.complete(2)
    assert queue.active_count() == 0
    queue.close()
