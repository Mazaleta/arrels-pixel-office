from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class WorkPackage:
    id: int
    subject: str
    type_name: str
    status_name: str
    sprint_name: str | None
    lock_version: int
    href: str

    @classmethod
    def from_api(cls, payload: dict[str, Any]) -> WorkPackage:
        links = payload.get("_links", {})
        return cls(
            id=int(payload["id"]),
            subject=str(payload["subject"]),
            type_name=str(links.get("type", {}).get("title", "")),
            status_name=str(links.get("status", {}).get("title", "")),
            sprint_name=links.get("sprint", {}).get("title"),
            lock_version=int(payload.get("lockVersion", 0)),
            href=str(links.get("self", {}).get("href", f"/api/v3/work_packages/{payload['id']}")),
        )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class Assignment:
    worker: str
    work_package: WorkPackage

    def to_dict(self) -> dict[str, Any]:
        return {"worker": self.worker, "work_package": self.work_package.to_dict()}
