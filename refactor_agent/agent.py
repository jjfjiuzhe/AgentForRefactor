# refactor_agent/agent.py

from agents import Agent

from .context import RefactorContext
from .prompts import (
    MANAGER_INSTRUCTIONS,
    PATCH_WRITER_INSTRUCTIONS,
    REFACTOR_PLANNER_INSTRUCTIONS,
    REVIEWER_INSTRUCTIONS,
    STRUCTURE_ANALYST_INSTRUCTIONS,
)
from .schemas import RefactorPlan, ReviewReport, StructureReport
from .tools import (
    find_files,
    list_project_tree,
    read_file,
    run_pytest,
    search_code,
    write_file,
)


# =========================
# Specialist agents
# =========================

structure_analyst = Agent[RefactorContext](
    name="Structure Analyst",
    instructions=STRUCTURE_ANALYST_INSTRUCTIONS,
    tools=[
        list_project_tree,
        find_files,
        search_code,
        read_file,
    ],
    output_type=StructureReport,
)

refactor_planner = Agent[RefactorContext](
    name="Refactor Planner",
    instructions=REFACTOR_PLANNER_INSTRUCTIONS,
    tools=[
        list_project_tree,
        find_files,
        search_code,
        read_file,
    ],
    output_type=RefactorPlan,
)

patch_writer = Agent[RefactorContext](
    name="Patch Writer",
    instructions=PATCH_WRITER_INSTRUCTIONS,
    tools=[
        read_file,
        write_file,
    ],
    # 这里先不强制 output_type，保持文本输出更灵活：
    # 可以输出 patch preview、修改摘要、风险说明等
)

reviewer = Agent[RefactorContext](
    name="Reviewer",
    instructions=REVIEWER_INSTRUCTIONS,
    tools=[
        read_file,
        run_pytest,
    ],
    output_type=ReviewReport,
)


# =========================
# Manager agent
# =========================

manager = Agent[RefactorContext](
    name="Refactor Manager",
    instructions=MANAGER_INSTRUCTIONS,
    tools=[
        structure_analyst.as_tool(
            tool_name="structure_analyst",
            tool_description="分析项目结构、主入口、模块边界、重构热点与主要结构问题",
        ),
        refactor_planner.as_tool(
            tool_name="refactor_planner",
            tool_description="基于结构分析结果制定低风险、可执行的首轮重构计划",
        ),
        patch_writer.as_tool(
            tool_name="patch_writer",
            tool_description="根据既定重构计划实施小步重构，或生成 patch preview",
        ),
        reviewer.as_tool(
            tool_name="reviewer",
            tool_description="审查重构结果是否真正改善结构，并评估回归风险",
        ),
    ],
    # manager 最终保持普通文本总结即可
)


__all__ = [
    "structure_analyst",
    "refactor_planner",
    "patch_writer",
    "reviewer",
    "manager",
]