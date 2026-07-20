from __future__ import annotations

import json
from typing import Any

import httpx

from .models import WorkPackage


class OpenProjectError(RuntimeError):
    """Raised when OpenProject cannot satisfy an orchestrator request."""


class OpenProjectClient:
    def __init__(self, base_url: str, token: str, *, transport: httpx.AsyncBaseTransport | None = None):
        self._client = httpx.AsyncClient(
            base_url=base_url.rstrip("/"),
            headers={"Authorization": f"Bearer {token}", "Accept": "application/hal+json"},
            timeout=15,
            transport=transport,
        )

    async def __aenter__(self) -> OpenProjectClient:
        return self

    async def __aexit__(self, *_: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def _get(self, path: str, **params: Any) -> dict[str, Any]:
        try:
            response = await self._client.get(path, params=params)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:300]
            raise OpenProjectError(f"OpenProject respondió {exc.response.status_code}: {detail}") from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise OpenProjectError(f"No se pudo consultar OpenProject: {exc}") from exc

    async def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = await self._client.post(path, json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as exc:
            raise OpenProjectError(
                f"OpenProject respondió {exc.response.status_code}: {exc.response.text[:300]}"
            ) from exc
        except (httpx.HTTPError, ValueError) as exc:
            raise OpenProjectError(f"No se pudo escribir en OpenProject: {exc}") from exc

    async def current_user(self) -> dict[str, Any]:
        return await self._get("/api/v3/users/me")

    async def project(self, identifier: str) -> dict[str, Any]:
        return await self._get(f"/api/v3/projects/{identifier}")

    async def sprints(self, identifier: str) -> list[dict[str, Any]]:
        payload = await self._get(f"/api/v3/projects/{identifier}/sprints", pageSize=100)
        return list(payload.get("_embedded", {}).get("elements", []))

    async def work_packages(
        self,
        project_id: int,
        *,
        status_id: int,
        sprint_id: int,
        type_ids: tuple[int, ...],
    ) -> list[WorkPackage]:
        filters = [
            {"project": {"operator": "=", "values": [str(project_id)]}},
            {"status": {"operator": "=", "values": [str(status_id)]}},
            {"sprint": {"operator": "=", "values": [str(sprint_id)]}},
            {"type": {"operator": "=", "values": [str(value) for value in type_ids]}},
        ]
        payload = await self._get("/api/v3/work_packages", pageSize=100, filters=json.dumps(filters))
        elements = payload.get("_embedded", {}).get("elements", [])
        return [WorkPackage.from_api(item) for item in elements]

    async def named_ids(self, endpoint: str, names: tuple[str, ...]) -> dict[str, int]:
        payload = await self._get(f"/api/v3/{endpoint}", pageSize=100)
        requested = set(names)
        result = {
            str(item["name"]): int(item["id"])
            for item in payload.get("_embedded", {}).get("elements", [])
            if item.get("name") in requested
        }
        missing = requested.difference(result)
        if missing:
            raise OpenProjectError(f"No existen en OpenProject: {', '.join(sorted(missing))}")
        return result

    async def work_package_context(self, work_package_id: int) -> dict[str, Any]:
        package = await self._get(f"/api/v3/work_packages/{work_package_id}")
        links = package.get("_links", {})
        activities_href = links.get("activities", {}).get("href")
        attachments_href = links.get("attachments", {}).get("href")
        activities = await self._get(activities_href, pageSize=100) if activities_href else {}
        attachments = await self._get(attachments_href, pageSize=100) if attachments_href else {}
        return {
            "work_package": package,
            "activities": activities.get("_embedded", {}).get("elements", []),
            "attachments": attachments.get("_embedded", {}).get("elements", []),
        }

    async def comment(self, work_package_id: int, text: str) -> dict[str, Any]:
        return await self._post(
            f"/api/v3/work_packages/{work_package_id}/activities",
            {"comment": {"format": "markdown", "raw": text}},
        )

    async def attachment_content(self, attachment_id: int) -> tuple[bytes, str]:
        try:
            response = await self._client.get(f"/api/v3/attachments/{attachment_id}/content")
            response.raise_for_status()
            return response.content, response.headers.get("content-type", "application/octet-stream")
        except httpx.HTTPStatusError as exc:
            raise OpenProjectError(f"No se pudo descargar el adjunto {attachment_id}") from exc
