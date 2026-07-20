import httpx
import pytest

from arrels_orchestrator.openproject import OpenProjectClient
from arrels_orchestrator.preparation import TaskPreparer, deterministic_prompt


@pytest.mark.asyncio
async def test_preparation_deduplicates_attachments_and_is_deterministic():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/work_packages/7"):
            return httpx.Response(200, json={
                "id": 7, "subject": "Hero", "lockVersion": 3,
                "description": {"raw": "OBJETIVO\nCrear hero\nCRITERIOS DE ACEPTACIÓN\nResponsive\nrepository: web"},
                "_links": {"type": {"title": "Feature"}, "status": {"title": "En curso"},
                           "activities": {"href": "/activities"}, "attachments": {"href": "/attachments"}},
            })
        if request.url.path == "/activities":
            return httpx.Response(200, json={"_embedded": {"elements": [{"comment": {"raw": "Usar referencia"}}]}})
        if request.url.path == "/attachments":
            item = {"id": 2, "fileName": "hero.png", "digest": "same", "contentType": "image/png",
                    "_links": {"downloadLocation": {"href": "/download/2"}}}
            return httpx.Response(200, json={"_embedded": {"elements": [item, item]}})
        return httpx.Response(404)

    client = OpenProjectClient("http://test", "token", transport=httpx.MockTransport(handler))
    prepared = await TaskPreparer(client).prepare(7)
    assert len(prepared.attachments) == 1
    assert prepared.questions == ()
    assert prepared.prompt == deterministic_prompt(
        subject=prepared.subject, type_name="Feature", description=prepared.description,
        comments=prepared.comments, attachments=prepared.attachments,
        metadata=prepared.metadata, questions=prepared.questions,
    )
    await client.aclose()
