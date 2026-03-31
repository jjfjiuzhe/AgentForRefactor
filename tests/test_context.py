# tests/test_context.py

from refactor_agent.context import RefactorContext, RuntimeBudget


def test_refactor_context_defaults():
    ctx = RefactorContext(repo_root="demo_repo")

    assert ctx.repo_root == "demo_repo"
    assert ctx.analyze_only is True
    assert ctx.stage == "analysis"
    assert ctx.mode == "plan_only"
    assert ".py" in ctx.include_exts
    assert isinstance(ctx.budget, RuntimeBudget)


def test_runtime_budget_defaults():
    budget = RuntimeBudget()
    assert budget.file_reads == 0
    assert budget.searches == 0
    assert budget.writes == 0