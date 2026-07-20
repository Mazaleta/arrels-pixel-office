from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os


def _csv(value: str) -> tuple[str, ...]:
    return tuple(part.strip() for part in value.split(",") if part.strip())


@dataclass(frozen=True, slots=True)
class Settings:
    openproject_url: str
    openproject_api_token: str
    project_identifier: str = "arrels"
    sprint_name: str = "Sprint 1"
    active_status: str = "En curso"
    supported_types: tuple[str, ...] = ("Task", "Feature", "Bug")
    workers: tuple[str, ...] = ("luma", "niko")
    database_path: Path = Path("data/orchestrator.db")
    github_token: str = ""
    github_repositories: tuple[str, ...] = ("Mazaleta/arrels-web:main",)
    workspace_root: Path = Path("..")
    office_name: str = "Arrels Pixel Office"

    @classmethod
    def from_env(cls) -> Settings:
        url = os.environ.get("OPENPROJECT_URL", "http://localhost:8080").rstrip("/")
        token = os.environ.get("OPENPROJECT_API_TOKEN", "").strip()
        if not token:
            raise RuntimeError("OPENPROJECT_API_TOKEN no está configurado")
        return cls(
            openproject_url=url,
            openproject_api_token=token,
            project_identifier=os.environ.get("ARRELS_PROJECT", "arrels"),
            sprint_name=os.environ.get("ARRELS_SPRINT", "Sprint 1"),
            active_status=os.environ.get("ARRELS_ACTIVE_STATUS", "En curso"),
            supported_types=_csv(os.environ.get("ARRELS_TYPES", "Task,Feature,Bug")),
            workers=_csv(os.environ.get("ARRELS_WORKERS", "luma,niko")),
            database_path=Path(os.environ.get("ARRELS_DATABASE", "data/orchestrator.db")),
            github_token=os.environ.get("GITHUB_TOKEN", "").strip(),
            github_repositories=_csv(os.environ.get("ARRELS_GITHUB_REPOSITORIES", "Mazaleta/arrels-web:main")),
            workspace_root=Path(
                os.environ.get("ARRELS_WORKSPACE_ROOT", str(Path(__file__).resolve().parents[5]))
            ),
            office_name=os.environ.get("ARRELS_OFFICE_NAME", "Arrels Pixel Office"),
        )

    def public_dict(self) -> dict:
        return {
            "office_name": self.office_name,
            "project": self.project_identifier,
            "sprint": self.sprint_name,
            "active_status": self.active_status,
            "supported_types": list(self.supported_types),
            "workers": list(self.workers),
        }
