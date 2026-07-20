from pathlib import Path

from arrels_orchestrator.config import Settings


def test_public_config_excludes_tokens():
    settings = Settings("http://localhost", "top-secret", workers=("a", "b"), database_path=Path("x"))
    public = settings.public_dict()
    assert public["workers"] == ["a", "b"]
    assert "token" not in public
    assert "top-secret" not in str(public)
