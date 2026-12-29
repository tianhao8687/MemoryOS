from __future__ import annotations

import json
from typing import Any

from typer.testing import CliRunner

from memoryos.cli.app import app
from memoryos.config import MemoryOSSettings
from memoryos.domain.schemas import ScopeType
from memoryos.engine import MemoryService


def test_search_repo_excludes_same_named_workspace(
    settings: MemoryOSSettings, service: MemoryService, make_memory: Any
) -> None:
    repository = service.propose(make_memory(scope_key="shared"), actor="test")
    workspace = service.propose(
        make_memory(
            scope_type=ScopeType.WORKSPACE,
            scope_key="shared",
            title="FastAPI docs",
            content="Workspace notes on writing FastAPI documentation.",
            key="workspace.docs",
        ),
        actor="test",
    )
    runner = CliRunner()
    args = ["--data-dir", str(settings.data_dir), "search", "FastAPI"]

    def matched_ids(*options: str) -> set[str]:
        result = runner.invoke(app, [*args, *options])
        assert result.exit_code == 0, result.output
        return {item["memory"]["id"] for item in json.loads(result.stdout)["items"]}

    assert matched_ids() == {repository["id"], workspace["id"]}
    assert matched_ids("--repo", "shared") == {repository["id"]}
    assert matched_ids("--repo", "unrelated") == set()
