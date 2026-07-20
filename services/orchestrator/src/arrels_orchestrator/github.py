from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
from typing import Callable

import httpx


class GitHubPolicyError(RuntimeError):
    """Raised when a GitHub action falls outside the configured allowlist."""


@dataclass(frozen=True, slots=True)
class RepositoryTarget:
    repository: str
    base_branch: str
    local_path: Path


class RepositoryPolicy:
    def __init__(self, entries: tuple[str, ...], workspace_root: Path):
        self._targets: dict[str, RepositoryTarget] = {}
        for entry in entries:
            repository, separator, base_branch = entry.partition(":")
            if not separator or "/" not in repository or not base_branch:
                raise GitHubPolicyError(f"Entrada de repositorio no válida: {entry}")
            repo_name = repository.rsplit("/", 1)[1]
            self._targets[repository.lower()] = RepositoryTarget(
                repository, base_branch, (workspace_root / repo_name).resolve()
            )

    def require(self, repository: str, base_branch: str | None = None) -> RepositoryTarget:
        target = self._targets.get(repository.lower())
        if target is None:
            raise GitHubPolicyError(f"Repositorio no autorizado: {repository}")
        if base_branch is not None and base_branch != target.base_branch:
            raise GitHubPolicyError(
                f"Rama base no autorizada para {repository}: {base_branch}; debe ser {target.base_branch}"
            )
        if not target.local_path.is_dir():
            raise GitHubPolicyError(f"No existe el checkout local permitido: {target.local_path}")
        return target


def branch_name(work_package_id: int, title: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:42] or "task"
    return f"arrels/wp-{work_package_id}-{slug}"


Runner = Callable[[list[str], Path], str]


def _run(command: list[str], cwd: Path) -> str:
    result = subprocess.run(command, cwd=cwd, check=True, capture_output=True, text=True)
    return result.stdout.strip()


class GitHubClient:
    def __init__(
        self, token: str, policy: RepositoryPolicy, *, runner: Runner = _run,
        transport: httpx.BaseTransport | None = None,
    ):
        self.token = token
        self.policy = policy
        self.runner = runner
        self.http = httpx.Client(
            base_url="https://api.github.com",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
            timeout=20,
            transport=transport,
        )

    def close(self) -> None:
        self.http.close()

    def publish(
        self, *, repository: str, work_package_id: int, title: str, body: str,
        commit_message: str, base_branch: str | None = None,
    ) -> dict[str, str]:
        if not self.token:
            raise GitHubPolicyError("GITHUB_TOKEN es obligatorio para abrir una pull request")
        target = self.policy.require(repository, base_branch)
        branch = branch_name(work_package_id, title)
        self.runner(["git", "fetch", "origin", target.base_branch], target.local_path)
        self.runner(["git", "switch", target.base_branch], target.local_path)
        self.runner(["git", "pull", "--ff-only", "origin", target.base_branch], target.local_path)
        existing = self.runner(["git", "branch", "--list", branch], target.local_path)
        self.runner(["git", "switch", branch] if existing else ["git", "switch", "-c", branch], target.local_path)
        self.runner(["git", "add", "--all"], target.local_path)
        self.runner(["git", "commit", "-m", commit_message], target.local_path)
        self.runner(["git", "push", "--set-upstream", "origin", branch], target.local_path)
        response = self.http.post(
            f"/repos/{target.repository}/pulls",
            json={"title": title, "body": body, "head": branch, "base": target.base_branch},
        )
        response.raise_for_status()
        payload = response.json()
        return {"repository": target.repository, "base": target.base_branch, "branch": branch, "pr_url": payload["html_url"]}
