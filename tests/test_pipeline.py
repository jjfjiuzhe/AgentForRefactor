# tests/test_pipeline.py

import pytest

from refactor_agent.context import RefactorContext
from refactor_agent.pipeline import (
    run_patch_preview,
    run_refactor_planning,
    run_review,
    run_structure_analysis,
)
from refactor_agent.schemas import (
    CallChainSummary,
    RefactorPlan,
    RefactorStep,
    ReviewReport,
    StructureReport,
    ValidationCheck,
)


class DummyRunResult:
    def __init__(self, final_output):
        self.final_output = final_output


@pytest.mark.asyncio
async def test_run_structure_analysis(monkeypatch):
    from refactor_agent import pipeline

    expected = StructureReport(
        project_summary="一个 GUI + 业务混合项目",
        module_layers=[],
        call_chain=CallChainSummary(
            entry_file="main.py",
            main_flow=["main.py -> MainWindow"],
            notes="test"
        ),
        major_issues=[],
        hotspots=[],
        first_refactor_recommendation="先拆 GUI 与业务逻辑",
        scope_boundary="暂不动核心算法"
    )

    async def fake_run(*, starting_agent, input, context):
        assert context.stage == "analysis"
        assert context.mode == "plan_only"
        assert context.analyze_only is True
        return DummyRunResult(expected)

    monkeypatch.setattr(pipeline.Runner, "run", fake_run)

    ctx = RefactorContext(repo_root="demo_repo")
    result = await run_structure_analysis(ctx, "分析结构")

    assert result.project_summary == expected.project_summary
    assert result.call_chain.entry_file == "main.py"


@pytest.mark.asyncio
async def test_run_refactor_planning(monkeypatch):
    from refactor_agent import pipeline

    structure_report = StructureReport(
        project_summary="项目概览",
        module_layers=[],
        call_chain=CallChainSummary(
            entry_file="main.py",
            main_flow=["main.py -> MainWindow"],
            notes=None
        ),
        major_issues=[],
        hotspots=[],
        first_refactor_recommendation="先抽 service",
        scope_boundary="先不动算法"
    )

    expected = RefactorPlan(
        goal="抽离主窗口中的工程管理逻辑",
        why_this_first="收益高且风险低",
        in_scope_files=["main_window.py"],
        out_of_scope_files=["solver.py"],
        steps=[
            RefactorStep(
                step_id=1,
                title="提取工程管理服务",
                purpose="减少主窗口职责",
                target_files=["main_window.py", "project_service.py"],
                actions=["提取新建/保存逻辑"],
                risk="low",
                compatibility_notes="旧入口保留",
                done_definition="主窗口只保留事件触发"
            )
        ],
        expected_benefits=["降低耦合"],
        main_risks=["少量接口调整风险"],
        validation_checks=[
            ValidationCheck(
                check_type="gui_smoke",
                description="检查新建/保存是否正常",
                priority="must"
            )
        ],
        rollback_hint="若失败则回退到旧入口"
    )

    async def fake_run(*, starting_agent, input, context):
        assert context.stage == "planning"
        assert context.mode == "plan_only"
        assert context.analyze_only is True
        assert "结构分析结果" in input
        return DummyRunResult(expected)

    monkeypatch.setattr(pipeline.Runner, "run", fake_run)

    ctx = RefactorContext(repo_root="demo_repo")
    result = await run_refactor_planning(ctx, structure_report, "做首轮计划")

    assert result.goal == "抽离主窗口中的工程管理逻辑"
    assert result.in_scope_files == ["main_window.py"]


@pytest.mark.asyncio
async def test_run_patch_preview(monkeypatch):
    from refactor_agent import pipeline

    plan = RefactorPlan(
        goal="抽离 service",
        why_this_first="收益高",
        in_scope_files=["main_window.py"],
        out_of_scope_files=[],
        steps=[],
        expected_benefits=[],
        main_risks=[],
        validation_checks=[],
        rollback_hint="直接回退"
    )

    async def fake_run(*, starting_agent, input, context):
        assert context.stage == "execution"
        assert context.mode == "patch_preview"
        assert context.analyze_only is True
        return DummyRunResult("PATCH PREVIEW: 将 main_window.py 中保存逻辑提取到 project_service.py")

    monkeypatch.setattr(pipeline.Runner, "run", fake_run)

    ctx = RefactorContext(repo_root="demo_repo")
    result = await run_patch_preview(ctx, plan, "只预览")

    assert "PATCH PREVIEW" in result


@pytest.mark.asyncio
async def test_run_review(monkeypatch):
    from refactor_agent import pipeline

    plan = RefactorPlan(
        goal="抽离 service",
        why_this_first="收益高",
        in_scope_files=["main_window.py"],
        out_of_scope_files=[],
        steps=[],
        expected_benefits=[],
        main_risks=[],
        validation_checks=[],
        rollback_hint="直接回退"
    )

    expected = ReviewReport(
        verdict="conditional_pass",
        achieved_goals=["主窗口职责有所缩小"],
        benefits=["GUI 与业务逻辑分离更清楚"],
        findings=[],
        overall_risk="low",
        next_action="补一个导入/保存 smoke test"
    )

    async def fake_run(*, starting_agent, input, context):
        assert context.stage == "review"
        assert "执行摘要或 patch preview" in input
        return DummyRunResult(expected)

    monkeypatch.setattr(pipeline.Runner, "run", fake_run)

    ctx = RefactorContext(repo_root="demo_repo")
    result = await run_review(ctx, plan, "preview text", "审查它")

    assert result.verdict == "conditional_pass"
    assert result.overall_risk == "low"