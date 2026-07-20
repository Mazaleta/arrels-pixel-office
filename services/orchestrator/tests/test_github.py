from pathlib import Path

import httpx
import pytest

from arrels_orchestrator.github import GitHubClient, GitHubPolicyError, RepositoryPolicy, branch_name


def test_policy_requires_allowlisted_repository_and_base(tmp_path: Path):
    checkout = tmp_path / "arrels-web"
    checkout.mkdir()
    policy = RepositoryPolicy(("Mazaleta/arrels-web:main",), tmp_path)
    assert policy.require("Mazaleta/arrels-web").base_branch == "main"
    with pytest.raises(GitHubPolicyError):
        policy.require("attacker/other")
    with pytest.raises(GitHubPolicyError):
        policy.require("Mazaleta/arrels-web", "develop")


def test_publish_uses_review_branch_and_opens_pr_without_merge(tmp_path: Path):
    (tmp_path / "arrels-web").mkdir()
    commands: list[list[str]] = []

    def runner(command: list[str], _: Path) -> str:
        commands.append(command)
        return "" 

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/repos/Mazaleta/arrels-web/pulls"
        return httpx.Response(201, json={"html_url": "https://github.com/Mazaleta/arrels-web/pull/1"})

    client = GitHubClient(
        "token", RepositoryPolicy(("Mazaleta/arrels-web:main",), tmp_path), runner=runner,
        transport=httpx.MockTransport(handler),
    )
    result = client.publish(
        repository="Mazaleta/arrels-web", work_package_id=12, title="Crear hero",
        body="Revisar", commit_message="Implement hero",
    )
    assert result["branch"] == branch_name(12, "Crear hero")
    assert ["git", "push", "--set-upstream", "origin", result["branch"]] in commands
    assert all("merge" not in command for command in commands)
    client.close()
