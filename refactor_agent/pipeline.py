# refactor_agent/pipeline.py

from typing import Any

from agents import Runner

from .agent import patch_writer, refactor_planner, reviewer, structure_analyst
from .context import RefactorContext
from .schemas import RefactorPlan, ReviewReport, StructureReport
from .tools import reset_budget


def print_section(title: str) -> None:
    """
    控制台输出用的小工具。
    """
    print("\n" + "=" * 20 + f" {title} " + "=" * 20)


def _ensure_text(value: Any) -> str:
    """
    将不同类型的结果安全转成字符串，方便传给下一个阶段。
    """
    if value is None:
        return ""
    if isinstance(value, str):
        return value

    # Pydantic v2
    if hasattr(value, "model_dump_json"):
        return value.model_dump_json(indent=2)

    return str(value)


async def run_structure_analysis(
    ctx: RefactorContext,
    user_input: str,
) -> StructureReport:
    """
    第一阶段：结构分析
    - 只分析，不改代码
    - 输出 StructureReport
    """
    ctx.stage = "analysis"
    ctx.mode = "plan_only"
    ctx.analyze_only = True
    reset_budget(ctx)

    result = await Runner.run(
        starting_agent=structure_analyst,
        input=user_input,
        context=ctx,
    )
    return result.final_output


async def run_refactor_planning(
    ctx: RefactorContext,
    structure_report: StructureReport,
    user_input: str,
) -> RefactorPlan:
    """
    第二阶段：重构规划
    - 基于结构分析结果，生成首轮重构计划
    - 输出 RefactorPlan
    """
    ctx.stage = "planning"
    ctx.mode = "plan_only"
    ctx.analyze_only = True
    reset_budget(ctx)

    planner_input = f"""
下面是上一阶段的结构分析结果，请基于它制定首轮重构计划。

【结构分析结果】
{structure_report.model_dump_json(indent=2)}

【用户补充要求】
{user_input}

请注意：
1. 第一轮只选一个最值得切入的目标
2. 优先做低风险、小步、可验证的重构
3. 尽量保持现有外部行为不变
4. 不要扩大到整个项目的全面重写
"""

    result = await Runner.run(
        starting_agent=refactor_planner,
        input=planner_input,
        context=ctx,
    )
    return result.final_output


async def run_patch_preview(
    ctx: RefactorContext,
    plan: RefactorPlan,
    user_input: str,
) -> str:
    """
    第三阶段：patch preview
    - 只预览改法，不真实写文件
    - 输出文本摘要
    """
    ctx.stage = "execution"
    ctx.mode = "patch_preview"
    ctx.analyze_only = True
    reset_budget(ctx)

    patch_input = f"""
请根据下面的首轮重构计划，生成 patch preview。

【重构计划】
{plan.model_dump_json(indent=2)}

【用户补充要求】
{user_input}

要求：
1. 当前模式是 patch_preview，不要真正写文件
2. 只预览本轮最关键的小步改动
3. 明确指出拟修改文件
4. 说明会提取哪些函数、类或模块
5. 说明如何保持兼容性
6. 给出 reviewer 后续应重点检查的风险点
"""

    result = await Runner.run(
        starting_agent=patch_writer,
        input=patch_input,
        context=ctx,
    )
    return _ensure_text(result.final_output)


async def run_apply_changes(
    ctx: RefactorContext,
    plan: RefactorPlan,
    user_input: str,
) -> str:
    """
    第四阶段（可选）：真实执行修改
    - 允许写文件
    - 输出执行摘要文本
    """
    ctx.stage = "execution"
    ctx.mode = "apply_changes"
    ctx.analyze_only = False
    reset_budget(ctx)

    patch_input = f"""
请根据下面的首轮重构计划实施修改。

【重构计划】
{plan.model_dump_json(indent=2)}

【用户补充要求】
{user_input}

要求：
1. 只允许修改计划范围内文件
2. 优先做小步、低风险重构
3. 尽量保持现有对外行为不变
4. 修改后输出：
   - 已修改文件列表
   - 每个文件的主要改动点
   - 兼容性保护措施
   - reviewer 需要重点检查的风险点
"""

    result = await Runner.run(
        starting_agent=patch_writer,
        input=patch_input,
        context=ctx,
    )
    return _ensure_text(result.final_output)


async def run_review(
    ctx: RefactorContext,
    plan: RefactorPlan,
    execution_summary: str,
    user_input: str,
) -> ReviewReport:
    """
    最后阶段：审查
    - 审查 patch preview 或真实执行结果
    - 输出 ReviewReport
    """
    ctx.stage = "review"
    reset_budget(ctx)

    review_input = f"""
请审查这次重构是否合理。

【原始重构计划】
{plan.model_dump_json(indent=2)}

【执行摘要或 patch preview】
{execution_summary}

【用户关注点】
{user_input}

请重点审查：
1. 是否真正降低了 GUI 与业务逻辑耦合
2. 是否只是机械搬运代码而没有改善结构
3. 是否可能破坏启动流程、页面切换、导入保存、核心计算逻辑
4. 是否引入过度抽象、隐式依赖或兼容性风险
"""

    result = await Runner.run(
        starting_agent=reviewer,
        input=review_input,
        context=ctx,
    )
    return result.final_output