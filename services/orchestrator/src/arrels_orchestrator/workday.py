from __future__ import annotations

from typing import Any

from .config import Settings
from .openproject import OpenProjectClient, OpenProjectError
from .queue import WorkQueue


class WorkdayService:
    def __init__(self, settings: Settings, client: OpenProjectClient, queue: WorkQueue):
        self.settings = settings
        self.client = client
        self.queue = queue

    async def start(self) -> dict[str, Any]:
        project = await self.client.project(self.settings.project_identifier)
        sprints = await self.client.sprints(self.settings.project_identifier)
        sprint = next((item for item in sprints if item.get("name") == self.settings.sprint_name), None)
        if sprint is None:
            raise OpenProjectError(f"No existe el sprint {self.settings.sprint_name}")

        statuses = await self.client.named_ids("statuses", (self.settings.active_status,))
        types = await self.client.named_ids("types", self.settings.supported_types)
        packages = await self.client.work_packages(
            int(project["id"]),
            status_id=statuses[self.settings.active_status],
            sprint_id=int(sprint["id"]),
            type_ids=tuple(types[name] for name in self.settings.supported_types),
        )
        inserted = self.queue.enqueue(packages)
        assignments = self.queue.assign(self.settings.workers)
        return {
            "project": project.get("name", self.settings.project_identifier),
            "sprint": self.settings.sprint_name,
            "queried": len(packages),
            "queued": inserted,
            "assignments": [assignment.to_dict() for assignment in assignments],
            "active": [assignment.to_dict() for assignment in self.queue.active()],
        }
