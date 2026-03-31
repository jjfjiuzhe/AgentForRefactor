# tests/test_tools_helpers.py

from pathlib import Path

import pytest

from refactor_agent.context import RefactorContext
from refactor_agent.tools import _safe_path, reset_budget


def test_safe_path_inside_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    target = _safe_path(str(repo), "a/b.py")
    assert str(target).startswith(str(repo))
    assert target == (repo / "a/b.py").resolve()


def test_safe_path_escape_repo(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()

    with pytest.raises(ValueError):
        _safe_path(str(repo), "../outside.py")


def test_reset_budget():
    ctx = RefactorContext(repo_root="demo_repo")
    ctx.budget.file_reads = 3
    ctx.budget.searches = 2
    ctx.budget.writes = 1

    reset_budget(ctx)

    assert ctx.budget.file_reads == 0
    assert ctx.budget.searches == 0
    assert ctx.budget.writes == 0