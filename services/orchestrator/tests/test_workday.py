from pathlib import Path

import httpx
import pytest

from arrels_orchestrator.config import Settings
from arrels_orchestrator.openproject import OpenProjectClient
from arrels_orchestrator.queue import WorkQueue
from arrels_orchestrator.workday import WorkdayService


@pytest.mark.asyncio
async def test_start_filters_and_assigns(tmp_path: Path):
    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/projects/arrels"):
            return httpx.Response(200, json={"id": 3, "name": "Arrels"})
        if path.endswith("/projects/arrels/sprints"):
            return httpx.Response(200, json={"_embedded": {"elements": [{"id": 1, "name": "Sprint 1"}]}})
        if path.endswith("/statuses"):
            return httpx.Response(200, json={"_embedded": {"elements": [{"id": 7, "name": "En curso"}]}})
        if path.endswith("/types"):
            return httpx.Response(200, json={"_embedded": {"elements": [
                {"id": 1, "name": "Task"}, {"id": 4, "name": "Feature"}, {"id": 7, "name": "Bug"}
            ]}})
        if path.endswith("/work_packages"):
            item = {"id": 41, "subject": "Build", "lockVersion": 2, "_links": {
                "self": {"href": "/api/v3/work_packages/41"}, "type": {"title": "Task"},
                "status": {"title": "En curso"}, "sprint": {"title": "Sprint 1"}
            }}
            return httpx.Response(200, json={"_embedded": {"elements": [item]}})
        return httpx.Response(404)

    settings = Settings("http://test", "token", database_path=tmp_path / "queue.db")
    client = OpenProjectClient("http://test", "token", transport=httpx.MockTransport(handler))
    queue = WorkQueue(settings.database_path)
    result = await WorkdayService(settings, client, queue).start()
    assert result["queried"] == 1
    assert result["assignments"][0]["worker"] == "luma"
    assert result["assignments"][0]["work_package"]["id"] == 41
    queue.close()
    await client.aclose()
